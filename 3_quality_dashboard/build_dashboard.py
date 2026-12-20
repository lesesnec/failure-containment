"""Build a one-file HTML quality dashboard from the traceability database.

Usage: python build_dashboard.py [--data DIR] [--as-of YYYY-MM-DD] [--out dashboard.html]

It rebuilds the database from the CSVs in --data (default: the synthetic
sample in ../1_build_traceability/data/sample), runs every query in
queries.sql and writes a static page with inline SVG charts. No server and
no JavaScript libraries, so the page can be opened from disk or GitHub Pages.
"""
import argparse
import html
import re
import statistics
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
TRACE = HERE.parent / "1_build_traceability"
sys.path.insert(0, str(TRACE))
import ingest  # noqa: E402


def load_queries():
    text = (HERE / "queries.sql").read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def run_all(con, as_of):
    out = {}
    for name, sql in load_queries().items():
        cur = con.execute(sql, {"as_of": as_of} if ":as_of" in sql else {})
        cols = [c[0] for c in cur.description]
        out[name] = [dict(zip(cols, r)) for r in cur.fetchall()]
    return out


esc = html.escape


def pct(x):
    return "n/a" if x is None else f"{x * 100:.0f}%"


def hbar(rows, label_key, value_key, fmt=str, note_key=None, width=560):
    """Horizontal bar chart as inline SVG. One series, so no legend; values are direct-labelled."""
    bar_h, gap, label_w, value_w = 22, 10, 250, 60
    plot_w = width - label_w - value_w
    vmax = max([r[value_key] for r in rows] + [1e-9])
    h = len(rows) * (bar_h + gap) + 4
    out = [f'<svg class="chart" viewBox="0 0 {width} {h}" role="img" width="100%">']
    for i, r in enumerate(rows):
        y = i * (bar_h + gap) + 2
        v = r[value_key]
        w = max(plot_w * v / vmax, 0)
        tip = f"{r[label_key]}: {fmt(v)}" + (f" ({r[note_key]})" if note_key else "")
        out.append(f'<g class="mark"><title>{esc(tip)}</title>'
                   f'<rect x="0" y="{y - 1}" width="{width}" height="{bar_h + 2}" fill="transparent"/>'
                   f'<text x="{label_w - 10}" y="{y + bar_h * 0.68}" text-anchor="end" class="lbl">{esc(str(r[label_key]))}</text>')
        if w > 0:
            # Data end rounded, baseline end square: a 4px-radius rect overlapped by a square cap.
            out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="4" class="bar"/>'
                       f'<rect x="{label_w}" y="{y}" width="{min(w, 4):.1f}" height="{bar_h}" class="bar"/>')
        out.append(f'<text x="{label_w + w + 8:.1f}" y="{y + bar_h * 0.68}" class="val">{esc(fmt(v))}</text></g>')
    out.append(f'<line x1="{label_w}" x2="{label_w}" y1="0" y2="{h}" class="axis"/></svg>')
    return "".join(out)


def table(rows, cols=None):
    if not rows:
        return '<p class="muted">None.</p>'
    cols = cols or list(rows[0])
    head = "".join(f"<th>{esc(c.replace('_', ' '))}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{esc('' if r[c] is None else str(r[c]))}</td>" for c in cols) + "</tr>"
                   for r in rows)
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def data_view(rows, cols=None):
    return f'<details><summary>Show data</summary>{table(rows, cols)}</details>'


def tile(label, value, sub="", status=None):
    badge = ""
    if status == "warn":
        badge = '<span class="badge warn">▲ Needs action</span>'
    elif status == "ok":
        badge = '<span class="badge ok">● On track</span>'
    return (f'<div class="tile"><div class="tlabel">{esc(label)}</div><div class="tvalue">{esc(value)}</div>'
            f'<div class="tsub">{esc(sub)}</div>{badge}</div>')


