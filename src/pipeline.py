"""Reproducible analysis of historical BTS flight records via Vega datasets."""
from pathlib import Path
import json
import math
import sqlite3
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs'
SOURCE = ROOT / 'data' / 'flights-10k.json'

def load_data(source=SOURCE):
    raw = pd.read_json(source)
    required = ['date','delay','distance','origin','destination']
    if set(required) - set(raw.columns):
        raise ValueError("Required fields missing")
    df = raw[required].copy()
    df['date'] = pd.to_datetime(df['date'], format='%Y/%m/%d %H:%M', errors='coerce')
    for c in ['delay','distance']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    valid = (df.notna().all(axis=1) & df['distance'].gt(0)
             & df['origin'].astype(str).str.fullmatch('[A-Z]{3}')
             & df['destination'].astype(str).str.fullmatch('[A-Z]{3}'))
    # The source has no unique flight ID. Apparent duplicates may be real flights.
    quality = {'source_rows':len(raw), 'valid_rows':int(valid.sum()),
               'invalid_rows':int((~valid).sum()),
               'exact_duplicate_rows_retained':int(df.duplicated().sum()),
               'missing_cells':int(df.isna().sum().sum())}
    df = df.loc[valid].copy().rename(columns={'delay':'delay_min','distance':'distance_mi'})
    if df.empty:
        raise ValueError('No valid rows')
    df['flight_id'] = np.arange(1,len(df)+1)
    df['month'] = df.date.dt.strftime('%Y-%m')
    df['weekday'] = df.date.dt.dayofweek
    df['hour'] = df.date.dt.hour
    df['day'] = df.date.dt.strftime('%Y-%m-%d')
    df['date'] = df.date.dt.strftime('%Y-%m-%d %H:%M:%S')
    df['delayed'] = df.delay_min.ge(15)
    df['positive_min'] = df.delay_min.clip(lower=0)
    return df, quality

def wilson(k,n,z=1.96):
    if n == 0: return (None,None)
    p=k/n; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return round(100*(center-half),2),round(100*(center+half),2)

def group_stats(df, cols, min_n=1):
    g=(df.groupby(cols, observed=True, dropna=False)
       .agg(flights=('flight_id','size'),delayed=('delayed','sum'),
            mean_delay_min=('delay_min','mean'),positive_delay_minutes=('positive_min','sum'))
       .reset_index())
    g=g[g.flights>=min_n].copy()
    g['delay_rate_pct']=100*g.delayed/g.flights
    g[['ci_low_pct','ci_high_pct']]=pd.DataFrame(
        [wilson(k,n) for k,n in zip(g.delayed,g.flights)],index=g.index,columns=['low','high']).to_numpy()
    return g.round(2)

def run():
    OUT.mkdir(exist_ok=True)
    df,q=load_data()
    with sqlite3.connect(OUT/'flights.sqlite') as db:
        db.execute('DROP TABLE IF EXISTS fact_flights')
        df[['flight_id','date','day','month','weekday','hour','origin','destination','delay_min','distance_mi']].to_sql(
            'fact_flights',db,index=False)
        db.execute('CREATE UNIQUE INDEX idx_flight_id ON fact_flights(flight_id)')
        db.execute('CREATE INDEX idx_month_origin ON fact_flights(month, origin)')
        db.execute('CREATE INDEX idx_route ON fact_flights(origin,destination)')
        db.execute('DROP VIEW IF EXISTS dim_airports')
        db.execute('CREATE VIEW dim_airports AS SELECT origin AS airport FROM fact_flights UNION SELECT destination FROM fact_flights')
        db.execute('DROP TABLE IF EXISTS dim_dates')
        db.execute('CREATE TABLE dim_dates AS SELECT DISTINCT day,month,weekday FROM fact_flights')
        db.execute('CREATE UNIQUE INDEX idx_dim_day ON dim_dates(day)')
        # Import these tables into a BI reporting tool; the airport dimension can be role-playing.
        for table in ['fact_flights','dim_airports','dim_dates']:
            pd.read_sql_query(f'SELECT * FROM {table}',db).to_csv(OUT/f'{table}.csv',index=False)
        queries=[s.strip() for s in (ROOT/'sql'/'analysis.sql').read_text().split(';') if s.strip()]
        for i,sql in enumerate(queries,1):
            pd.read_sql_query(sql,db).to_csv(OUT/f'sql_{i:02d}.csv',index=False)
        n = db.execute('SELECT COUNT(*) FROM fact_flights').fetchone()[0]
        assert n == len(df)
    monthly=group_stats(df,['month'])
    airport=group_stats(df,['origin'],30).sort_values('positive_delay_minutes',ascending=False)
    routes=group_stats(df,['origin','destination'],10).sort_values('positive_delay_minutes',ascending=False)
    hourly=group_stats(df,['weekday','hour'])
    dist=df.assign(distance_band=pd.cut(df.distance_mi,[0,500,1000,1500,np.inf],right=False,
                                      labels=['<500','500–999','1000–1499','1500+']))
    distance=group_stats(dist,['distance_band'])
    for name,x in [('monthly',monthly),('airports',airport),('routes',routes),('weekday_hour',hourly),('distance',distance)]:
        x.to_csv(OUT/f'{name}.csv',index=False)
    n=len(df); k=int(df.delayed.sum()); lo,hi=wilson(k,n)
    summary={'flights':n,'delayed_flights':k,'on_time_pct':round(100*(1-k/n),2),
             'delay_rate_pct':round(100*k/n,2),'delay_ci_pct':[lo,hi],
             'mean_signed_delay_min':round(float(df.delay_min.mean()),2),
             'median_delay_min':float(df.delay_min.median()),
             'p90_delay_min':float(df.delay_min.quantile(.9)),
             'positive_delay_minutes':int(df.positive_min.sum()),
             'origins':int(df.origin.nunique()),'destinations':int(df.destination.nunique()),
             'routes':int(df.groupby(['origin','destination']).ngroups),
             'start':df.day.min(),'end':df.day.max(),'quality':q}
    assert int(monthly.flights.sum()) == n
    assert int(monthly.delayed.sum()) == k
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
    from src.visualize import render
    render(df,summary,monthly,airport,routes,hourly,distance)
    # Compact rows for standalone interactive dashboard.
    payload=df[['month','weekday','hour','origin','destination','delay_min','distance_mi']].values.tolist()
    template=(ROOT/'src'/'dashboard_template.html').read_text()
    (ROOT/'dashboard.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))
    return summary

if __name__ == '__main__':
    run()
