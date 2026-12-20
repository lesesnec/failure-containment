-- Product usage queries for the Containment feature (see ../../2_product/prd.md).
-- Table: events(ts, customer, ncr_id, event, detail, week). Launch week is bound as :launch.

-- name: funnel
-- Post-launch NCRs reaching each step. "Decision" = tasks created or no-action recorded.
WITH post AS (SELECT DISTINCT ncr_id FROM events WHERE event = 'ncr_opened' AND week >= :launch),
     e AS (SELECT * FROM events WHERE ncr_id IN (SELECT ncr_id FROM post))
SELECT 1 AS step_no, 'NCR opened' AS step, COUNT(DISTINCT ncr_id) AS ncrs FROM e WHERE event = 'ncr_opened'
UNION ALL SELECT 2, 'Failed serial attached', COUNT(DISTINCT ncr_id) FROM e WHERE event = 'failed_serial_attached'
UNION ALL SELECT 3, 'Panel viewed', COUNT(DISTINCT ncr_id) FROM e WHERE event = 'containment_panel_viewed'
UNION ALL SELECT 4, 'Decision in panel', COUNT(DISTINCT ncr_id) FROM e
          WHERE event IN ('containment_task_created', 'containment_no_action') AND detail = 'panel'
ORDER BY step_no;

-- name: adoption_by_customer
-- Of post-launch NCRs: how many were eligible (serial attached), and what share of those used the panel.
WITH post AS (SELECT DISTINCT customer, ncr_id FROM events WHERE event = 'ncr_opened' AND week >= :launch)
SELECT p.customer,
       COUNT(*) AS ncrs,
       SUM(EXISTS (SELECT 1 FROM events e WHERE e.ncr_id = p.ncr_id AND e.event = 'failed_serial_attached')) AS eligible,
       SUM(EXISTS (SELECT 1 FROM events e WHERE e.ncr_id = p.ncr_id AND e.event = 'containment_panel_viewed')) AS viewed
FROM post p GROUP BY p.customer ORDER BY p.customer;

-- name: decision_times
-- Hours from NCR opened to the first containment decision, one row per NCR that has one.
SELECT o.customer, o.ncr_id, o.week,
       CASE WHEN o.week < :launch THEN 'Before launch'
            WHEN d.detail = 'panel' THEN 'After launch, panel used'
            ELSE 'After launch, by hand' END AS grp,
       (julianday(MIN(d.ts)) - julianday(o.ts)) * 24 AS hours
FROM events o
JOIN events d ON d.ncr_id = o.ncr_id AND d.event IN ('containment_task_created', 'containment_no_action')
WHERE o.event = 'ncr_opened'
GROUP BY o.ncr_id;

-- name: closure_check
WITH post AS (SELECT DISTINCT ncr_id FROM events WHERE event = 'ncr_opened' AND week >= :launch)
SELECT COUNT(DISTINCT CASE WHEN event = 'ncr_closed' THEN ncr_id END) AS closed,
       COUNT(DISTINCT CASE WHEN event = 'close_blocked' THEN ncr_id END) AS blocked,
       COUNT(DISTINCT CASE WHEN event = 'close_override' THEN ncr_id END) AS overridden
FROM events WHERE ncr_id IN (SELECT ncr_id FROM post);
