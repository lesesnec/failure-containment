# Dashboards

Two pages built with SQL over the [data model](../1_build_traceability/README.md). All data is synthetic.

- **[`usage_funnel.html`](usage_funnel.html):** how I'd measure the launch. A funnel from NCR opened to containment decision, adoption by customer, and the north-star metric before and after launch.
- **[`dashboard.html`](dashboard.html):** what a quality engineer would look at. First-pass yield, what fails most, whether failures tie to a batch or config, and which NCRs are stuck.

```bash
python build_dashboard.py --as-of 2026-12-20
python usage/generate_events.py && python build_usage.py
python -m pytest tests
```

## Metrics

| Metric | Definition (see `queries.sql`) |
|---|---|
| First-pass yield | Share of aircraft whose first bench and ground tests both passed |
| Flight pass rate | Flights with no failure ÷ flights |
| NCRs per installed unit, by batch | Separates a supplier problem from a design problem |
| GPS glitch rate by config | Shows a config regression the overall pass rate hides |
| Dispositions not executed | NCRs closed as scrap or return whose part is still installed |
