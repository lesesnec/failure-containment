# PRD: Containment and verified closure

## 1. Problem

When a part fails, writing the nonconformance report (NCR) takes minutes. Two things after that are slow:

1. **Scoping.** Finding every other unit that shares the batch, config or process step, where it is now, and whether it was exposed. All five people I spoke with did this by hand. It took **most of a shift to several days**.
2. **Closure.** All five had seen a "closed" problem come back because the fix was never implemented, released or checked on later builds.

| Finding from [interviews](interview_notes.md) | Count |
|---|---|
| Scoping took hours to days | 5 of 5 |
| A "closed" problem came back | 5 of 5 |
| Would only trust a tool that shows why each unit is flagged | 4 of 5 |
| The cause was not the batch (firmware, assembly station, setup) | 3 of 5 |
| Rejected anything that adds admin or another alert list | 2 of 5 |

## 2. Principles

1. **Show the working.** Every flagged unit says why. A person makes the decision.
2. **No extra admin.** Use the records the system already has.
3. **No new alert list.** The work lives on the NCR.
4. **False alarms cost money.** Rank and explain instead of flagging everything.

## 3. Users

| User | Need |
|---|---|
| **Quality engineer (primary)** | Scope a failure in hours and defend the decision |
| Manufacturing engineer | Know what's in production, in finished assemblies and shipped |
| Test engineer | Know right away when a failure on one unit affects another |
| Auditor / customer | See what was contained, why, and proof the fix worked |

## 4. Goals and non-goals

**Goals**
1. Cut time from NCR opened to containment decision from days to hours.
2. An NCR closes only when the fix is implemented and verified.
3. Every decision is explainable and auditable.

**Not in v1:** automated root cause, automatic holds, supplier notifications, pooling data across customers.

## 5. Requirements

| ID | Priority | Requirement | Acceptance criteria |
|---|---|---|---|
| R1 | P0 | At-risk list | Every other serial from the batch, where it is now, and usage since the NCR opened (counted only while installed). Under 2 s for batches up to 500 serials. |
| R2 | P0 | **Why flagged** | Every row states the shared factor and its evidence. Every suggestion states its reasoning. |
| R3 | P0 | **Verified closure** | Close is blocked until (a) scrap or return-to-vendor parts are no longer installed, (b) the fix has an owner and evidence, and (c) at least N passing tests after the fix (default 2). Override needs a logged reason. |
| R4 | P0 | Record the decision | Each NCR records tasks created, or no action with a reason. The timestamp is the north-star end point. |
| R5 | P1 | Common-factor check | Show whether one batch or one config explains all NCRs with this failure mode, and default the scope to it. |
| R6 | P1 | Seen before | Past NCRs with the same failure mode or part, their root cause, and whether the fix held. |
| R7 | P1 | Recurrence flag | If the failure recurs on the same part or batch after closure, flag the closed NCR. |
| R8 | P1 | Tasks | Inspect and hold tasks land in existing work queues, linked to the NCR. |
| R9 | P1 | Batch comparison | NCRs per installed unit for this batch vs. others, with small-sample labels. |
| R10 | P1 | Incomplete-record warning | Say how many units in the batch have no serial or install record. |
| R11 | P1 | Customer-defined usage | Admin picks the usage measure (flights, cycles, hours) and which statuses count. |
| R12 | P2 | AI draft | AI drafts the containment list and closure evidence; a person approves. |

## 6. Success metrics

| Type | Metric | Target |
|---|---|---|
| North star | Median hours from NCR opened to containment decision | Under 3 hours (baseline: about 2 days, estimated from five interviews) |
| Outcome | NCRs that recur within 90 days of closure | Down 70% |
| Outcome | Closures with full evidence, no override | Over 90% |
| Guardrail | Held units released with no defect found | Under 10% |
| Guardrail | Median NCR open-to-close time | No increase |
| Guardrail | Closure override rate | Under 10% |

## 7. Rollout

1. **Verified closure first** (R3, R7). Raised in all five interviews and needs the least new data.
2. **At-risk list behind a flag** (R1, R2, R4, R5, R10) with 2 or 3 design partners who have good as-built records.
3. **Read the usage funnel after 4 weeks.** If people view the panel but don't act, fix ranking before adding more.
4. **General availability**, then R6, R11, R12.

## 8. Risks

| Risk | Mitigation |
|---|---|
| Incomplete as-built data makes the list wrong | R10 says what's missing; pilot with customers who have good data |
| Verified closure feels like admin | Fill evidence from existing records; typing is the fallback |
| Long lists nobody acts on | Rank by exposure, show why, allow "no action" with a reason |
| False holds stop production | Guardrail metric; a person approves every hold |

## 9. Open questions

1. What share of NCRs involve a purchased part with a batch number, versus a process or config cause?
2. Can fix evidence be filled automatically from work instruction revisions?
3. How many passing tests do customers accept as "verified"?
4. Who is allowed to place a hold?
