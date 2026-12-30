-- 1. Executive KPIs
SELECT COUNT(*) flights,
       SUM(delay_min >= 15) delayed_flights,
       ROUND(100.0 * AVG(delay_min >= 15), 2) delay_rate_pct,
       ROUND(100.0 * AVG(delay_min < 15), 2) on_time_pct,
       ROUND(AVG(delay_min), 2) mean_signed_delay_min,
       SUM(MAX(delay_min, 0)) positive_delay_minutes
FROM fact_flights;

-- 2. Monthly performance and change in delay rate (percentage points)
WITH monthly AS (
  SELECT month, COUNT(*) flights, SUM(delay_min >= 15) delayed,
         100.0 * AVG(delay_min >= 15) rate_pct,
         SUM(MAX(delay_min, 0)) positive_delay_minutes
  FROM fact_flights GROUP BY month
)
SELECT *, ROUND(rate_pct - LAG(rate_pct) OVER (ORDER BY month), 2) mom_change_pp
FROM monthly ORDER BY month;

-- 3. Airport exposure: rate, counts, and total positive minutes
SELECT origin, COUNT(*) flights, SUM(delay_min >= 15) delayed,
       ROUND(100.0 * AVG(delay_min >= 15), 2) rate_pct,
       ROUND(AVG(delay_min), 2) mean_delay,
       SUM(MAX(delay_min, 0)) positive_delay_minutes
FROM fact_flights GROUP BY origin
HAVING COUNT(*) >= 30 ORDER BY positive_delay_minutes DESC;

-- 4. Routes worth investigating: volume and severity, not rate alone.
SELECT origin, destination, COUNT(*) flights,
       SUM(delay_min >= 15) delayed,
       ROUND(100.0 * AVG(delay_min >= 15), 2) rate_pct,
       ROUND(AVG(delay_min), 2) mean_delay,
       SUM(MAX(delay_min, 0)) positive_delay_minutes
FROM fact_flights GROUP BY origin, destination
HAVING COUNT(*) >= 10
ORDER BY positive_delay_minutes DESC;

-- 5. Hour-of-day and weekday heatmap
SELECT weekday, hour, COUNT(*) flights, SUM(delay_min >= 15) delayed,
       ROUND(100.0 * AVG(delay_min >= 15), 2) rate_pct
FROM fact_flights GROUP BY weekday, hour ORDER BY weekday, hour;

-- 6. Distance-band comparisons
WITH bands AS (
  SELECT CASE WHEN distance_mi < 500 THEN 'Under 500'
       WHEN distance_mi < 1000 THEN '500-999'
       WHEN distance_mi < 1500 THEN '1000-1499'
       ELSE '1500+' END AS distance_band, delay_min
  FROM fact_flights
)
SELECT distance_band, COUNT(*) flights,
       ROUND(100.0 * AVG(delay_min >= 15), 2) rate_pct,
       ROUND(AVG(delay_min), 2) mean_delay
FROM bands GROUP BY distance_band;

-- 7. Delay burden share among eligible airport groups
WITH airport AS (
  SELECT origin, COUNT(*) flights, SUM(MAX(delay_min, 0)) burden
  FROM fact_flights GROUP BY origin
), ranked AS (
  SELECT *, SUM(burden) OVER () AS all_burden,
         SUM(burden) OVER (ORDER BY burden DESC, origin ROWS UNBOUNDED PRECEDING) cumulative
  FROM airport
)
SELECT origin, flights, burden,
       ROUND(100.0*burden/NULLIF(all_burden,0), 2) share_pct,
       ROUND(100.0*cumulative/NULLIF(all_burden,0), 2) cumulative_pct
FROM ranked ORDER BY burden DESC, origin;

-- 8. Joined daily dimension: compare weekdays vs weekends and rank origin airports.
WITH airport_day_type AS (
  SELECT a.airport AS origin,
         CASE WHEN d.weekday >= 5 THEN 'Weekend' ELSE 'Weekday' END day_type,
         COUNT(*) flights, SUM(f.delay_min >= 15) delayed,
         ROUND(100.0*AVG(f.delay_min >= 15),2) delay_rate_pct
  FROM fact_flights f
  JOIN dim_airports a ON f.origin = a.airport
  JOIN dim_dates d ON f.day = d.day
  GROUP BY a.airport, day_type
  HAVING COUNT(*) >= 30
)
SELECT *, DENSE_RANK() OVER (PARTITION BY day_type ORDER BY delay_rate_pct DESC) risk_rank
FROM airport_day_type ORDER BY day_type, risk_rank, origin;
