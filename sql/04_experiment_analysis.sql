
USE zippto_night_owl;

-- M4: Experiment analysis

-- 1. Randomization and assignment balance
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    COUNT(DISTINCT customer_id) AS unique_users
FROM experiment_assignment
GROUP BY experiment_group;

-- 2. Randomization check by city
SELECT
    e.experiment_group,
    d.city,
    COUNT(DISTINCT e.customer_id) AS assigned_users
FROM experiment_assignment e
JOIN (
    SELECT DISTINCT customer_id, city
    FROM clean_delivered_orders
) d
    ON e.customer_id = d.customer_id
GROUP BY e.experiment_group, d.city
ORDER BY d.city, e.experiment_group;

-- 3. Night orders per assigned user
-- Includes assigned users with zero night orders.
WITH user_night_orders AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COUNT(d.order_id) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN clean_delivered_orders d
        ON e.customer_id = d.customer_id
        AND d.since_launch = 1
        AND d.hour_band = 'Night'
        AND d.order_date >= e.assigned_at
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 4) AS night_orders_per_user
FROM user_night_orders
GROUP BY experiment_group;

-- 4. Night conversion rate
-- Percentage of assigned users with at least one night order.
WITH user_night_orders AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COUNT(d.order_id) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN clean_delivered_orders d
    ON e.customer_id = d.customer_id
    AND d.since_launch = 1
    AND d.hour_band = 'Night'
    AND d.order_date >= e.assigned_at
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders > 0) AS converted_users,
    ROUND(
        100.0 * SUM(night_orders > 0) / COUNT(*),
        2
    ) AS night_conversion_pct
FROM user_night_orders
GROUP BY experiment_group;
