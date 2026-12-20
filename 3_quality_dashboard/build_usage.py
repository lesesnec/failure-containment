"""Build usage_funnel.html: how a PM would read the Containment feature's launch.

Usage: python build_usage.py [--events usage/product_events.csv] [--launch-week 7]

The default event log is SIMULATED (usage/generate_events.py). The page says so.
"""
import argparse
import csv
import re
import sqlite3
import statistics
from datetime import date, datetime
from pathlib import Path

from build_dashboard import CSS, data_view, esc, hbar, pct, table, tile

HERE = Path(__file__).parent
WEEK0 = date(2026, 9, 7)


def load(events_csv):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE events (ts TEXT, customer TEXT, ncr_id TEXT, event TEXT, detail TEXT, week INTEGER)")
    with open(events_csv, newline="") as f:
        rows = [(r["ts"], r["customer"], r["ncr_id"], r["event"], r["detail"],
                 (datetime.fromisoformat(r["ts"]).date() - WEEK0).days // 7 + 1) for r in csv.DictReader(f)]
    con.executemany("INSERT INTO events VALUES (?,?,?,?,?,?)", rows)
    return con


def run(con, launch):
    text = (HERE / "usage" / "usage_queries.sql").read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    out = {}
    for name, sql in zip(parts[1::2], parts[2::2]):
        cur = con.execute(sql, {"launch": launch})
        cols = [c[0] for c in cur.description]
        out[name] = [dict(zip(cols, r)) for r in cur.fetchall()]
    return out


def build(events_csv, launch, out_path, simulated=True):
    q = run(load(events_csv), launch)
    funnel = q["funnel"]
    top = funnel[0]["ncrs"] or 1
    for r in funnel:
        r["share"] = f'{pct(r["ncrs"] / top)} of opened'
    adopt = [dict(r, view_rate=(r["viewed"] / r["eligible"] if r["eligible"] else 0),
                  eligible_rate=r["eligible"] / r["ncrs"]) for r in q["adoption_by_customer"]]

    groups = {}
    for r in q["decision_times"]:
        groups.setdefault(r["grp"], []).append(r["hours"])
    order = ["Before launch", "After launch, by hand", "After launch, panel used"]
    med = [{"group": g, "hours": statistics.median(groups[g]), "n": f"{len(groups[g])} NCRs"} for g in order if g in groups]
    before = next((m["hours"] for m in med if m["group"] == "Before launch"), None)
    after_all = [r["hours"] for r in q["decision_times"] if r["week"] >= launch]
    after = statistics.median(after_all) if after_all else None
    weekly = []
    for wk in sorted({r["week"] for r in q["decision_times"]}):
        hs = [r["hours"] for r in q["decision_times"] if r["week"] == wk]
        weekly.append({"week": f"Week {wk}" + (" (launch)" if wk == launch else ""), "hours": statistics.median(hs),
                       "n": f"{len(hs)} NCRs"})
    cc = q["closure_check"][0]

    worst = min(adopt, key=lambda r: r["eligible_rate"]) if adopt else None
    findings = []
    if before and after:
        findings.append(f"Median time to a containment decision went from <b>{before:.0f} h</b> before launch to "
                        f"<b>{after:.0f} h</b> after (all NCRs, panel or not).")
    if worst:
        findings.append(f"<b>{esc(worst['customer'])}</b> attaches a failed serial to only {pct(worst['eligible_rate'])} of NCRs, "
                        "so {pct(1 - worst['eligible_rate'])} of its NCRs never reach the panel. Likely an as-built data problem, not a UI problem "
                        "(PRD requirement R10).")
    vf = next(r for r in funnel if r["step"] == "Panel viewed")["ncrs"]
    dec = next(r for r in funnel if r["step"] == "Decision in panel")["ncrs"]
    if vf:
        findings.append(f"{pct(1 - dec / vf)} of NCRs where the panel was viewed have no decision recorded in it. "
                        "Next step: watch sessions or interview to find out why.")
    if cc["blocked"] and cc["overridden"] / cc["blocked"] > 0.2:
        findings.append(f"The closure check was overridden on {cc['overridden']} of {cc['blocked']} blocked NCRs, above the 20% "
                        "guardrail. Read the override reasons: if parts were removed but not recorded, fix the removal "
                        "workflow, not the rule. (Small sample.)")
    findings.append("Caution: NCRs where people chose to use the panel may be easier ones. Before and after by customer, "
                    "or a flag rollout by line, is a fairer comparison than panel vs. by hand.")

    banner = ('<div class="banner">▲ Simulated product events for a concept feature. Not real customer data.</div>'
              if simulated else "")
    tiles = "".join([
        tile("Median hours to decision, before", f"{before:.0f}" if before else "n/a", "NCR opened to containment decision"),
        tile("Median hours to decision, after", f"{after:.0f}" if after else "n/a", "north-star metric"),
        tile("Panel view rate", pct(vf / funnel[1]["ncrs"]) if funnel[1]["ncrs"] else "n/a", "of eligible NCRs after launch"),
        tile("Closure check: blocked", str(cc["blocked"]), f'of {cc["closed"]} closed NCRs after launch'),
        tile("Override rate", pct(cc["overridden"] / cc["blocked"]) if cc["blocked"] else "n/a", "guardrail: review above 20%",
             "warn" if cc["blocked"] and cc["overridden"] / cc["blocked"] > 0.2 else "ok"),
    ])
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Containment feature: usage funnel</title>
<style>{CSS}</style></head><body><div class="viz-root"><div class="wrap">
<h1>Containment feature: usage funnel</h1><div class="muted">Pilot with 3 customers · launched week {launch} ·
metrics defined in the <a href="../2_product/prd.md">PRD</a> · <a href="dashboard.html">quality dashboard</a></div>
{banner}
<div class="tiles">{tiles}</div>
<div class="card" style="margin-bottom:16px"><h2>What the PM should take away</h2>
{''.join(f'<div class="finding">{f}</div>' for f in findings)}</div>
<div class="grid">
<div class="card"><h2>Funnel after launch</h2><p class="q">Where do NCRs drop out before a containment decision?</p>
{hbar(funnel, "step", "ncrs", note_key="share")}{data_view(funnel, ["step", "ncrs"])}</div>
<div class="card"><h2>Panel view rate by customer</h2><p class="q">Of NCRs with a failed serial attached, share where the panel was viewed.</p>
{hbar(adopt, "customer", "view_rate", pct, note_key="eligible")}{data_view(adopt, ["customer", "ncrs", "eligible", "viewed"])}</div>
<div class="card"><h2>Share of NCRs with a failed serial attached</h2><p class="q">Which customers' data lets the feature work at all?</p>
{hbar(adopt, "customer", "eligible_rate", pct, note_key="ncrs")}{data_view(adopt, ["customer", "ncrs", "eligible"])}</div>
<div class="card"><h2>Median hours to containment decision</h2><p class="q">Before launch, and after launch with and without the panel.</p>
{hbar(med, "group", "hours", lambda v: f"{v:.1f} h", note_key="n")}{data_view(med)}</div>
</div>
<div class="card"><h2>Median hours to decision, by week</h2><p class="q">Did the north-star metric move at launch?</p>
{hbar(weekly, "week", "hours", lambda v: f"{v:.1f} h", note_key="n", width=1060)}{data_view(weekly)}</div>
</div></div></body></html>"""
    Path(out_path).write_text(page)
    return {"before": before, "after": after, "funnel": funnel, "adopt": adopt, "closure": cc}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", default=HERE / "usage" / "product_events.csv")
    ap.add_argument("--launch-week", type=int, default=7)
    ap.add_argument("--out", default=HERE / "usage_funnel.html")
    a = ap.parse_args()
    simulated = Path(a.events).resolve() == (HERE / "usage" / "product_events.csv").resolve()
    r = build(a.events, a.launch_week, a.out, simulated)
    print(f"Wrote {a.out}: median hours to decision {r['before']:.1f} -> {r['after']:.1f}")
