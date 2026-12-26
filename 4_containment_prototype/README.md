# Prototype

Open [`containment_app.html`](containment_app.html) in a browser. It is one static file built from synthetic drone build data.

```bash
python build_prototype.py                      # rebuild from the sample data
python build_prototype.py --data path/to/csvs  # or from your own records
python -m pytest tests
```

## How it works

Each failure report answers three questions. Red means a problem, orange needs action, green is safe or done, gray shows no sign of a problem.

1. **What caused this?** A chart compares failure rates by supplier batch and by software config. The cause is the red bar.
2. **What else is at risk?** A map links the failed part to every unit that shares the cause, colored by risk. Apply the recommendation in one click or pick units yourself.
3. **Is it really fixed?** A timeline shows which past fixes held and which came back. The report can only close when the part is dealt with, the fix has an owner and proof, and it passed 2 re-tests, or with a logged reason.

## Automated once approved

- **Re-test scheduling.** Saving the fix schedules the 2 re-tests on the affected unit's next runs.
- **Evidence pulling.** Each check shows the records that prove it (disposition, install removal, fix, test results), and a closed report keeps them as an evidence pack.
- **Automatic closing.** The moment every check passes, the report closes itself and logs `ncr_auto_closed`.

Click any past report to see it in a side panel. Every action logs the product events from the PRD, which can be exported for the [usage funnel](../3_quality_dashboard/README.md).

## Limits

Scheduled re-test results are simulated with a button, because the sample data has no future tests. Notifications to owners are not built yet. The recommendation is a simple rule, and with 2 to 4 failures the cause is a hint, not proof.
