-- Quality and failure metrics for the build line.
-- Each block starts with "-- name: <key>" so build_dashboard.py can load it.
-- Run any block by hand with: sqlite3 ../1_build_traceability/data/build.db

-- name: first_pass_yield
-- Share of aircraft whose FIRST bench and FIRST ground test both passed.
WITH firsts AS (
    SELECT serial, stage, result,
           ROW_NUMBER() OVER (PARTITION BY serial, stage ORDER BY test_date, test_id) AS rn
    FROM tests WHERE stage IN ('bench', 'ground')
)
SELECT COUNT(*) AS units,
       SUM(ok) AS passed_first_time,
       ROUND(1.0 * SUM(ok) / COUNT(*), 3) AS fpy
FROM (SELECT serial, MIN(result = 'pass') AS ok FROM firsts WHERE rn = 1 GROUP BY serial);

-- name: flight_summary
SELECT COUNT(*) AS flights,
       SUM(result = 'pass') AS passed,
       ROUND(1.0 * SUM(result = 'pass') / COUNT(*), 3) AS pass_rate,
       ROUND(SUM(duration_min) / 60.0, 1) AS logged_hours,
       SUM(duration_min IS NULL) AS flights_missing_duration
FROM tests WHERE stage = 'flight';

-- name: ncr_summary
SELECT SUM(status = 'open') AS open_ncrs,
       COUNT(*) AS total_ncrs,
       ROUND(AVG(CASE WHEN status = 'closed' THEN julianday(closed) - julianday(opened) END), 1) AS avg_days_to_close
FROM ncrs;

-- name: days_to_close
SELECT julianday(closed) - julianday(opened) AS days FROM ncrs WHERE status = 'closed' ORDER BY days;

-- name: failure_pareto
SELECT failure_mode, COUNT(*) AS ncrs
FROM ncrs GROUP BY failure_mode ORDER BY ncrs DESC, failure_mode;

-- name: lot_ncr_rate
-- NCRs per installed serial, by supplier lot. Only lots that were ever installed.
SELECT s.lot_id, l.supplier, s.part_number,
       COUNT(DISTINCT i.child_serial) AS installed,
       COUNT(DISTINCT n.ncr_id) AS ncrs,
       ROUND(1.0 * COUNT(DISTINCT n.ncr_id) / COUNT(DISTINCT i.child_serial), 3) AS ncrs_per_unit
FROM serials s
JOIN lots l      ON l.lot_id = s.lot_id
JOIN installs i  ON i.child_serial = s.serial
LEFT JOIN ncrs n ON n.serial = s.serial
GROUP BY s.lot_id
ORDER BY ncrs_per_unit DESC, ncrs DESC, s.lot_id;

-- name: failures_by_config
-- Flight failures per config version, split by failure mode, so a config
-- regression is not hidden behind hardware failures.
SELECT t.firmware AS config, f.failure_mode,
       (SELECT COUNT(*) FROM tests x WHERE x.stage = 'flight' AND x.firmware = t.firmware) AS flights,
       COUNT(t.test_id) AS failed
FROM tests t
JOIN (SELECT DISTINCT failure_mode FROM tests WHERE stage = 'flight' AND failure_mode IS NOT NULL) f
  ON t.failure_mode = f.failure_mode
WHERE t.stage = 'flight'
GROUP BY t.firmware, f.failure_mode ORDER BY t.firmware, f.failure_mode;

-- name: flights_by_config
SELECT firmware AS config, COUNT(*) AS flights FROM tests WHERE stage = 'flight' GROUP BY firmware ORDER BY firmware;

-- name: monthly_flights
SELECT substr(test_date, 1, 7) AS month, COUNT(*) AS flights,
       SUM(result = 'fail') AS failed,
       ROUND(1.0 * SUM(result = 'pass') / COUNT(*), 3) AS pass_rate
FROM tests WHERE stage = 'flight' GROUP BY month ORDER BY month;

-- name: open_ncr_aging
SELECT n.ncr_id, n.serial, n.failure_mode, n.opened,
       CAST(julianday(:as_of) - julianday(n.opened) AS INTEGER) AS age_days,
       COALESCE(i.parent_serial, 'not installed') AS installed_in
FROM ncrs n
LEFT JOIN installs i ON i.child_serial = n.serial AND i.removed_at IS NULL
WHERE n.status = 'open' ORDER BY age_days DESC;

-- name: repeat_failures
-- Serials with more than one NCR: the first fix did not hold, or was never done.
SELECT serial, COUNT(*) AS ncrs, GROUP_CONCAT(ncr_id, ', ') AS ncr_ids,
       MIN(opened) AS first_opened, MAX(opened) AS last_opened
FROM ncrs GROUP BY serial HAVING COUNT(*) > 1 ORDER BY ncrs DESC;

-- name: unexecuted_dispositions
-- Parts dispositioned scrap or return-to-vendor that are still installed.
SELECT n.ncr_id, n.serial, n.disposition, n.closed, i.parent_serial AS still_in
FROM ncrs n
JOIN installs i ON i.child_serial = n.serial AND i.removed_at IS NULL
WHERE n.disposition IN ('scrap', 'return-to-vendor')
ORDER BY n.ncr_id;

-- name: rows_by_source_format
-- Data health: which test-log format each row came from (schema drift check).
SELECT source_format, COUNT(*) AS rows, MIN(test_date) AS first, MAX(test_date) AS last,
       SUM(duration_min IS NULL AND stage = 'flight') AS flights_without_duration
FROM tests GROUP BY source_format ORDER BY source_format;
