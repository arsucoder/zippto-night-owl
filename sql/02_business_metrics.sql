USE zippto_night_owl;

-- Q1. Total delivered orders across all 16 weeks
SELECT
    COUNT(*) AS total_delivered_orders
FROM clean_delivered_orders;


-- Q2. Net GMV by city since launch
-- Refunds are attributed to their original order's city.
WITH delivered AS (
    SELECT
        city,
        SUM(gmv) AS delivered_gmv
    FROM clean_delivered_orders
    WHERE since_launch = 1
    GROUP BY city
),
refunds AS (
    SELECT
        d.city,
        SUM(r.gmv) AS refunded_gmv
    FROM clean_refunds r
    JOIN clean_delivered_orders d
        ON r.original_order_id = d.order_id
    WHERE r.since_launch = 1
    GROUP BY d.city
)
SELECT
    d.city,
    d.delivered_gmv,
    COALESCE(r.refunded_gmv, 0) AS refunded_gmv,
    d.delivered_gmv + COALESCE(r.refunded_gmv, 0) AS net_gmv
FROM delivered d
LEFT JOIN refunds r
    ON d.city = r.city
ORDER BY net_gmv DESC;


-- Q3. Night order share since launch
SELECT
    SUM(hour_band = 'Night') AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * SUM(hour_band = 'Night') / COUNT(*), 2
    ) AS night_order_share_pct
FROM clean_delivered_orders
WHERE since_launch = 1;


-- Q4. AOV comparison: Night vs Day
SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS aov
FROM clean_delivered_orders
WHERE since_launch = 1
GROUP BY hour_band;


-- Q5. On-time delivery percentage: Night vs Day
SELECT
    hour_band,
    COUNT(*) AS delivered_orders,
    SUM(delivered_minutes <= promised_minutes) AS on_time_orders,
    ROUND(
        100.0 * SUM(delivered_minutes <= promised_minutes) / COUNT(*),
        2
    ) AS on_time_pct
FROM clean_delivered_orders
WHERE since_launch = 1
GROUP BY hour_band;


-- Q8. Night repeat rate since launch
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM clean_delivered_orders
    WHERE since_launch = 1
      AND hour_band = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(night_orders >= 2) AS repeat_customers,
    ROUND(
        100.0 * SUM(night_orders >= 2) / COUNT(*), 2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;


-- Q9. Refund rate: Night vs Day
-- Refunds are matched to original delivered orders.
WITH order_refunds AS (
    SELECT
        original_order_id,
        SUM(gmv) AS refunded_gmv
    FROM clean_refunds
    GROUP BY original_order_id
)
SELECT
    d.hour_band,
    ROUND(SUM(d.gmv), 2) AS delivered_gmv,
    ROUND(-SUM(COALESCE(r.refunded_gmv, 0)), 2) AS refunded_gmv,
    ROUND(
        100.0 * -SUM(COALESCE(r.refunded_gmv, 0)) / SUM(d.gmv),
        2
    ) AS refund_rate_pct
FROM clean_delivered_orders d
LEFT JOIN order_refunds r
    ON d.order_id = r.original_order_id
WHERE d.since_launch = 1
GROUP BY d.hour_band;