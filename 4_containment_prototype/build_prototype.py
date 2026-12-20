"""Build containment_app.html: a working prototype of the Containment feature.

It loads the build traceability data (synthetic sample by default), embeds it
as JSON in a single HTML page, and the page does the rest in the browser:
pick any NCR, see the at-risk list computed from the genealogy, compare lots,
create tasks, and close the NCR through the closure check. Every action is
logged as a product event and can be exported in the same CSV format that
../3_quality_dashboard/build_usage.py reads.

Usage: python build_prototype.py [--data DIR] [--out containment_app.html]
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
TRACE = HERE.parent / "1_build_traceability"
sys.path.insert(0, str(TRACE))
import ingest  # noqa: E402

TABLES = ["parts", "lots", "serials", "installs", "tests", "ncrs"]


def export(data_dir):
    con = ingest.build_db(data_dir)
    out = {}
    for t in TABLES:
        cur = con.execute(f"SELECT * FROM {t}")
        cols = [c[0] for c in cur.description]
        out[t] = [dict(zip(cols, r)) for r in cur.fetchall()]
    return out


def build(data_dir, out_path, synthetic=True):
    data = export(data_dir)
    data["synthetic"] = synthetic
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    page = (HERE / "app_template.html").read_text().replace("/*__DATA__*/null", blob)
    Path(out_path).write_text(page)
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=TRACE / "data" / "sample")
    ap.add_argument("--out", default=HERE / "containment_app.html")
    a = ap.parse_args()
    d = build(a.data, a.out, Path(a.data).resolve() == (TRACE / "data" / "sample").resolve())
    print(f"Wrote {a.out} with {len(d['ncrs'])} NCRs and {len(d['serials'])} serials")
