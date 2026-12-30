# Data provenance

The included original JSON is the historical 10,000-row flight-delay sample from Vega Datasets, derived from the U.S. Bureau of Transportation Statistics (BTS) On-Time Performance data.

- Dataset documentation: https://vega.github.io/vega-datasets/datasets/flights_10k/
- Original file: https://github.com/vega/vega-datasets/blob/main/data/flights-10k.json
- Git blob SHA: 769a34f3d0442be8f356651463fe925ad8b3759d
- Transformation documentation: https://github.com/vega/vega-datasets/blob/main/scripts/flights.py
- Original provider: https://www.transtats.bts.gov/
- Vega catalog describes the source as open data collected under U.S. DOT regulatory reporting requirements, with license terms not explicitly specified. Preserve attribution and review source terms before redistributing.

## Data dictionary

| Source field | Meaning |
|---|---|
| date | Date/time as recorded in the transformed data |
| delay | Arrival delay in minutes (negative values mean early arrival) |
| distance | Distance in miles |
| origin | Origin airport code |
| destination | Destination airport code |

The data represents a historical sample from January through March 2001. It does not include cancelled flights as identifiable records, airline, weather, passenger counts or actual costs. It is inappropriate for measuring present-day performance or ascribing causal explanations.
