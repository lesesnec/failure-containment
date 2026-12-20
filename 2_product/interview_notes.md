# Discovery: conversation notes and synthesis

Five conversations with people who handle hardware failures: four from summer 2026 and one from December 2026. People are identified by role and company type only.

**About the quotes:** most of these conversations were written up from notes afterwards, so the quotes are **paraphrased from my notes, not verbatim**. They keep each person's meaning and wording as closely as my notes allow.

## Who I talked to

| # | Role | Company type |
|---|---|---|
| 1 | Quality / test engineer | Mid-sized aerospace company, electromechanical assemblies |
| 2 | Test engineer | Fast-moving drone startup (flight hardware, power, payloads) |
| 3 | Manufacturing engineer | High-volume EV battery pack assembly |
| 4 | Operations lead | Low-volume, high-value satellite subsystem assembly |
| 5 | Production / test operations lead | Growing electronics hardware company, in-house and outsourced builds |

## What each person said

### 1. Quality / test engineer, aerospace

- **Last failure:** an actuator passed functional test, then went intermittent after vibration testing. The NCR was in the nonconformance system, test results in a separate database, photos and discussion in Teams. They went back through serial numbers and manufacturing records and found three other units with components from the same delivery. **About two days to establish scope.** "The difficult part wasn't identifying the failed actuator. It was finding everything connected to it."
- **Follow-through:** corrective actions have been marked complete because someone updated the investigation, while the production process hadn't changed, and the failure came back. "A problem isn't closed just because someone writes down the root cause. The corrective action needs implementing, someone needs to verify it worked, and we need evidence."
- **Would trust:** a tool that shows exactly which parts are potentially affected and why. **Would ignore:** "these 20 parts are at risk" with no evidence. "In aerospace, I need to be able to defend that decision."

### 2. Test engineer, drone startup

- **Last failure:** power distribution boards resetting intermittently. Logged in Jira and in a note in the build spreadsheet. There was no one place showing which drone had which board, so they went through build records and asked production. Several units turned out to have boards from the same supplier batch. **Most of a day to decide which units to hold.** They first suspected firmware, then swapped components to isolate it to hardware.
- **Follow-through:** issues came back because the immediate unit was fixed but assembly instructions weren't updated and production wasn't told. Closed means "reproduced the fix, updated the documentation, and tested a few later builds."
- **Wants:** to know immediately when a failure on one drone might affect another; today that relies on someone remembering. **Would trust:** a tool that uses existing build records without entering the same information twice. "If it creates more admin, people won't use it."

### 3. Manufacturing engineer, EV battery packs

- **Last failure:** a batch of battery modules failed end-of-line test. They stopped the process, then checked production lots, suppliers and assembly stations, and found a pattern tied to one supplier delivery. Hardest part: how many modules were affected, **including ones already built into packs**, which meant reconciling production records, supplier data and pack serial numbers. **Most of a shift to get a reliable picture.**
- **Follow-through:** fixes made on one shift come straight back if the next shift doesn't know. Corrective actions sometimes close before anyone knows the issue is gone. Wants several successful production runs before calling it closed.
- **Wants to know immediately:** which parts are affected, which finished assemblies contain them, what's still in production, what's already shipped, and who needs to act. "It has to be accurate. A false alarm on a production line can cost a lot of money."

### 4. Operations lead, satellite subsystems

- **Last failure:** a connector failed a continuity check during assembly. They checked drawings, BOMs, component records and build history and found a few other assemblies that potentially used the same connector batch, but **couldn't tell whether those were actually exposed to the same failure mechanism**. **Several days to get enough confidence to decide.**
- **Follow-through:** a corrective action was agreed, but the updated work instruction wasn't released properly; a technician followed the old one on a later build and the problem recurred. Needs "the corrective action, engineering approval, updated documentation and verification all linked together. Otherwise it's just an investigation report."
- **Would trust:** a tool that says why a component is flagged, where it's been used, and what action is needed. **Would not trust:** an automated recommendation that can't show its working. "We have to retain engineering authority over those decisions."

### 5. Production / test operations lead, electronics hardware

- **Last failure:** a run of units failing final functional test, logged in a spreadsheet, then a Jira ticket. An engineer remembered something similar from an earlier build; they found a related old ticket, but nobody had connected the two. They checked component revisions, supplier batches and build dates by hand. **A couple of days** to tell whether it was a recurring issue or a new one. Cause: a manufacturing setup problem, not a bad component.
- **Follow-through:** an engineer tells production what to change and everyone assumes it's done; nobody checks it was implemented consistently. Needs "an owner, a deadline and some evidence that the fix has actually worked."
- **Wants:** a system that automatically connects failures across builds. "If we've seen the same failure before, I want to know. If the same component is used in 50 other units, I want to know that too." **Would ignore:** "another list of alerts for us to manage."

## Synthesis

| Finding | How many | What it means for the product |
|---|---|---|
| **Scoping takes hours to days.** About 2 days, most of a day, most of a shift, several days, a couple of days. | 5 of 5 | Confirms the north-star metric. Baseline is roughly one to several working days. |
| **The data exists but is scattered** across NCR systems, test databases, Jira, spreadsheets, Teams, drawings and BOMs. | 5 of 5 | The value is connecting records the system already holds, not adding new ones. |
| **"Closed" problems came back** because the fix was never implemented, released or verified. | 5 of 5 | The closure check must cover the corrective action (updated instructions, verified on later builds), not only the part's disposition. This was the strongest finding. |
| **Trust requires showing the evidence.** A bare list of at-risk parts would be ignored. | 4 of 5 (#1, 3, 4, 5) | Every flagged unit must show why it was flagged. Suggestions must show their working and leave the decision with engineering. |
| **The cause is not always the lot.** Firmware suspected first (#2), assembly station (#3), setup problem (#5). | 3 of 5 | Keep the common-factor check across lot, config and process, and make it easy to switch scope. |
| **"Have we seen this before?"** depends on someone's memory. | 2 of 5 (#2, 5) | Show related past failures across builds automatically. |
| **No extra admin, no new alert stream.** | 2 of 5 (#2, 5) | Reuse existing build records; no duplicate entry; put the panel on the NCR instead of sending more alerts. |
| **False alarms are expensive.** | 1 of 5 (#3) | Keep "held with no defect found" as a guardrail; rank and explain instead of flagging everything. |
| **Membership is not exposure.** Same batch doesn't mean same failure mechanism. | 1 of 5 (#4) | Show exposure (usage since the failure) and the shared factor separately from "same lot". |
| **Scope includes finished and shipped goods.** | 1 of 5 (#3) | Show where each unit is now: in production, in finished assemblies, shipped. |

## What changed in the PRD because of this

1. The closure check became **verified closure**: owner, released instruction update and passing later builds, not just "the bad part is out."
2. **"Why flagged"** evidence on every at-risk unit became a P0 requirement.
3. **"Seen before"** (related past failures across builds) was added as P1.
4. A **no-extra-admin** principle was added: nothing in the feature asks people to re-enter data the system already has.
5. False-hold rate moved from a soft guardrail to one with a stated limit.

## Limits

Five conversations, mostly recalled from notes. All five described the same two problems (slow scoping and fixes that did not stick), which is a strong signal, but the counts are small and the people were not chosen at random.
