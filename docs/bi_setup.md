# BI integration

The analytics exports are ready for import into Power BI, Tableau, Excel, or a cloud SQL warehouse.

## Data model

- fact_flights.csv: one record per observed flight, with surrogate flight_id, date, origin, destination, arrival delay and distance.
- dim_dates.csv: one record per calendar date observed, with month and weekday.
- dim_airports.csv: one record per unique observed airport code. Use it as an origin dimension; duplicate the dimension for destination if independent filters are needed.
- Establish one-to-many relationships from dim_dates[day] to fact_flights[day] and dim_airports[airport] to fact_flights[origin].

## Example DAX measures

```dax
Flights = COUNTROWS(fact_flights)
Delayed Flights = CALCULATE([Flights], fact_flights[delay_min] >= 15)
Delay Rate = DIVIDE([Delayed Flights], [Flights])
On Time Rate = 1 - [Delay Rate]
Mean Arrival Delay = AVERAGE(fact_flights[delay_min])
Positive Delay Minutes = SUMX(fact_flights, MAX(0, fact_flights[delay_min]))
```

For a report with no records, return BLANK() for the rate measures rather than interpreting a zero-volume cell as on-time.

## Recommended report layout
Executive KPI cards; month trend; top origin airports by positive minutes; weekday-hour matrix; route detail table. Apply minimum-count filters to avoid overinterpreting small groups.

This is an import/data-model guide, not a native Power BI or Tableau workbook. The project includes a working standalone HTML report.
