
USE zippto_night_owl;

-- M2: Unit economics by hour band
-- Night store cost:
-- 16 night-enabled stores x 56 nights x Rs. 2,300
-- Total fixed night store cost = Rs. 2,060,800
-- This cost is allocated across all delivered night orders
-- since launch, including the cost of store-nights with zero orders.

WITH order_economics AS (
    SELECT
        d.order_id,
        d.city,
        d.hour_band,
        d.gmv,
        d.discount,
        d.delivery_fee,
        d.hour,
        (0.22 * (d.gmv - d.discount) + d.delivery_fee)
            AS net_revenue,
        c.rider_cost_per_order,
        7.00 AS packaging_cost
    FROM clean_delivered_orders d
    JOIN cost_rider_by_hour c
        ON d.hour = c.hour
    WHERE d.since_launch = 1
),

night_store_cost AS (
    SELECT
        COUNT(*) AS night_enabled_stores,
        COUNT(*) * 2300.00 * 56 AS total_night_store_cost
    FROM stores
    WHERE night_enabled = 1
),

night_order_count AS (
    SELECT
        COUNT(*) AS total_night_orders
    FROM order_economics
    WHERE hour_band = 'Night'
),

band_summary AS (
    SELECT
        hour_band,
        COUNT(*) AS delivered_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost_per_order) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM order_economics
    GROUP BY hour_band
)

SELECT
    b.hour_band,
    b.delivered_orders,
    ROUND(b.net_revenue, 2) AS net_revenue,
    ROUND(b.rider_cost, 2) AS rider_cost,
    ROUND(b.packaging_cost, 2) AS packaging_cost,

    ROUND(
        CASE
            WHEN b.hour_band = 'Night'
            THEN n.total_night_store_cost
                 * b.delivered_orders / o.total_night_orders
            ELSE 0
        END,
        2
    ) AS allocated_store_cost,

    ROUND(
        b.net_revenue
        - b.rider_cost
        - b.packaging_cost
        - CASE
            WHEN b.hour_band = 'Night'
            THEN n.total_night_store_cost
                 * b.delivered_orders / o.total_night_orders
            ELSE 0
          END,
        2
    ) AS total_contribution_margin,

    ROUND(
        (
            b.net_revenue
            - b.rider_cost
            - b.packaging_cost
            - CASE
                WHEN b.hour_band = 'Night'
                THEN n.total_night_store_cost
                     * b.delivered_orders / o.total_night_orders
                ELSE 0
              END
        ) / b.delivered_orders,
        2
    ) AS contribution_margin_per_order

FROM band_summary b
CROSS JOIN night_store_cost n
CROSS JOIN night_order_count o
ORDER BY
    CASE
        WHEN b.hour_band = 'Day' THEN 1
        WHEN b.hour_band = 'Night' THEN 2
        ELSE 3
    END;

-- Verify the fixed night-store cost assumptions
SELECT
    COUNT(*) AS night_enabled_stores,
    COUNT(*) * 56 AS total_store_nights,
    COUNT(*) * 56 * 2300.00 AS total_night_store_cost
FROM stores
WHERE night_enabled = 1;


-- M2: Unit economics by city and hour band

WITH order_economics AS (
    SELECT
        d.order_id,
        d.city,
        d.hour_band,
        (0.22 * (d.gmv - d.discount) + d.delivery_fee)
            AS net_revenue,
        c.rider_cost_per_order,
        7.00 AS packaging_cost
    FROM clean_delivered_orders d
    JOIN cost_rider_by_hour c
        ON d.hour = c.hour
    WHERE d.since_launch = 1
),

city_store_cost AS (
    SELECT
        city,
        COUNT(*) AS night_enabled_stores,
        COUNT(*) * 56 AS store_nights,
        COUNT(*) * 56 * 2300.00 AS total_store_cost
    FROM stores
    WHERE night_enabled = 1
    GROUP BY city
),

city_night_orders AS (
    SELECT
        city,
        COUNT(*) AS night_orders
    FROM order_economics
    WHERE hour_band = 'Night'
    GROUP BY city
),

city_band_summary AS (
    SELECT
        city,
        hour_band,
        COUNT(*) AS delivered_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost_per_order) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM order_economics
    GROUP BY city, hour_band
)

SELECT
    b.city,
    b.hour_band,
    b.delivered_orders,
    ROUND(b.net_revenue, 2) AS net_revenue,
    ROUND(b.rider_cost, 2) AS rider_cost,
    ROUND(b.packaging_cost, 2) AS packaging_cost,

    ROUND(
        CASE
            WHEN b.hour_band = 'Night'
            THEN s.total_store_cost
                 * b.delivered_orders / n.night_orders
            ELSE 0
        END,
        2
    ) AS allocated_store_cost,

    ROUND(
        b.net_revenue
        - b.rider_cost
        - b.packaging_cost
        - CASE
            WHEN b.hour_band = 'Night'
            THEN s.total_store_cost
                 * b.delivered_orders / n.night_orders
            ELSE 0
          END,
        2
    ) AS total_contribution_margin,

    ROUND(
        (
            b.net_revenue
            - b.rider_cost
            - b.packaging_cost
            - CASE
                WHEN b.hour_band = 'Night'
                THEN s.total_store_cost
                     * b.delivered_orders / n.night_orders
                ELSE 0
              END
        ) / b.delivered_orders,
        2
    ) AS contribution_margin_per_order

FROM city_band_summary b
LEFT JOIN city_store_cost s
    ON b.city = s.city
LEFT JOIN city_night_orders n
    ON b.city = n.city
ORDER BY
    b.city,
    CASE WHEN b.hour_band = 'Day' THEN 1 ELSE 2 END;