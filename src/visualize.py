"""Publication-ready visual summary for README and portfolio."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

ROOT=Path(__file__).resolve().parents[1]
def render(df,s,monthly,airport,routes,hourly,distance):
    ink='#183044'; muted='#567080'; teal='#147d78'; amber='#d28840'; bg='#f5f3ed'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
                         'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
                         'axes.edgecolor':'#d6dedc','axes.titleweight':'bold'})
    fig=plt.figure(figsize=(15,10),facecolor=bg)
    fig.text(.065,.955,'FLIGHT PERFORMANCE',fontsize=13,color=teal,weight='bold')
    fig.text(.065,.913,'Where delays accumulate',fontsize=31,weight='bold')
    fig.text(.065,.878,'U.S. flight operations  |  Jan–Mar 2001  |  Historical sample of 10,000 flights',fontsize=12,color=muted)
    for x, label, val in [
        (.065,'FLIGHTS',f"{s['flights']:,}"),(.30,'ON-TIME RATE',f"{s['on_time_pct']:.1f}%"),
        (.53,'DELAYED ≥15 MIN',f"{s['delay_rate_pct']:.1f}%"),(.76,'MEAN ARRIVAL DELAY',f"{s['mean_signed_delay_min']:.1f} min")]:
        fig.text(x,.826,label,fontsize=10,color=muted,weight='bold')
        fig.text(x,.782,val,fontsize=26,weight='bold',color=ink)
    gs=fig.add_gridspec(2,2,left=.065,right=.95,top=.716,bottom=.105,wspace=.26,hspace=.48)
    def setup(ax,title):
        ax.set_facecolor(bg);ax.set_title(title,loc='left',pad=14,fontsize=14)
        for spine in ['top','right','left']:ax.spines[spine].set_visible(False)
        ax.grid(axis='y',alpha=.19);ax.set_axisbelow(True);ax.tick_params(length=0)
    ax=fig.add_subplot(gs[0,0]);setup(ax,'01   Monthly delay rate')
    x=np.arange(len(monthly)); y=monthly.delay_rate_pct.to_numpy()
    ax.bar(x,y,color=[teal if v != max(y) else amber for v in y],width=.52)
    ax.errorbar(x,y,yerr=[y-monthly.ci_low_pct,monthly.ci_high_pct-y],fmt='none',ecolor=ink,capsize=4)
    ax.set_xticks(x, [m[5:] for m in monthly.month]);ax.set_xticklabels(['Jan','Feb','Mar']);ax.set_ylabel('Flights delayed (%)')
    ax.set_ylim(0,max(y)*1.35)
    for i,v in enumerate(y):ax.text(i,v+2,f'{v:.1f}%',ha='center',fontsize=11,weight='bold')
    ax=fig.add_subplot(gs[0,1]);setup(ax,'02   Airports with largest delay burden')
    a=airport.head(7).iloc[::-1]; ax.barh(a.origin,a.positive_delay_minutes,color=teal)
    ax.set_xlabel('Positive arrival-delay minutes');ax.grid(axis='x',alpha=.18);ax.grid(axis='y',visible=False)
    ax.set_xlim(0,a.positive_delay_minutes.max()*1.23)
    for i,v in enumerate(a.positive_delay_minutes):ax.text(v+a.positive_delay_minutes.max()*.025,i,f'{v:,}',va='center',fontsize=10)
    ax=fig.add_subplot(gs[1,0]);setup(ax,'03   Delay risk by weekday and time')
    h=hourly.assign(rate=hourly.delay_rate_pct.where(hourly.flights>=10)).pivot(index='weekday',columns='hour',values='rate').reindex(index=range(7),columns=range(24))
    masked=np.ma.masked_invalid(h.to_numpy(dtype=float)); cmap=LinearSegmentedColormap.from_list('risk',['#e9e7df','#e7b575','#a84f31']);cmap.set_bad('#d9dfdc')
    im=ax.imshow(masked,aspect='auto',cmap=cmap,vmin=0,vmax=max(45,np.nanmax(h.values)))
    ax.set_yticks(range(7),['Mon','Tue','Wed','Thu','Fri','Sat','Sun']);ax.set_xticks(range(0,24,4));ax.set_xlabel('Recorded hour');ax.grid(False);fig.colorbar(im,ax=ax,fraction=.04,pad=.025,label='Delayed (%)')
    ax=fig.add_subplot(gs[1,1]);setup(ax,'04   Routes to investigate')
    a=routes.head(7).iloc[::-1];lab=a.origin+' → '+a.destination
    ax.barh(lab,a.positive_delay_minutes,color=amber);ax.set_xlabel('Positive arrival-delay minutes')
    ax.set_xlim(0,a.positive_delay_minutes.max()*1.26);ax.grid(axis='x',alpha=.18);ax.grid(axis='y',visible=False)
    for i,v in enumerate(a.positive_delay_minutes):ax.text(v+a.positive_delay_minutes.max()*.025,i,f'{v:,}',va='center',fontsize=10)
    fig.text(.065,.045,'Source: U.S. Bureau of Transportation Statistics via Vega Datasets.  On time: arrival delay <15 min.  Monthly bars: 95% Wilson intervals; airport n≥30; route and heatmap n≥10.',fontsize=10,color=muted)
    fig.savefig(ROOT/'outputs'/'portfolio_preview.png',dpi=170,facecolor=bg,bbox_inches='tight',pad_inches=.25)
    plt.close(fig)
