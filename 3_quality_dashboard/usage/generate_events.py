"""Write SIMULATED product event logs for the Containment feature in the PRD.

Nothing here is real customer data; the feature is a concept. The point is to show
how a PM would instrument the feature and read the funnel. Planted stories:
  * The panel launches in week 7 (behind a flag) for three pilot customers.
  * Customer C has incomplete install records, so many of its NCRs have no
    lot or serial link and drop out early in the funnel.
  * Median time to a containment decision falls after launch, mostly for
    NCRs where the panel was actually viewed.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "product_events.csv"
rng = random.Random(11)
START = datetime(2026, 9, 7, 8, 0)
LAUNCH_WEEK = 7

CUSTOMERS = {
    # name: (NCRs per week, P(failed serial with lot attached), P(view panel | eligible, post-launch))
    "Customer A": (9, 0.85, 0.80),
    "Customer B": (6, 0.80, 0.70),
    "Customer C": (8, 0.40, 0.55),
}


def main():
    rows = []
    n = 0
    for week in range(1, 13):
        post = week >= LAUNCH_WEEK
        for cust, (per_week, p_attach, p_view) in CUSTOMERS.items():
            for _ in range(per_week + rng.randint(-2, 2)):
                n += 1
                ncr = f"N{n:04d}"
                t = START + timedelta(weeks=week - 1, hours=rng.uniform(0, 120))
                ev = [(t, "ncr_opened", "")]
                attached = rng.random() < p_attach
                if attached:
                    t1 = t + timedelta(hours=rng.uniform(0.1, 2))
                    ev.append((t1, "failed_serial_attached", ""))
                viewed = post and attached and rng.random() < p_view
                if viewed:
                    t2 = t1 + timedelta(hours=rng.uniform(0.1, 3))
                    ev.append((t2, "containment_panel_viewed", ""))
                    if rng.random() < 0.85:
                        hrs = rng.lognormvariate(1.3, 0.6)  # median about 3.7 h after viewing
                        kind = "containment_task_created" if rng.random() < 0.7 else "containment_no_action"
                        ev.append((t2 + timedelta(hours=hrs), kind, "panel"))
                elif attached and rng.random() < 0.6:
                    # Containment done by hand: tasks created without the panel.
                    hrs = rng.lognormvariate(3.0, 0.6)  # median about 20 h
                    ev.append((t1 + timedelta(hours=hrs), "containment_task_created", "manual"))
                tc = max(e[0] for e in ev) + timedelta(days=rng.uniform(3, 20))
                if post and attached and rng.random() < 0.12:
                    ev.append((tc - timedelta(hours=2), "close_blocked", ""))
                    if rng.random() < 0.3:
                        ev.append((tc - timedelta(hours=1), "close_override", "part removed, record not updated"))
                ev.append((tc, "ncr_closed", ""))
                rows += [(e[0].isoformat(timespec="minutes"), cust, ncr, e[1], e[2]) for e in ev]
    rows.sort()
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts", "customer", "ncr_id", "event", "detail"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} simulated events for {n} NCRs to {OUT}")


if __name__ == "__main__":
    main()
