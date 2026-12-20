# Competitive scan

| | Tulip | Siemens Opcenter | Arena (PTC) | Spreadsheets + Jira |
|---|---|---|---|---|
| What it is | Build-your-own frontline apps for operators | Enterprise MES and quality suite | Cloud PLM + QMS (product record, BOM, changes, CAPA) | What most startups and student teams use first |
| As-built genealogy (which serial is in which unit) | Yes, captured at the station with barcode scans | Yes ("fully traceable to their origins") | Not stated; tracks the design BOM, not as-built serials | Manual, usually incomplete |
| NCR / nonconformance | Yes, via a nonconformance app | Yes, with risk triage, quarantine and disposition | Yes ("nonconforming product", closed-loop CAPA) | A ticket per failure |
| Containment of other affected units | Not stated | Yes: finds "affected work in process" and controls nonconforming material | Not stated | Someone searches by hand |
| Verifies the fix on later builds | Possible if a customer builds it | Not stated | CAPA workflow; verification on later builds not stated | No |
| Shows why a unit is flagged | Not stated | Not stated | Not stated | Only what the engineer writes down |
| Setup effort | Low per app; the customer builds the logic | High; enterprise rollout | Medium | None |
| Best fit | Teams that want to build their own workflows | Large, stable, high-volume lines | Engineering-led change control | Before the first real customer |

"Not stated" means I couldn't find it on the vendor's public pages.

## Takeaways

1. **Enterprise tools already sell containment.** The opening is giving fast-moving hardware teams the same thing without an enterprise rollout.
2. **The real competitor for startups is the spreadsheet.** The feature has to be faster than filtering a sheet by batch number.
3. **Nobody leads with showing why a unit is flagged or verifying the fix.** Those were the two things people cared about most in my interviews.

Sources: [Tulip genealogy and traceability](https://tulip.co/use-case/genealogy-and-traceability/), [Tulip nonconformance](https://tulip.co/quality/non-conformance-management/), [Siemens nonconformance management](https://www.siemens.com/en-us/technology/nonconformance-management/), [Arena QMS](https://www.arenasolutions.com/solution-brief/qms/).
