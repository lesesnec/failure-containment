"""Load build and test CSVs into a SQLite database.

Test logs arrive in more than one format (columns get renamed, dates change
format, enums change case). Each known format is mapped to the canonical
`tests` table here, and any file with columns we do not recognise is
rejected loudly instead of being half-loaded.

Usage: python ingest.py [data_dir] [db_path]
"""
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent

# Canonical column -> source column, per known test-log format.
TEST_FORMATS = {
    "v1": {
        "signature": {"id", "aircraft", "type", "flight", "date", "fw", "result", "failure"},
        "map": {"test_id": "id", "serial": "aircraft", "stage": "type", "flight_no": "flight",
                "test_date": "date", "firmware": "fw", "result": "result", "failure_mode": "failure"},
        "date_format": "%m/%d/%Y",
    },
    "v2": {
        "signature": {"test_id", "unit_serial", "stage", "flight_no", "test_date", "firmware_version",
                      "duration_min", "outcome", "failure_mode"},
        "map": {"test_id": "test_id", "serial": "unit_serial", "stage": "stage", "flight_no": "flight_no",
                "test_date": "test_date", "firmware": "firmware_version", "duration_min": "duration_min",
                "result": "outcome", "failure_mode": "failure_mode"},
        "date_format": "%Y-%m-%d",
    },
}

TABLE_FILES = ["parts", "bom", "lots", "serials", "installs", "operations"]


class UnknownFormat(ValueError):
    pass


def detect_format(header):
    cols = set(header)
    for name, fmt in TEST_FORMATS.items():
        if cols == fmt["signature"]:
            return name
    raise UnknownFormat(f"Unrecognised test log columns: {sorted(cols)}. Add a mapping to TEST_FORMATS.")


def normalise_test_row(row, fmt_name):
    fmt = TEST_FORMATS[fmt_name]
    out = {canon: row.get(src, "") for canon, src in fmt["map"].items()}
    out["test_date"] = datetime.strptime(out["test_date"], fmt["date_format"]).date().isoformat()
    out["stage"] = out["stage"].strip().lower()
    out["result"] = out["result"].strip().lower()
    out["flight_no"] = int(out["flight_no"]) if out.get("flight_no") else None
    out["duration_min"] = float(out["duration_min"]) if out.get("duration_min") else None
    out["failure_mode"] = out["failure_mode"].strip() or None
    out["source_format"] = fmt_name
    return out


def blank_to_none(row):
    return {k: (v if v != "" else None) for k, v in row.items()}


def build_db(data_dir, db_path=":memory:"):
    data_dir = Path(data_dir)
    con = sqlite3.connect(db_path)
    con.executescript((HERE / "schema.sql").read_text())

    for table in TABLE_FILES:
        with open(data_dir / f"{table}.csv", newline="") as f:
            rows = [blank_to_none(r) for r in csv.DictReader(f)]
        if rows:
            cols = list(rows[0])
            con.executemany(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                            [tuple(r[c] for c in cols) for r in rows])

    for path in sorted(data_dir.glob("test_log_*.csv")):
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            fmt = detect_format(reader.fieldnames)
            rows = [normalise_test_row(r, fmt) for r in reader]
        con.executemany(
            "INSERT INTO tests (test_id, serial, stage, flight_no, test_date, firmware, duration_min, result,"
            " failure_mode, source_format) VALUES (:test_id, :serial, :stage, :flight_no, :test_date, :firmware,"
            " :duration_min, :result, :failure_mode, :source_format)", rows)

    # NCRs reference tests, so load them last.
    with open(data_dir / "ncrs.csv", newline="") as f:
        rows = [blank_to_none(r) for r in csv.DictReader(f)]
    if rows:
        cols = list(rows[0])
        con.executemany(f"INSERT INTO ncrs ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                        [tuple(r[c] for c in cols) for r in rows])
    con.commit()
    return con


if __name__ == "__main__":
    data = sys.argv[1] if len(sys.argv) > 1 else HERE / "data" / "sample"
    db = sys.argv[2] if len(sys.argv) > 2 else HERE / "data" / "build.db"
    Path(db).unlink(missing_ok=True)
    con = build_db(data, db)
    for t in ("serials", "installs", "tests", "ncrs"):
        print(f"{t:10s} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:4d} rows")
    print(f"Database written to {db}")
