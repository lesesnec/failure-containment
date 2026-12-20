"""Build traceability queries over the database that ingest.py builds.

Commands:
  tree SERIAL [--as-of YYYY-MM-DD]   as-built genealogy of a unit
  where-used LOT_OR_SERIAL           top-level aircraft that contain it now
  impact NCR_ID                      containment list for a nonconformance
  bom-check SERIAL                   as-built vs design BOM
  history SERIAL                     installs, tests flown and NCRs for one part
"""
import argparse
import sqlite3
from collections import Counter
from pathlib import Path

DEFAULT_DB = Path(__file__).parent / "data" / "build.db"


def _installed_filter(as_of):
    if as_of is None:
        return "removed_at IS NULL", ()
    return "installed_at <= ? AND (removed_at IS NULL OR removed_at > ?)", (as_of, as_of)


def children(con, serial, as_of=None):
    cond, args = _installed_filter(as_of)
    return [r[0] for r in con.execute(
        f"SELECT child_serial FROM installs WHERE parent_serial = ? AND {cond} ORDER BY child_serial",
        (serial, *args))]


def tree(con, serial, as_of=None):
    """Nested dict {serial: {child: {...}}} of what is installed in `serial`."""
    return {c: tree(con, c, as_of) for c in children(con, serial, as_of)}


def parent(con, serial, as_of=None):
    cond, args = _installed_filter(as_of)
    row = con.execute(f"SELECT parent_serial FROM installs WHERE child_serial = ? AND {cond}",
                      (serial, *args)).fetchone()
    return row[0] if row else None


def top_level(con, serial, as_of=None):
    """Walk up the genealogy to the outermost assembly. Returns None if not installed."""
    p = parent(con, serial, as_of)
    if p is None:
        return None
    while True:
        up = parent(con, p, as_of)
        if up is None:
            return p
        p = up


def where_used(con, lot_or_serial):
    """Map each serial in the lot (or the single serial) to its current top-level unit."""
    serials = [r[0] for r in con.execute("SELECT serial FROM serials WHERE lot_id = ? ORDER BY serial",
                                         (lot_or_serial,))] or [lot_or_serial]
    return {s: top_level(con, s) for s in serials}


def lot_failure_rates(con, part_number):
    """NCR count per lot of a part, against how many serials of that lot were ever installed."""
    return con.execute("""
        SELECT s.lot_id,
               COUNT(DISTINCT i.child_serial) AS installed,
               COUNT(DISTINCT n.ncr_id)      AS ncrs,
               COUNT(DISTINCT n.serial)      AS failed_serials
        FROM serials s
        LEFT JOIN installs i ON i.child_serial = s.serial
        LEFT JOIN ncrs n     ON n.serial = s.serial
        WHERE s.part_number = ?
        GROUP BY s.lot_id ORDER BY s.lot_id""", (part_number,)).fetchall()


def impact(con, ncr_id):
    """Everything a quality engineer needs to contain one NCR."""
    ncr = con.execute("SELECT n.ncr_id, n.serial, n.failure_mode, n.opened, n.status, s.part_number, s.lot_id "
                      "FROM ncrs n JOIN serials s ON s.serial = n.serial WHERE n.ncr_id = ?",
                      (ncr_id,)).fetchone()
    if ncr is None:
        raise SystemExit(f"No NCR {ncr_id}")
    _, failed, mode, opened, status, pn, lot = ncr
    result = {"ncr": ncr_id, "failed_serial": failed, "part_number": pn, "lot": lot,
              "failure_mode": mode, "opened": opened, "status": status, "suspect": []}
    if lot is None:
        return result
    for s, unit in where_used(con, lot).items():
        if s == failed:
            continue
        flights_since = 0
        if unit:
            flights_since = con.execute(
                "SELECT COUNT(*) FROM tests WHERE serial = ? AND stage = 'flight' AND test_date >= ?",
                (unit, opened)).fetchone()[0]
        prior = con.execute("SELECT COUNT(*) FROM ncrs WHERE serial = ?", (s,)).fetchone()[0]
        result["suspect"].append({"serial": s, "installed_in": unit or "stock",
                                  "flights_since_ncr": flights_since, "own_ncrs": prior})
    result["lot_rates"] = lot_failure_rates(con, pn)
    return result


