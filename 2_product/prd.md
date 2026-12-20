# PRD: Containment and verified closure for nonconformances

*Christiane Lesesne · December 2026 · Status: draft for discussion · Concept work for hardware manufacturing software (MES / quality systems)*

| | |
|---|---|
| Problem owner | Quality engineers at hardware companies |
| Related | [Working prototype](../4_containment_prototype/README.md) · [Discovery notes](interview_notes.md) · [Competitive scan](competitive_scan.md) · [Data model](../1_build_traceability/README.md) · [Usage funnel](../3_quality_dashboard/README.md) |
| Evidence status | 5 discovery conversations (aerospace, drone, EV, satellite, electronics). Not yet validated with a prototype in front of users. |

## 1. Problem

When a part fails, writing the nonconformance report (NCR) takes minutes. Two things after that are slow and risky:

1. **Scoping: finding everything connected to the failure.** Which other units share the supplier delivery, revision, config or process step, where they are now, and whether they were actually exposed. All five people I spoke with did this by hand across scattered systems. It took **between most of a shift and several days**.
2. **Closure: making sure the fix actually happened.** All five had seen a "closed" problem come back. Not because the root cause was wrong, but because the fix was never implemented, the work instruction was never released, the next shift was never told, or nobody checked later builds.

> "The difficult part wasn't identifying the failed actuator. It was finding everything connected to it." (quality engineer, aerospace)
>
> "A problem isn't closed just because someone writes down the root cause. The corrective action needs implementing, someone needs to verify it worked, and we need evidence." (same person)

*Quotes are paraphrased from my conversation notes. Full notes and synthesis: [interview_notes.md](interview_notes.md).*

**Evidence**

| Finding | Count |
|---|---|
| Scoping took hours to days (2 days, most of a day, most of a shift, several days, a couple of days) | 5 of 5 |
| The data existed but was spread across NCR systems, test databases, Jira, spreadsheets, Teams, drawings | 5 of 5 |
| A "closed" problem came back because the fix wasn't implemented, released or verified | 5 of 5 |
| Would only trust a tool that shows why each unit is flagged | 4 of 5 |
| The cause was not the lot (firmware suspected, assembly station, setup problem) | 3 of 5 |
| Wanted "have we seen this before?" without relying on memory | 2 of 5 |
| Rejected anything that adds admin or another alert list | 2 of 5 |

In the [competitive scan](competitive_scan.md), enterprise MES suites offer containment, but none of the tools I looked at leads with showing why a unit is flagged or with verifying the fix on later builds.

## 2. Principles from discovery

1. **Show the working.** Every flagged unit says why it was flagged. Suggestions show their reasoning, and a person makes the decision. ("I need to be able to defend that decision." "We have to retain engineering authority.")
2. **No extra admin.** Use the build records the system already has. Nothing asks people to enter the same information twice. ("If it creates more admin, people won't use it.")
3. **Not another alert list.** The work lives on the NCR and lands in existing task queues. Notifications go only to people who own a task.
4. **False alarms cost money.** Rank and explain instead of flagging everything.

## 3. Users

| User | Need | Today |
|---|---|---|
| **Quality engineer (primary)** | Scope a failure in hours and defend the decision | Cross-references NCR system, test data, build records and supplier records by hand |
| Manufacturing / production engineer | Know what's in production, in finished assemblies and shipped; keep the line moving | Reconciles production, supplier and serial records (EV: most of a shift) |
| Test engineer / technician | Know immediately when a failure on one unit affects another; build to the current instruction | Relies on someone remembering; old instructions get used |
| Operations lead | Close the handover between engineering, quality and production | Information spread across people and systems |
| Auditor / customer | See what was contained, why, and proof the fix worked | Reconstructs it from notes |

## 4. Goals and non-goals

**Goals**
1. Cut the time from NCR opened to containment decision from days to hours.
2. An NCR closes only when the fix is implemented and verified, with evidence.
3. Every containment and closure decision is explainable and auditable.

**Non-goals for v1**
- Automated root cause analysis
- Holding parts automatically without a person approving
- Notifying suppliers
- Pooling data across customers

## 5. User stories

**Scoping**
1. As a quality engineer, when I attach a failed serial to an NCR, I see every unit that shares its lot, where each one is now, and how much it has been used since the failure, so I can decide what to contain.
2. As a quality engineer, I see **why** each unit is on the list (shared lot and delivery date, install date, usage since the failure), so I can defend the decision.
3. As a quality engineer, I see whether one lot, config or process explains all failures of this kind, and the list switches to that scope, so I don't pull good parts for a firmware problem.
4. As a test engineer, I see past NCRs with the same failure mode or part, so I don't rely on someone remembering.
5. As a quality engineer, I create inspect or hold tasks in one step, or record "no action" with a reason.

**Closure**
6. As a quality lead, I cannot close an NCR while its scrap or return-to-vendor part is still installed.
7. As a quality lead, I cannot close an NCR whose corrective action has no owner, no evidence of implementation (for example a released instruction revision), or not enough passing builds or tests since the fix, unless I override with a reason.
8. As an operations lead, if the same failure comes back on the same part after closure, the old NCR is flagged as "recurred" so we learn the fix didn't hold.
9. As an auditor, I see for any NCR what was checked, what was decided, by whom, with what evidence.

