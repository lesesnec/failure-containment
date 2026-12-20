import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import generate_sample  # noqa: E402
import ingest  # noqa: E402
import trace  # noqa: E402


@pytest.fixture(scope="module")
def con():
    generate_sample.main()
    return ingest.build_db(ROOT / "data" / "sample")


def test_both_log_formats_load_into_one_table(con):
    fmts = dict(con.execute("SELECT source_format, COUNT(*) FROM tests GROUP BY source_format").fetchall())
    assert set(fmts) == {"v1", "v2"}
    # Enums and dates are normalised whatever the source format was.
    assert {r[0] for r in con.execute("SELECT DISTINCT result FROM tests")} == {"pass", "fail"}
    assert all(len(r[0]) == 10 and r[0][4] == "-" for r in con.execute("SELECT test_date FROM tests"))


def test_unknown_log_format_is_rejected():
    with pytest.raises(ingest.UnknownFormat):
        ingest.detect_format(["when", "what", "ok"])


def test_tree_as_of_shows_removed_part_before_removal(con):
    before = trace.tree(con, "SAR-002", "2026-09-30")
    after = trace.tree(con, "SAR-002")
    assert "MTR-410-0014" in before and "MTR-410-0014" not in after
    lift = [k for k in after if k.startswith("MTR-410")]
    assert len(lift) == 4


def test_top_level_walks_through_subassembly(con):
    assert trace.top_level(con, "GPS-220-0001") == "SAR-001"


def test_impact_lists_lot_siblings_and_skips_failed_serial(con):
    r = trace.impact(con, "NCR-001")
    serials = {s["serial"] for s in r["suspect"]}
    assert "MTR-410-0014" not in serials
    assert "MTR-410-0017" in serials
    rates = {lot: n for lot, _, n, _ in r["lot_rates"]}
    assert rates["L-MTR-2411"] > rates["L-MTR-2409"]


def test_bom_check_flags_unexecuted_disposition(con):
    assert trace.bom_check(con, "SAR-001") == []
    assert any("NCR-002" in f for f in trace.bom_check(con, "SAR-002"))


def test_templates_match_sample_headers():
    for t in (ROOT / "templates").glob("*.csv"):
        sample = ROOT / "data" / "sample" / t.name
        with open(t) as a, open(sample) as b:
            assert next(csv.reader(a)) == next(csv.reader(b)), t.name
