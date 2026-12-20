# UAS build traceability tool

A small traceability system for a drone build line, modeled on the objects a manufacturing execution system (MES) tracks: parts, supplier lots, serials, as-built genealogy, work steps, tests and nonconformance reports (NCRs). It answers the questions a quality engineer asks the day something fails in flight.

> **Status of the data:** `data/sample/` is **synthetic**. It was written by `generate_sample.py` so the tool runs end to end. To use real records from our search-and-rescue drone build, fill the CSVs in `templates/` and point `ingest.py` at that folder. [TODO, Chris: replace with real build and flight-test records, or keep the sample and say so in the write-up.]

## Questions it answers

| Command | Question |
|---|---|
| `python trace.py tree SAR-002 --as-of 2026-09-30` | What was in this aircraft on a given day? |
| `python trace.py where-used L-MTR-2411` | Which aircraft carry parts from this supplier lot right now? |
| `python trace.py impact NCR-001` | A part failed. Which other serials from the same lot are flying, how many flights have they flown since, and is this lot worse than the others? |
| `python trace.py bom-check SAR-003` | Does the as-built match the design BOM? Is anything installed that an NCR said to scrap or return? |
| `python trace.py history MTR-410-0019` | Full life of one part: installs, removals, flights while installed, NCRs. |

## Run it

```bash
python generate_sample.py      # writes data/sample/*.csv (synthetic)
python ingest.py               # builds data/build.db
python trace.py impact NCR-001
python -m pytest tests         # 7 tests
```

Python 3.9+ and the standard library only (pytest for the tests).

## What the sample data shows

The sample has planted problems so the queries have something to find:

1. **A bad motor lot.** Lot L-MTR-2411 has 4 NCRs across 8 installed motors. The other lot of the same motor has none. `impact NCR-001` lists the 7 other motors from that lot, all still flying.
2. **A disposition that never happened.** NCR-002 and NCR-004 were closed as return-to-vendor, but the motors are still installed. `bom-check` catches it, and it explains why MTR-410-0019 failed a second time (NCR-006).
3. **Schema drift in test logs.** Flight logs switched format partway through (renamed columns, MM/DD/YYYY to ISO dates, lowercase to uppercase results, a new duration column). `ingest.py` maps each known format to one table and refuses unknown ones instead of loading them half-right.

## Design choices

- **Genealogy is a table of install events, not a parent column on the part.** A removal sets `removed_at` instead of deleting the row, so `--as-of` can rebuild any past configuration. That is what an auditor or a failure investigation needs.
- **Unknown log formats fail loudly.** A silent half-load is worse than a failed load, because the metrics look fine while being wrong. (Same lesson as fixing schema drift in a cold chain SQL pipeline at FedEx.)
- **Containment is per lot, ranked by exposure.** Flights flown since the NCR opened is the simplest proxy for risk you can get from build data alone.

## Limits

No user accounts, no e-signatures, no UI, and no ITAR controls; this is a model of the data and the queries, not a product. Lot-level rates on 8 to 9 units are directional only.

## Data templates

`templates/` has one CSV per table with the header row only. `test_log_v2.csv` is the current log format; add rows from older formats as `test_log_v1.csv`.
