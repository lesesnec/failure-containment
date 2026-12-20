# Containment: working prototype

Open [`containment_app.html`](containment_app.html) in a browser. It is one static file, so it works from disk or GitHub Pages. Rebuild it after changing the data with:

```bash
python build_prototype.py                    # synthetic sample data
python build_prototype.py --data path/to/csvs  # your own records
python -m pytest tests
```

## How it's laid out

The page is built so a first-time user doesn't need this README. Each failure report reads as a short story of three questions. Each question gets a plain-language answer and one color-coded picture. The colors mean the same thing everywhere: red is a problem or high risk, orange needs action, green is safe or done, and gray shows no sign of a problem.

1. **What caused this?** The answer names the likely cause ("A bad supplier batch: L-MTR-2411"). A bar chart compares failure rates by supplier batch and by software config, and the cause is the red bar.
2. **What else is at risk?** The answer says how many units need action now. A map links the failed part to every unit that shares its cause, grouped by where each one is now and colored by risk. Click units to select them and act, or apply the recommendation in one click. The full table, with the reason each unit was flagged, is one click away.
3. **Is it really fixed?** The answer says how many of the three closing checks are done. A timeline of past reports with the same symptom shows which fixes held (green) and which came back (red), then a checklist leads to closing.

Click any past report, in the timeline or in the related reports list, to open a summary in a side panel: what failed, the root cause, the decision, whether the bad part was actually removed, any proof of the fix, and whether the failure came back. "Open the full report" jumps to it; Esc or Back returns you to where you were.

Everything is computed from the build traceability data (parts, lots, serials, install history, tests, NCRs). Nothing is hard-coded per report. The design follows five [discovery conversations](../2_product/interview_notes.md): show the evidence, add no admin, and don't call a problem closed until the fix is verified.

## What it does

1. **Common-factor check.** For all reports with the same failure mode, it asks whether one supplier batch explains all of them, or one software config. It then picks the scope. The motor overtemp reports point at batch L-MTR-2411, so it contains by batch. The GPS glitch reports all happened on config 1.3.0 and none on 1.2.0, so it suggests holding aircraft on 1.3.0 instead of pulling GPS receivers. Containing by batch there would waste work and miss the real risk.
2. **Ranked at-risk list with a reason for each row.** Every other unit in the batch (or aircraft on the config), where it is now, and how many flights it has flown since the report opened (counted only while installed). Units already removed and quarantined show as contained. You can switch the scope by hand.
3. **Seen before.** Earlier reports with the same failure mode or part, their cause, and whether the fix held.
4. **Batch comparison** with small-sample labels, and a warning if some units in a batch have no serial record.
5. **Tasks.** Apply the recommendation, or select rows and mark them "Inspect before next use" or "Put on hold". "No action" needs a reason.
6. **Verified closure.** Close stays disabled until three things are true: the disposition was carried out (a scrapped or returned part is no longer installed), a corrective action has an owner and evidence, and the fix passed 2 re-tests afterwards. Otherwise close early with a reason. Closed reports whose failure came back on the same part or batch are flagged: NCR-001, NCR-002 and NCR-004 all closed, and the motor overtemp came back each time.
7. **Product events.** Every action logs the events named in the PRD (`containment_panel_viewed`, `containment_task_created`, `corrective_action_recorded`, `verification_test_recorded`, `close_blocked`, `close_override`, and so on). "Export events CSV" under *Analytics events* writes the same columns that `../3_quality_dashboard/build_usage.py` reads, so the usage funnel can run on real clicks.

State is saved in the browser's local storage. "Reset" in the top bar clears it.

## Limits

Re-tests are recorded by a button because the sample data has no tests after today; in a real system they would come from production runs and tests. The suggestion is a simple rule, not a model. Common-factor analysis looks at lot and config only, and with 2 to 4 failures it is a hint, not proof. Exposure is counted in flights because that's what the drone data has; a real factory would choose cycles, hours or shipments (PRD requirement R11).
