# Containment: from a failed part to a safe fleet in hours, not days

A product case study for hardware manufacturing software (MES and quality tools), by Christiane Lesesne. **[One-page overview](https://lesesnec.github.io/failure-containment/)** · [Design memo (PDF)](Containment_design_memo.pdf) · [Working prototype](4_containment_prototype/containment_app.html) · [PRD](2_product/prd.md)

> Concept work. All build, test and usage data in this repo is synthetic and labeled as such.

## The problem

When a part fails, writing the nonconformance report (NCR) takes minutes. In [five conversations](2_product/interview_notes.md) with people who handle failures (aerospace quality, drone test, EV manufacturing, satellite operations, electronics production), two problems came up every time:

1. **Scoping is slow.** Finding every unit connected to a failure meant cross-referencing NCR systems, test databases, build spreadsheets and supplier records by hand. It took **from most of a shift to several days**, in 5 of 5 cases.
2. **"Closed" problems come back.** All 5 had seen a fix marked complete that was never implemented, released or verified, and the same failure returned.

And one condition for trust: 4 of 5 said they would ignore a tool that lists at-risk parts without showing why.

## What I built

Every document is also published as a styled page in [`docs/`](docs/index.html) (built from the Markdown with `python docs/build_docs.py`).

| | |
|---|---|
| [**Working prototype**](4_containment_prototype/README.md) | Pick any NCR. A common-factor check decides whether a supplier lot or a config version explains the failures and scopes containment to match. A ranked at-risk list says why each unit is flagged; "seen before" links earlier failures; verified closure won't let an NCR close until the fix is implemented and re-tested; recurrences are flagged. Every action logs product events. |
| [**Discovery notes**](2_product/interview_notes.md) | Five conversations, synthesis, and what changed in the PRD because of them |
| [**PRD**](2_product/prd.md) | Problem, users, P0 to P2 requirements with acceptance criteria, metrics with guardrails, rollout, risks |
| [**Usage funnel**](3_quality_dashboard/usage_funnel.html) | How I'd measure the launch: funnel from NCR opened to decision, adoption by customer, north-star metric before and after |
| [**Interview guide**](2_product/interview_guide.md) | The 14 questions I asked in each conversation |
| [**Competitive scan**](2_product/competitive_scan.md) | How Tulip, Siemens Opcenter, Arena and spreadsheets handle containment, and where the opening is |
| [**Data model**](1_build_traceability/README.md) · [**Quality dashboard**](3_quality_dashboard/dashboard.html) | Traceability model (parts, lots, serials, as-built genealogy, tests, NCRs) in Python and SQLite; quality metrics in SQL |

![Prototype: containing a bad motor lot](assets/prototype_lot.png)

## North-star metric

**Median hours from NCR opened to containment decision** (discovery baseline: about a shift to several days), plus recurred NCRs as the main outcome, with guardrails on false holds, NCR cycle time and closure override rate. See [PRD section 8](2_product/prd.md#8-success-metrics).

## Run it

```bash
cd 1_build_traceability && python generate_sample.py && python ingest.py && cd ..
python 4_containment_prototype/build_prototype.py
python 3_quality_dashboard/build_dashboard.py && python 3_quality_dashboard/build_usage.py
python -m pytest 1_build_traceability/tests 3_quality_dashboard/tests 4_containment_prototype/tests
```

Python 3.9+, standard library only (pytest for tests). The HTML pages are static and need no server.

## Status

- [x] Discovery: 5 conversations ([notes](2_product/interview_notes.md)). Quotes are paraphrased from notes.
- [ ] Validate the prototype with 2 or 3 of the people I interviewed.
