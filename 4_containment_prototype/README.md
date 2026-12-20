# Containment: working prototype

Open [`containment_app.html`](containment_app.html) in a browser. It is one static file, so it works from disk or GitHub Pages. Rebuild it after changing the data with:

```bash
python build_prototype.py                    # synthetic sample data
python build_prototype.py --data path/to/csvs  # your own records
python -m pytest tests
```

## What it does

Pick any NCR on the left. Everything on the page is computed from the build traceability data (parts, lots, serials, install history, tests, NCRs). Nothing is hard-coded per NCR. The design follows five [discovery conversations](../2_product/interview_notes.md): show the evidence, add no admin, and don't call a problem closed until the fix is verified.

1. **Common-factor check.** For all NCRs with the same failure mode, it asks: does one supplier lot explain all of them, or one config version? It then picks the containment scope. The motor overtemp NCRs point at lot L-MTR-2411, so it contains by lot. The GPS glitch NCRs all happened on config 1.3.0 and none on 1.2.0, so it contains by config and suggests holding aircraft on 1.3.0 instead of pulling GPS receivers. Containing by lot there would waste work and miss the real risk.
2. **Ranked at-risk list with "why flagged".** Every other serial in the lot (or aircraft on the config), where it is now, how many flights it has flown since the NCR opened (counted only while installed), and a plain-language reason for each row, so the decision can be defended.
3. **Seen before.** Earlier NCRs with the same failure mode or part, their root cause, and whether the fix held.
4. **Lot comparison** with small-sample labels, and a warning if some units in a lot have no serial record.
5. **Tasks.** Select rows and create inspect or hold tasks, or apply the suggestion. "No action" needs a reason.
6. **Verified closure.** Close stays disabled until three things are true: the disposition was carried out (a scrapped or returned part is no longer installed), a corrective action has an owner and evidence it was implemented, and the fix passed 2 re-tests afterwards. Otherwise close with an override and a reason. Closed NCRs whose failure came back on the same part or lot are flagged "recurred": NCR-001, NCR-002 and NCR-004 all closed, and the motor overtemp came back each time.
7. **Product events.** Every action logs the events named in the PRD (`containment_panel_viewed`, `containment_task_created`, `corrective_action_recorded`, `verification_test_recorded`, `close_blocked`, `close_override`, and so on). "Export events CSV" writes the same columns that `../3_quality_dashboard/build_usage.py` reads, so the usage funnel can run on real clicks.

State is saved in the browser's local storage. "Reset prototype" clears it.

## Limits

Re-tests are recorded by a button because the sample data has no tests after today; in a real system they would come from production runs and tests. The suggestion is a simple rule, not a model. Common-factor analysis looks at lot and config only, and with 2 to 4 failures it is a hint, not proof. Exposure is counted in flights because that's what the drone data has; a real factory would choose cycles, hours or shipments (PRD requirement R11).