def bom_check(con, serial):
    """Compare what is installed (now) with the design BOM, recursively. Returns a list of findings."""
    findings = []
    pn = con.execute("SELECT part_number FROM serials WHERE serial = ?", (serial,)).fetchone()[0]
    design = dict(con.execute("SELECT child_pn, qty FROM bom WHERE parent_pn = ?", (pn,)).fetchall())
    kids = children(con, serial)
    built = Counter(con.execute("SELECT part_number FROM serials WHERE serial = ?", (k,)).fetchone()[0]
                    for k in kids)
    for child_pn in sorted(set(design) | set(built)):
        want, have = design.get(child_pn, 0), built.get(child_pn, 0)
        if want != have:
            findings.append(f"{serial}: {child_pn} expected {want}, installed {have}")
    for k in kids:
        quarantined = con.execute("SELECT status FROM serials WHERE serial = ?", (k,)).fetchone()[0]
        if quarantined != "active":
            findings.append(f"{serial}: {k} is installed but marked {quarantined}")
        for nid, disp in con.execute(
                "SELECT ncr_id, disposition FROM ncrs WHERE serial = ? AND disposition IN ('scrap', 'return-to-vendor')",
                (k,)):
            findings.append(f"{serial}: {k} is still installed although {nid} dispositioned it {disp}")
        findings += bom_check(con, k)
    return findings


def history(con, serial):
    events = []
    for parent_s, inst, rem, reason in con.execute(
            "SELECT parent_serial, installed_at, removed_at, reason FROM installs WHERE child_serial = ?", (serial,)):
        events.append((inst, f"installed in {parent_s}"))
        if rem:
            events.append((rem, f"removed from {parent_s}" + (f" ({reason})" if reason else "")))
            end = rem
        else:
            end = "9999-12-31"
        unit = top_level(con, parent_s, inst) or parent_s
        for tid, date, res, fm in con.execute(
                "SELECT test_id, test_date, result, failure_mode FROM tests WHERE serial = ? "
                "AND test_date >= ? AND test_date < ?", (unit, inst, end)):
            events.append((date, f"{tid} on {unit}: {res}" + (f" ({fm})" if fm else "")))
    for nid, opened, closed, fm in con.execute(
            "SELECT ncr_id, opened, closed, failure_mode FROM ncrs WHERE serial = ?", (serial,)):
        events.append((opened, f"{nid} opened: {fm}"))
        if closed:
            events.append((closed, f"{nid} closed"))
    return sorted(events)


def _print_tree(t, indent=0):
    for k, sub in t.items():
        print("  " * indent + "- " + k)
        _print_tree(sub, indent + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=DEFAULT_DB)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tree"); t.add_argument("serial"); t.add_argument("--as-of")
    sub.add_parser("where-used").add_argument("item")
    sub.add_parser("impact").add_argument("ncr")
    sub.add_parser("bom-check").add_argument("serial")
    sub.add_parser("history").add_argument("serial")
    a = ap.parse_args()
    con = sqlite3.connect(a.db)

    if a.cmd == "tree":
        print(a.serial + (f" (as of {a.as_of})" if a.as_of else " (current)"))
        _print_tree(tree(con, a.serial, a.as_of), 1)
    elif a.cmd == "where-used":
        for s, unit in where_used(con, a.item).items():
            print(f"{s:16s} -> {unit or 'not installed'}")
    elif a.cmd == "impact":
        r = impact(con, a.ncr)
        print(f"{r['ncr']} ({r['status']}): {r['failure_mode']} on {r['failed_serial']}, lot {r['lot']}, opened {r['opened']}")
        if r.get("lot_rates"):
            print("\nFailure history by lot for", r["part_number"])
            print(f"  {'lot':12s} {'installed':>9s} {'NCRs':>5s} {'failed serials':>15s}")
            for lot, inst, n, fs in r["lot_rates"]:
                print(f"  {lot:12s} {inst:9d} {n:5d} {fs:15d}")
        print(f"\nOther serials from lot {r['lot']} (containment list):")
        for s in r["suspect"]:
            flag = "  <- flying, inspect" if s["flights_since_ncr"] else ""
            print(f"  {s['serial']:16s} in {s['installed_in']:8s} flights since NCR: {s['flights_since_ncr']:2d}"
                  f"  own NCRs: {s['own_ncrs']}{flag}")
    elif a.cmd == "bom-check":
        f = bom_check(con, a.serial)
        print("\n".join(f) if f else f"{a.serial}: as-built matches design BOM")
    elif a.cmd == "history":
        for date, what in history(con, a.serial):
            print(f"{date}  {what}")


if __name__ == "__main__":
    main()
