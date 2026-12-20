# Interview guide: what happens after a part fails

**Goal:** find out whether "what else is at risk, and did the fix happen?" is a real, frequent pain, for whom, and how people handle it today. You are learning, not pitching. Don't show the mockup until the last 5 minutes, if at all.

**Who (aim for 5 to 8):** quality engineers, test leads and manufacturing engineers at hardware startups; leads on Stanford student teams (rocketry, satellites, drones, Formula SAE); your own drone teammates. Mix at least 2 people from companies with real production.

**Length:** 25 to 30 minutes. Ask permission to take notes.

## Questions

**Warm-up (3 min)**
1. What do you build, and what's your role in it?
2. Roughly how many units or builds go through test in a month?

**The last failure (10 min). Get one specific story.**
3. Tell me about the last time a part failed in test or in the field. What happened?
4. After you knew which part failed, what did you do next? Then what?
5. How did you figure out whether other units had the same problem? What tools did you open?
6. How long did that take, from finding the failure to knowing what else was affected?
7. Who else had to be involved?

**Closing the loop (7 min)**
8. How do you know the fix actually happened, for example that a bad part was really removed?
9. Has a problem you thought was closed ever come back? What happened?
10. If an auditor or customer asked tomorrow what you contained and why, how would you show them?

**Data and tools (5 min)**
11. Where do part, serial and test records live today? What's missing or messy?
12. What would you not trust software to decide for you here?

**Wrap-up (3 min)**
13. If you could fix one thing about how failures are handled, what would it be?
14. Who else should I talk to?

**Tips:** Ask "what did you actually do last time?", not "would you use…?" Ask "why?" and "tell me more" after short answers. Write exact words when someone says something strongly.

## Notes template (one per interview)

| Field | Notes |
|---|---|
| Date, role, team type | |
| Failure story in 2 sentences | |
| How they found affected units | |
| Time to know what else was affected | |
| Tools used | |
| Ever had a "closed" problem come back? | |
| Strongest exact quote | |
| Surprise: what I didn't expect | |

## Synthesis (after 5+ interviews)

- How many people described finding affected units by hand? Median time?
- How many had a closed problem come back?
- Which persona felt the pain most?
- What would change the PRD: [ ]

Only record what people actually said.
