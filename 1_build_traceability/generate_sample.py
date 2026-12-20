"""Write a SYNTHETIC sample dataset for the traceability tool.

Every row this script writes is made up. It exists so the tool and the
dashboard run end to end before real build and flight-test records are
loaded. Replace data/sample/ with your own CSVs (same columns, see
templates/) to use real data.

The sample has a few planted stories so the queries have something to find:
  * Motor lot L-MTR-2411 (Supplier B) overheats in flight more than lot L-MTR-2409.
  * Config 1.3.0 shows GPS glitch failures that config 1.2.0 does not.
  * One overheating motor on SAR-002 is removed and replaced, so the
    genealogy has history, not just current state.
  * Flight logs switch format halfway (schema drift): flights logged before
    2026-10-01 use the old v1 columns, later ones use v2.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "data" / "sample"
rng = random.Random(7)

PARTS = [
    # part_number, name, category, revision, make_buy, supplier
    ("UAS-100", "VTOL SAR aircraft", "system", "C", "make", ""),
    ("AVB-200", "Avionics bay assembly", "avionics", "B", "make", ""),
    ("PLD-300", "Thermal + RGB payload gimbal", "payload", "B", "make", ""),
    ("FC-210", "Flight controller", "avionics", "A", "buy", "Supplier A"),
    ("GPS-220", "GNSS receiver", "avionics", "A", "buy", "Supplier A"),
    ("RAD-230", "Telemetry radio", "avionics", "A", "buy", "Supplier C"),
    ("CMP-240", "Companion computer", "avionics", "A", "buy", "Supplier D"),
    ("CAM-310", "Thermal camera", "payload", "A", "buy", "Supplier E"),
    ("CAM-320", "RGB camera", "payload", "A", "buy", "Supplier E"),
    ("MTR-410", "Lift motor", "propulsion", "A", "buy", "Supplier B"),
    ("MTR-420", "Pusher motor", "propulsion", "A", "buy", "Supplier B"),
    ("ESC-430", "Speed controller", "propulsion", "A", "buy", "Supplier F"),
    ("BAT-500", "Flight battery", "power", "A", "buy", "Supplier G"),
    ("AFM-600", "Airframe", "structure", "C", "make", ""),
]

BOM = [
    ("UAS-100", "AVB-200", 1), ("UAS-100", "PLD-300", 1), ("UAS-100", "AFM-600", 1),
    ("UAS-100", "MTR-410", 4), ("UAS-100", "MTR-420", 1), ("UAS-100", "ESC-430", 5),
    ("UAS-100", "BAT-500", 2),
    ("AVB-200", "FC-210", 1), ("AVB-200", "GPS-220", 1), ("AVB-200", "RAD-230", 1),
    ("AVB-200", "CMP-240", 1),
    ("PLD-300", "CAM-310", 1), ("PLD-300", "CAM-320", 1),
]

AIRCRAFT = ["SAR-001", "SAR-002", "SAR-003", "SAR-004"]
START = date(2026, 8, 3)


def d(offset):
    return (START + timedelta(days=offset)).isoformat()


def write(name, header, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    supplier = {p[0]: p[5] for p in PARTS}
    lots, serials, installs, ops = [], [], [], []

    # Lots: two motor lots so lot-level comparisons mean something.
    lot_plan = {
        "MTR-410": [("L-MTR-2409", 12, 0), ("L-MTR-2411", 10, 20)],
        "MTR-420": [("L-MTP-2408", 6, 0)],
        "ESC-430": [("L-ESC-2407", 24, 0)],
        "BAT-500": [("L-BAT-2410", 10, 5)],
        "FC-210": [("L-FC-2406", 5, 0)], "GPS-220": [("L-GPS-2406", 5, 0)],
        "RAD-230": [("L-RAD-2407", 5, 0)], "CMP-240": [("L-CMP-2407", 5, 0)],
        "CAM-310": [("L-THM-2408", 4, 2)], "CAM-320": [("L-RGB-2408", 4, 2)],
    }
    pool = {}  # part_number -> list of (serial, lot)
    for pn, plan in lot_plan.items():
        pool[pn] = []
        n = 0
        for lot_id, qty, day in plan:
            lots.append((lot_id, pn, supplier[pn], d(day), qty, "pass"))
            for _ in range(qty):
                n += 1
                s = f"{pn}-{n:04d}"
                serials.append((s, pn, lot_id, "A", "active"))
                pool[pn].append((s, lot_id))

    def take(pn, lot=None):
        for i, (s, l) in enumerate(pool[pn]):
            if lot is None or l == lot:
                return pool[pn].pop(i)[0]
        raise RuntimeError(f"out of {pn} {lot}")

    def install(parent, child, day, op):
        installs.append((len(installs) + 1, parent, child, d(day), "", ""))
        ops.append((len(ops) + 1, parent, op, "WI-" + op[:3].upper() + "-B", "op" + str(rng.randint(1, 3)), d(day)))

    # Motor lot per aircraft: 001 and 004 get the good lot, 002 and 003 the suspect lot.
    motor_lot = {"SAR-001": "L-MTR-2409", "SAR-002": "L-MTR-2411",
                 "SAR-003": "L-MTR-2411", "SAR-004": "L-MTR-2409"}
    for i, ac in enumerate(AIRCRAFT):
        day = 25 + i * 4
        serials.append((ac, "UAS-100", None, "C", "active"))
        avb, pld, afm = ac.replace("SAR", "AVB"), ac.replace("SAR", "PLD"), ac.replace("SAR", "AFM")
        serials += [(avb, "AVB-200", None, "B", "active"), (pld, "PLD-300", None, "B", "active"),
                    (afm, "AFM-600", None, "C", "active")]
        for pn in ("FC-210", "GPS-220", "RAD-230", "CMP-240"):
            install(avb, take(pn), day, "install " + pn)
        for pn in ("CAM-310", "CAM-320"):
            install(pld, take(pn), day, "install " + pn)
        for sub in (afm, avb, pld):
            install(ac, sub, day + 1, "install " + sub[:3])
        for _ in range(4):
            install(ac, take("MTR-410", motor_lot[ac]), day + 1, "install MTR-410")
        install(ac, take("MTR-420"), day + 1, "install MTR-420")
        for _ in range(5):
            install(ac, take("ESC-430"), day + 1, "install ESC-430")
        for _ in range(2):
            install(ac, take("BAT-500"), day + 1, "install BAT-500")

    # Tests. Bench + ground per aircraft, then flights.
    tests, ncrs = [], []

    for i, ac in enumerate(AIRCRAFT):
        day = 27 + i * 4
        tests.append((f"T-B-{ac[-3:]}", ac, "bench", "", d(day), "1.2.0", "", "pass", ""))
        res, fm = ("fail", "ESC calibration out of range") if ac == "SAR-003" else ("pass", "")
        tests.append((f"T-G-{ac[-3:]}", ac, "ground", "", d(day + 1), "1.2.0", "", res, fm))

    flight_no = 0
    replaced = False
    for k in range(24):
        flight_no += 1
        ac = AIRCRAFT[k % 4]
        day = 45 + k * 3
        fw = "1.2.0" if day < 90 else "1.3.0"
        dur = round(rng.uniform(18, 44), 1)
        result, fm = "pass", ""
        if motor_lot[ac] == "L-MTR-2411" and k in (5, 9, 14, 18):
            result, fm = "fail", "Lift motor overtemp"
        elif fw == "1.3.0" and k in (16, 21):
            result, fm = "fail", "GPS glitch / position drift"
        elif k == 11:
            result, fm = "fail", "Missed detection below recall target"
        tests.append((f"T-F-{flight_no:03d}", ac, "flight", flight_no, d(day), fw, dur, result, fm))

        if result == "fail":
            ncr_id = f"NCR-{len(ncrs) + 1:03d}"
            if fm == "Lift motor overtemp":
                current = [r[2] for r in installs if r[1] == ac and r[2].startswith("MTR-410") and r[4] == ""]
                part = current[k % len(current)]
                cause, disp = "Winding insulation below spec (suspected lot issue)", "return-to-vendor"
            elif fm.startswith("GPS"):
                part = [r[2] for r in installs if r[1] == ac.replace("SAR", "AVB") and r[2].startswith("GPS")][0]
                cause, disp = "Config 1.3.0 changed GNSS blending parameter", "use-as-is"
            else:
                part = [r[2] for r in installs if r[1] == ac.replace("SAR", "PLD") and r[2].startswith("CAM-310")][0]
                cause, disp = "Detection threshold too high for warm water background", "use-as-is"
            closed = d(day + 6 + (k % 2) * 2) if k < 15 else ""
            ncrs.append((ncr_id, f"T-F-{flight_no:03d}", part, d(day), closed, fm, disp if closed else "",
                         cause if closed else "", "closed" if closed else "open"))

            # Swap out the first overheating motor on SAR-002 for a good-lot motor.
            if fm == "Lift motor overtemp" and ac == "SAR-002" and not replaced:
                replaced = True
                for j, r in enumerate(installs):
                    if r[2] == part and r[4] == "":
                        installs[j] = (r[0], r[1], r[2], r[3], d(day + 2), ncr_id)
                new = take("MTR-410", "L-MTR-2409")
                installs.append((len(installs) + 1, ac, new, d(day + 2), "", ncr_id))
                ops.append((len(ops) + 1, ac, "replace MTR-410", "WI-REP-A", "op2", d(day + 2)))
                serials[:] = [(s, pn, l, rv, "quarantined" if s == part else st) for s, pn, l, rv, st in serials]

    # Ground-test NCR for SAR-003 ESC calibration.
    esc = [r[2] for r in installs if r[1] == "SAR-003" and r[2].startswith("ESC")][0]
    ncrs.append((f"NCR-{len(ncrs) + 1:03d}", "T-G-003", esc, d(36), d(38), "ESC calibration out of range",
                 "rework", "Calibration step skipped in WI rev A", "closed"))

    write("parts.csv", ["part_number", "name", "category", "revision", "make_buy", "supplier"], PARTS)
    write("bom.csv", ["parent_pn", "child_pn", "qty"], BOM)
    write("lots.csv", ["lot_id", "part_number", "supplier", "received_date", "qty", "incoming_inspection"], lots)
    write("serials.csv", ["serial", "part_number", "lot_id", "revision", "status"], serials)
    write("installs.csv", ["install_id", "parent_serial", "child_serial", "installed_at", "removed_at", "reason"], installs)
    write("operations.csv", ["op_id", "serial", "step", "procedure_rev", "operator", "completed_at"], ops)
    write("ncrs.csv", ["ncr_id", "test_id", "serial", "opened", "closed", "failure_mode", "disposition", "root_cause", "status"], ncrs)

    # Schema drift: old and new test log formats.
    cutoff = date(2026, 10, 1).isoformat()
    v1 = [t for t in tests if t[4] < cutoff]
    v2 = [t for t in tests if t[4] >= cutoff]
    write("test_log_v1.csv", ["id", "aircraft", "type", "flight", "date", "fw", "result", "failure"],
          [(t[0], t[1], t[2], t[3], date.fromisoformat(t[4]).strftime("%m/%d/%Y"), t[5], t[7], t[8]) for t in v1])
    write("test_log_v2.csv", ["test_id", "unit_serial", "stage", "flight_no", "test_date", "firmware_version",
                              "duration_min", "outcome", "failure_mode"],
          [(t[0], t[1], t[2].upper(), t[3], t[4], t[5], t[6], t[7].upper(), t[8]) for t in v2])
    print(f"Wrote synthetic sample to {OUT}")


if __name__ == "__main__":
    main()
