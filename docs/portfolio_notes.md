# Resume and interview notes

## Suggested project title

**Airline Operations & Flight Delay Analytics | Python, SQL, SQLite, JavaScript**

## Resume bullet options

Adapt the following after reviewing, running, and making the project your own. Describe your actual contributions accurately.

- Analyzed 10,000 historical U.S. flight records across 2,585 routes using Python and SQL to quantify arrival reliability, delay severity, and airport-level operational exposure.
- Developed a reproducible analytics workflow with data validation, SQLite transformations, SQL window functions, and Wilson confidence intervals for delay-rate comparisons.
- Created an interactive operations dashboard with airport and monthly filtering, weekday-hour heatmaps, route prioritization, and CSV exports, surfacing 127,380 observed positive arrival-delay minutes.

## A natural interview walkthrough

**Business question:** How would an operations team identify where to investigate flight delays when both delay probability and traffic volume matter?

**Data:** A 10,000-flight historical BTS-derived sample. I would walk the interviewer through the source fields and explain the limitations.

**Methods:** Explain how the ETL handles missing values and invalid records, how an arrival delay of 15 minutes defines the delayed-flight KPI, and why total positive delay minutes is a useful complementary measure to delay percentage. Discuss SQL conditional aggregation and the LAG/SUM window functions.

**Results:** February had the highest monthly delayed share at 25.95%. DFW produced the highest positive delay minutes among eligible origins. Routes with few observations have wide confidence intervals, so the results are a starting point for investigation.

**Next step:** Test whether the patterns persist using recent and more representative data, with additional airline, traffic, weather, and capacity information.

## Before publishing

1. Run the complete pipeline locally.
2. Inspect each SQL query and verify that you can explain how it works.
3. Make your own modification (for example, a destination filter, a new delay threshold analysis, or an additional chart).
4. Commit your changes, choose your GitHub repository name, and update the resume bullets to reflect your own work.
5. Keep the source attribution and do not present this as a live production system or claim business savings.