CSS = """
.viz-root{color-scheme:light;--surface-1:#ffffff;--surface-2:#f5f5f4;--text-primary:#191919;--text-secondary:#666666;
--border:#e2e2e0;--series-1:#257de0;--warn:#b54708;--warn-bg:#fff4e5;--ok:#027a48;--ok-bg:#ecfdf3}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;
--surface-2:#222222;--text-primary:#efefef;--text-secondary:#9c9c9c;--border:#333333;--series-1:#338ced;--warn:#f5a35c;
--warn-bg:#3a2612;--ok:#4ed39a;--ok-bg:#10301f}}
*{box-sizing:border-box}body{margin:0}
.viz-root{background:var(--surface-2);color:var(--text-primary);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;min-height:100vh;padding:28px}
.wrap{max-width:1120px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px}h2{font-size:15px;margin:0 0 2px}.muted,.q{color:var(--text-secondary)}.q{margin:0 0 12px;font-size:13px}
.banner{background:var(--warn-bg);color:var(--warn);border-radius:8px;padding:8px 12px;margin:12px 0 20px;font-size:13px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:16px}
.tile,.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:14px 16px}
.tlabel{font-size:12px;color:var(--text-secondary)}.tvalue{font-size:28px;font-weight:600;margin:2px 0}.tsub{font-size:12px;color:var(--text-secondary)}
.badge{display:inline-block;margin-top:6px;font-size:11px;padding:2px 8px;border-radius:99px}.badge.warn{background:var(--warn-bg);color:var(--warn)}.badge.ok{background:var(--ok-bg);color:var(--ok)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px;margin-bottom:16px}
.chart .bar{fill:var(--series-1)}.chart .lbl{fill:var(--text-primary);font-size:12px}.chart .val{fill:var(--text-secondary);font-size:12px}
.chart .axis{stroke:var(--border);stroke-width:1}.chart .mark:hover .bar{opacity:.8}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:12.5px;margin-top:6px}th,td{text-align:left;padding:5px 8px;border-bottom:1px solid var(--border);white-space:nowrap}
th{color:var(--text-secondary);font-weight:500}details{margin-top:8px}summary{cursor:pointer;color:var(--text-secondary);font-size:12px}
.finding{border-left:3px solid var(--warn);padding-left:10px;margin:8px 0}
"""


def build(data_dir, as_of, out_path, sample=True):
    con = ingest.build_db(data_dir)
    q = run_all(con, as_of)
    fpy, fl, nc = q["first_pass_yield"][0], q["flight_summary"][0], q["ncr_summary"][0]
    days = [r["days"] for r in q["days_to_close"]]
    median_close = statistics.median(days) if days else None
    unexec, repeats = q["unexecuted_dispositions"], q["repeat_failures"]

    flights = {r["config"]: r["flights"] for r in q["flights_by_config"]}
    gps = [{"config": c, "rate": sum(r["failed"] for r in q["failures_by_config"]
                                     if r["config"] == c and r["failure_mode"].startswith("GPS")) / n,
            "flights": n} for c, n in flights.items()]
    lots = [dict(r, label=f'{r["lot_id"]} ({r["part_number"]})') for r in q["lot_ncr_rate"] if r["ncrs"]]

    tiles = "".join([
        tile("First-pass yield", pct(fpy["fpy"]), f'{fpy["passed_first_time"]} of {fpy["units"]} aircraft passed bench + ground first time'),
        tile("Flight pass rate", pct(fl["pass_rate"]), f'{fl["passed"]} of {fl["flights"]} flights'),
        tile("Open NCRs", str(nc["open_ncrs"]), f'of {nc["total_ncrs"]} total', "warn" if nc["open_ncrs"] else "ok"),
        tile("Median days to close", f"{median_close:.0f}" if median_close is not None else "n/a", "closed NCRs"),
        tile("Dispositions not executed", str(len(unexec)), "scrapped / RTV parts still installed", "warn" if unexec else "ok"),
    ])

    findings = []
    if lots:
        top = lots[0]
        findings.append(f'Lot <b>{esc(top["lot_id"])}</b> has {top["ncrs"]} NCRs across {top["installed"]} installed units '
                        f'({top["ncrs_per_unit"]:.2f} per unit).')
    for r in unexec:
        findings.append(f'<b>{esc(r["serial"])}</b> was dispositioned {esc(r["disposition"])} on {esc(r["ncr_id"])} '
                        f'but is still installed in {esc(r["still_in"])}.')
    for r in repeats:
        findings.append(f'<b>{esc(r["serial"])}</b> failed {r["ncrs"]} times ({esc(r["ncr_ids"])}).')
    for r in q["rows_by_source_format"]:
        if r["flights_without_duration"]:
            findings.append(f'{r["flights_without_duration"]} flights from the <b>{esc(r["source_format"])}</b> log format have no '
                            f'duration, so logged flight hours ({fl["logged_hours"]} h) are understated.')

    banner = ('<div class="banner">▲ Synthetic sample data. Numbers on this page are made up to demonstrate the tool. '
              'Load real build and test records to use it.</div>') if sample else ""

    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>UAS build quality dashboard</title>
