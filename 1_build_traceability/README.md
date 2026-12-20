# Data model

A small traceability database for a drone build line: parts, supplier batches, serials, install history, tests and NCRs. The sample data in `data/sample/` is synthetic.

## Questions it answers

| Command | Question |
|---|---|
| `python trace.py tree SAR-002 --as-of 2026-09-30` | What was in this aircraft on a given day? |
| `python trace.py where-used L-MTR-2411` | Which aircraft carry parts from this batch right now? |
| `python trace.py impact NCR-001` | Which other serials from the same batch are flying, and how much have they flown since? |
| `python trace.py bom-check SAR-003` | Is anything installed that an NCR said to scrap or return? |
| `python trace.py history MTR-410-0019` | Full life of one part: installs, removals, flights, NCRs |

```bash
python generate_sample.py && python ingest.py && python trace.py impact NCR-001
python -m pytest tests
```

## What the sample shows

1. **A bad motor batch.** L-MTR-2411 has 4 NCRs in 8 installed motors; the other batch has none.
2. **A disposition that never happened.** NCR-002 and NCR-004 were closed as return-to-vendor, but the motors are still installed, which is why MTR-410-0019 failed again.
3. **Changing test log formats.** `ingest.py` maps each known format to one table and refuses unknown ones instead of loading them half-right.

## Design choices

- **Install history is a table of events,** so any past configuration can be rebuilt for an investigation.
- **Unknown formats fail loudly,** because a silent half-load makes metrics look fine while being wrong.
