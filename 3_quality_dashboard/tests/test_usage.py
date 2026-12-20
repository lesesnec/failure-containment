import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "usage"))

import build_usage  # noqa: E402
import generate_events  # noqa: E402


def test_usage_page_builds_and_funnel_narrows(tmp_path):
    generate_events.main()
    r = build_usage.build(HERE / "usage" / "product_events.csv", 7, tmp_path / "u.html")
    counts = [s["ncrs"] for s in r["funnel"]]
    assert counts == sorted(counts, reverse=True)
    assert r["after"] < r["before"]
    assert "Simulated product events" in (tmp_path / "u.html").read_text()
    # Customer C is the planted low-data customer.
    assert min(r["adopt"], key=lambda a: a["eligible_rate"])["customer"] == "Customer C"
