# Quality and product usage dashboards (SQL)

Two pages, two audiences:

- **`usage_funnel.html`, the PM view.** How the Containment feature from the [PRD](../2_product/prd.md) would be measured after launch: a funnel from NCR opened to containment decision, adoption by customer, and the north-star metric (hours to a decision) before and after launch. Built by `build_usage.py` from `usage/usage_queries.sql` over a **simulated** product event log (`usage/generate_events.py`).
- **`dashboard.html`, the customer's view.** What a quality engineer at a hardware company would look at, and what a manufacturing system's analytics could give them. Details below.

```bash
python usage/generate_events.py && python build_usage.py
```

The usage page's findings are what a PM would take to the team: the metric moved, one customer's data is too thin for the feature to work (a data problem, not a UI one), the closure check is being overridden more than the guardrail allows, and a warning that "panel vs. by hand" is a biased comparison.

## Quality dashboard

A one-page quality dashboard built from SQL queries over the database in `../1_build_traceability`. It answers, at a glance: are we building it right the first time, what fails most, is a failure tied to a supplier lot or a config change, and which NCRs are stuck.

> **Status of the data:** the dashboard runs on the **synthetic** sample by default and says so in a banner at the top. Run it with `--data path/to/real_csvs` to use real records; the banner goes away. [TODO, Chris: real data or keep the sample.]

## Run it

```bash
python build_dashboard.py --as-of 2026-12-20   # writes dashboard.html
python -m pytest tests   # both pages
```

Open `dashboard.html` in a browser. It is a single static file with inline SVG, so it also works on GitHub Pages.

## Metrics and how they are defined

| Metric | Definition (see `queries.sql`) | Why a PM cares |
|---|---|---|
| First-pass yield | Share of aircraft whose first bench test and first ground test both passed | The best single number for build quality; rework is hidden cost |
| Flight pass rate | Flights with no failure ÷ flights | Readiness of the fleet |
| Open NCRs, median days to close | From the NCR table | Is quality keeping up with the build rate? |
| NCRs per installed unit, by lot | NCRs on serials from a lot ÷ serials from that lot that were ever installed | Separates a supplier problem from a design problem |
| GPS glitch rate by config | Flights with that failure mode ÷ flights on that config | Shows a config regression that the overall pass rate hides |
| Dispositions not executed | NCRs closed as scrap or return-to-vendor whose part is still installed | A closed NCR is not a fixed problem |
| Rows by source format | Count and missing fields by test-log format | Catches schema drift before it skews a metric |

## What the sample shows

Five flagged items at the top of the page: the bad motor lot, two return-to-vendor motors still flying, one repeat failure, and 5 flights from the old log format with no duration (so total flight hours are understated).

## Why SQL, and why one file

Every number on the page comes from a named query in `queries.sql`, so anyone can check a number with `sqlite3`. Window functions (first-pass yield) and anti-joins (dispositions not executed) do the work in the database, not in Python.