<style>{CSS}</style></head><body><div class="viz-root"><div class="wrap">
<h1>UAS build quality dashboard</h1><div class="muted">As of {esc(as_of)} · source: build traceability database · <a href="usage_funnel.html">product usage funnel</a></div>
{banner}
<div class="tiles">{tiles}</div>
<div class="card" style="margin-bottom:16px"><h2>What needs attention</h2>
{''.join(f'<div class="finding">{f}</div>' for f in findings) or '<p class="muted">Nothing flagged.</p>'}</div>
<div class="grid">
<div class="card"><h2>Failure modes</h2><p class="q">Which failures should we fix first? NCR count by failure mode.</p>
{hbar(q["failure_pareto"], "failure_mode", "ncrs")}{data_view(q["failure_pareto"])}</div>
<div class="card"><h2>NCRs per installed unit, by supplier lot</h2><p class="q">Is a failure tied to a lot? Lots with at least one NCR.</p>
{hbar(lots, "label", "ncrs_per_unit", lambda v: f"{v:.2f}", note_key="supplier")}{data_view(q["lot_ncr_rate"])}</div>
<div class="card"><h2>GPS glitch rate by config version</h2><p class="q">Did a config change cause a regression? Share of flights with a GPS glitch.</p>
{hbar(gps, "config", "rate", pct, note_key="flights")}{data_view(q["failures_by_config"])}</div>
<div class="card"><h2>Flight pass rate by month</h2><p class="q">Is flight testing getting more reliable?</p>
{hbar(q["monthly_flights"], "month", "pass_rate", pct, note_key="flights")}{data_view(q["monthly_flights"])}</div>
</div>
<div class="card" style="margin-bottom:16px"><h2>Open NCR aging</h2>{table(q["open_ncr_aging"])}</div>
<div class="grid">
<div class="card"><h2>Repeat failures</h2>{table(repeats)}</div>
<div class="card"><h2>Dispositions not executed</h2>{table(unexec)}</div>
</div>
<div class="card"><h2>Data health: test log formats</h2><p class="q">Rows by source format. A new format with missing columns shows up here before it skews a metric.</p>
{table(q["rows_by_source_format"])}</div>
</div></div></body></html>"""
    Path(out_path).write_text(page)
    return q


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=TRACE / "data" / "sample")
    ap.add_argument("--as-of", default=date.today().isoformat())
    ap.add_argument("--out", default=HERE / "dashboard.html")
    a = ap.parse_args()
    is_sample = Path(a.data).resolve() == (TRACE / "data" / "sample").resolve()
    build(a.data, a.as_of, a.out, sample=is_sample)
    print(f"Wrote {a.out}")
