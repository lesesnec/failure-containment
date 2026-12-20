-- Build traceability schema for a small UAS build line.
-- Mirrors the objects a manufacturing execution system (MES) tracks: parts, lots, serials,
-- as-built genealogy, operations, tests and nonconformances (NCRs).

CREATE TABLE parts (
    part_number   TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,          -- propulsion, avionics, payload, power, structure
    revision      TEXT NOT NULL,
    make_buy      TEXT NOT NULL CHECK (make_buy IN ('make', 'buy')),
    supplier      TEXT
);

-- Design BOM: what each assembly is supposed to contain.
CREATE TABLE bom (
    parent_pn     TEXT NOT NULL REFERENCES parts(part_number),
    child_pn      TEXT NOT NULL REFERENCES parts(part_number),
    qty           INTEGER NOT NULL,
    PRIMARY KEY (parent_pn, child_pn)
);

CREATE TABLE lots (
    lot_id            TEXT PRIMARY KEY,
    part_number       TEXT NOT NULL REFERENCES parts(part_number),
    supplier          TEXT,
    received_date     TEXT NOT NULL,
    qty               INTEGER NOT NULL,
    incoming_inspection TEXT NOT NULL CHECK (incoming_inspection IN ('pass', 'fail', 'waived'))
);

CREATE TABLE serials (
    serial        TEXT PRIMARY KEY,
    part_number   TEXT NOT NULL REFERENCES parts(part_number),
    lot_id        TEXT REFERENCES lots(lot_id),   -- NULL for built (make) assemblies
    revision      TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'active'  -- active, quarantined, scrapped
);

-- As-built genealogy. removed_at IS NULL means currently installed.
CREATE TABLE installs (
    install_id    INTEGER PRIMARY KEY,
    parent_serial TEXT NOT NULL REFERENCES serials(serial),
    child_serial  TEXT NOT NULL REFERENCES serials(serial),
    installed_at  TEXT NOT NULL,
    removed_at    TEXT,
    reason        TEXT
);

CREATE TABLE operations (
    op_id         INTEGER PRIMARY KEY,
    serial        TEXT NOT NULL REFERENCES serials(serial),
    step          TEXT NOT NULL,
    procedure_rev TEXT NOT NULL,
    operator      TEXT NOT NULL,
    completed_at  TEXT NOT NULL
);

CREATE TABLE tests (
    test_id         TEXT PRIMARY KEY,
    serial          TEXT NOT NULL REFERENCES serials(serial),  -- unit under test
    stage           TEXT NOT NULL CHECK (stage IN ('bench', 'ground', 'flight')),
    flight_no       INTEGER,
    test_date       TEXT NOT NULL,
    firmware        TEXT,
    duration_min    REAL,
    result          TEXT NOT NULL CHECK (result IN ('pass', 'fail')),
    failure_mode    TEXT,
    source_format   TEXT                     -- which log format the row came from
);

CREATE TABLE ncrs (
    ncr_id          TEXT PRIMARY KEY,
    test_id         TEXT REFERENCES tests(test_id),
    serial          TEXT NOT NULL REFERENCES serials(serial),  -- the failed component
    opened          TEXT NOT NULL,
    closed          TEXT,
    failure_mode    TEXT NOT NULL,
    disposition     TEXT,                    -- use-as-is, rework, scrap, return-to-vendor
    root_cause      TEXT,
    status          TEXT NOT NULL CHECK (status IN ('open', 'closed'))
);
