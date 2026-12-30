# Flight Operations and Delay Intelligence

**Sami Ahmed Mohammed | M.S. Statistics and Data Science**

A data analytics portfolio case study exploring operational reliability and delay concentration using a historical sample of U.S. commercial flights. The objective is to translate flight-level records into a prioritized investigation queue rather than simply visualize delay averages.

![Flight performance review](outputs/portfolio_preview.png)

## What this project answers

- How reliably did flights arrive on time during the observed quarter?
- How did delay rates change month to month?
- Which airports and routes contributed the largest accumulated delay burden?
- When are delays more common, and how does distance relate to delay risk?
- How can decision-makers distinguish high delay percentages from high operational exposure?

## Data and tools

**Data:** 10,000 historical flight records from Jan–Mar 2001, derived from the U.S. Bureau of Transportation Statistics and distributed by Vega Datasets. The dataset covers 201 origins, 212 destinations and 2,585 observed directional routes.

**Stack:** Python, pandas, NumPy, SQLite, SQL (CTEs, window functions, conditional aggregation), Matplotlib, HTML/CSS, JavaScript, unittest.

## Results

| KPI | Result |
|---|---:|
| Observed flights | 10,000 |
| On-time arrivals (delay < 15 minutes) | 77.07% |
| Flights arriving ≥ 15 minutes late | 2,293 (22.93%) |
| Mean signed arrival delay | 7.82 min |
| 90th percentile of arrival delay | 38 min |
| Accumulated positive arrival-delay minutes | 127,380 |

### Findings and recommendations

1. **February was the weakest month by delay rate.** The rate increased from 20.93% in January to 25.95% in February (5.02 percentage points), then fell to 22.34% in March. Investigate schedule, weather and staffing information before attributing the increase.
2. **DFW contributed the largest observed origin delay burden.** Flights from DFW accounted for 8,351 positive delay minutes across 555 records, followed by ORD (7,565 minutes). A high burden can reflect high traffic rather than poor reliability alone.
3. **DFW–ATL and DFW–IAH warrant a closer look.** These routes led the eligible route queue with 635 and 634 positive minutes, respectively. Their small samples (16 and 13 flights) make uncertainty substantial, so use this as a screening list, not a definitive ranking.
4. **Late-hour risk deserves further analysis.** The weekday-hour heatmap exposes cells with elevated observed delay rates, while suppressing cells with fewer than ten observations.

These are descriptive findings about this dataset, not claims of airline cost savings or current airport performance.

## Explore the dashboard

Open [dashboard.html](dashboard.html) directly in a browser after downloading the repository. No server, internet connection or API key is required. Filter by month and origin airport, compare routes and distance groups, and export the displayed selection to CSV.

For GitHub Pages, optionally rename the dashboard file to index.html and enable Pages on the repository.

## Business intelligence integration

The included fact and dimension CSVs can be imported into Power BI or Tableau. See [docs/bi_setup.md](docs/bi_setup.md) for the data model and metric definitions. The browser dashboard is fully implemented; a native Power BI or Tableau workbook is not included.

## Reproduce the analysis

Python 3.10+ is recommended.

```bash
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
python -m src.pipeline
python -m unittest discover -s tests -v
```

The pipeline validates the source schema and dates, generates SQLite tables and indexes, runs eight analytical SQL queries, calculates group-level Wilson intervals, and regenerates all CSV outputs, the visual summary and interactive dashboard. The supplied outputs are already generated.

## Repository structure

```text
data/                      Original data, provenance, dictionary
sql/analysis.sql           Eight business analysis queries
src/pipeline.py            Validation, ETL, analysis, export
src/visualize.py           Static portfolio infographic
src/dashboard_template.html  Interactive dashboard template
tests/                     Unit tests
outputs/                   SQLite, CSV metrics, PNG, summary JSON
docs/                      Methodology and portfolio talking points
dashboard.html             Self-contained interactive dashboard
```

## Methodology

- A delayed flight is an arrival delay of at least 15 minutes. The on-time definition includes early arrivals.
- Positive minutes use max(delay, 0), avoiding cancellation of delay burden by early arrivals.
- A signed mean retains negative values. The median and 90th percentile characterize the distribution.
- Airport reports require at least 30 flights; routes and weekday-hour cells require at least 10.
- Wilson 95% intervals quantify binomial sampling uncertainty under an independent-observation model; flight dependencies and nonrandom sampling are not modeled.
- The source contains no unique flight identifier; exact duplicates are reported rather than silently deleted.

## Limitations

The data is a historical sample, not the universe of flights or present-day performance. The sample does not identify airline, cancellation status, passenger impact, costs, or operational causes. The delay burden is measured in minutes, not dollars. Additional contemporary data and operational context would be necessary for deployment.

**Data credit:** U.S. Bureau of Transportation Statistics via [Vega Datasets](https://vega.github.io/vega-datasets/datasets/flights_10k/). See [data/README.md](data/README.md) for details.
