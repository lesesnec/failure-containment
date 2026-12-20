import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "1_build_traceability"))

import build_dashboard  # noqa: E402
import generate_sample  # noqa: E402


def test_dashboard_builds_and_flags_planted_issues(tmp_path):
    generate_sample.main()
    out = tmp_path / "d.html"
    q = build_dashboard.build(HERE.parent / "1_build_traceability" / "data" / "sample", "2026-12-20", out)
    page = out.read_text()
    assert "Synthetic sample data" in page
    assert q["lot_ncr_rate"][0]["lot_id"] == "L-MTR-2411"
    assert {r["serial"] for r in q["unexecuted_dispositions"]} == {"MTR-410-0015", "MTR-410-0019"}
    assert q["first_pass_yield"][0]["fpy"] == 0.75