## 6. Requirements

| ID | Priority | Requirement | Acceptance criteria |
|---|---|---|---|
| R1 | P0 | At-risk list | For an NCR with a failed serial that has a lot: every other serial from the lot, where it is now (unit, stock, and later in production / shipped), and usage since the NCR opened, counted only while installed. Under 2 s for lots up to 500 serials. |
| R2 | P0 | **Why flagged** | Every row states the shared factor and its evidence (lot and received date, install date and parent unit, usage since failure). Every suggestion states its reasoning. |
| R3 | P0 | **Verified closure** | Close is blocked until: (a) scrap or RTV parts are no longer installed; (b) the corrective action has an owner and evidence of implementation (released instruction revision or note); (c) at least N passing tests or builds of the affected units or process after the fix (N per customer, default 2). Override needs a reason and is logged. |
| R4 | P0 | Record the containment decision | Each NCR records tasks created, no action (with reason), or not applicable. The timestamp is the north-star end point. |
| R5 | P1 | Common-factor check | For all NCRs with the same failure mode, show whether one lot or one config explains them and default the scope to it. Later: process step and assembly station. |
| R6 | P1 | Seen before | Past NCRs with the same failure mode or part across builds, with their root cause and whether the fix held. |
| R7 | P1 | Recurrence flag | If the same failure mode recurs on the same part or lot after an NCR closed, flag the closed NCR as "recurred" and link the new one. |
| R8 | P1 | Tasks | Inspect, hold and swap tasks land in existing work queues, linked to the NCR. Held serials show as held everywhere. |
| R9 | P1 | Lot comparison | NCRs per installed unit for this lot vs. other lots of the part, with small-sample labels. |
| R10 | P1 | Incomplete-record warning | If units in the lot have no serial or install record, say how many. |
| R11 | P1 | Customer-defined usage and status | Admin chooses the usage measure (flights, cycles, hours) and the statuses that count (in production, finished assembly, shipped). |
| R12 | P2 | AI draft | An AI assistant drafts the containment list and closure evidence; a person approves. |

## 7. Design

The [working prototype](../4_containment_prototype/README.md) implements R1 to R10 on the drone build data. Everything sits on the NCR page: the containment panel beside it, and the closure checklist next to the Close button, because that is where the mistake happens.

## 8. Success metrics

| Type | Metric | Target |
|---|---|---|
| North star | Median hours from NCR opened to containment decision | Discovery baseline is roughly one to several working days. Target: same working day. |
| Outcome | Recurred NCRs (same failure on same part or lot within 90 days of closure) | Down 50% from baseline |
| Outcome | Closures with all verification evidence present, without override | Over 80% |
| Adoption | Share of eligible NCRs where the panel is opened; share with a recorded decision | Set after 4 weeks |
| Guardrail | Held units released with no defect found (false holds) | Under 30%; above that, ranking or scope is wrong |
| Guardrail | Median NCR open-to-close time | Up no more than 20% (verified closure will add some time; that's the point, within limits) |
| Guardrail | Closure override rate | Over 20% means the rule doesn't fit how people work; review |

**Events logged** (the prototype logs these and exports them in the [usage funnel](../3_quality_dashboard/README.md)'s CSV format): `ncr_viewed`, `containment_panel_viewed`, `containment_scope_changed`, `containment_task_created`, `containment_no_action`, `corrective_action_recorded`, `verification_test_recorded`, `close_blocked`, `close_override`, `ncr_closed`.

## 9. Rollout

1. **Verified closure first** (R3, R7). All five conversations raised it, it needs the least new data, and it starts logging closure evidence.
2. **At-risk list with "why flagged" behind a flag** (R1, R2, R4, R5, R10) for 2 or 3 design-partner customers with good as-built records.
3. **Read the funnel after 4 weeks.** If people view the panel but don't act, the list is too long or not trusted: fix ranking and evidence before adding more.
4. **General availability**, then R6, R11, R12.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Incomplete as-built data makes the list wrong | R10 says what's missing; pilot with customers who have good data |
| Verified closure feels like extra admin | Fill evidence automatically from existing records (instruction revisions, later test results); typed evidence is the fallback, not the default |
| Long lists that nobody acts on | Rank by exposure, show why, allow "no action" with reason |
| False holds stop production | Guardrail metric; suggestions need approval |
| Existing tools already do part of this | Integrate with the MES or QMS a team already uses instead of replacing it; lead with verified closure and evidence, where the scan found gaps |

## 11. Open questions

1. What share of NCRs involve a purchased part with a lot number, versus a process or config cause?
2. How do customers record corrective action implementation today, and can the system fill the evidence from instruction revisions automatically?
3. What N (passing builds or tests) do customers accept as "verified"? Answers ranged from "a few later builds" to "several production runs".
4. Who is allowed to place a hold, and does that differ by customer?
