USE zippto_night_owl;

-- 1. Verify cleaned delivered order count
SELECT COUNT(*) AS delivered_orders
FROM clean_delivered_orders;

-- 2. Check duplicate order IDs
SELECT
    COUNT(*) AS duplicate_order_ids
FROM (
    SELECT order_id
    FROM clean_delivered_orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
) AS duplicates;

-- 3. Check city standardization
SELECT city, COUNT(*) AS order_count
FROM clean_delivered_orders
GROUP BY city
ORDER BY order_count DESC;

-- 4. Check delivery status
SELECT status, COUNT(*) AS row_count
FROM clean_delivered_orders
GROUP BY status;

-- 5. Check missing critical values
SELECT
    SUM(order_id IS NULL OR order_id = '') AS missing_order_ids,
    SUM(customer_id IS NULL OR customer_id = '') AS missing_customer_ids,
    SUM(city IS NULL OR city = '') AS missing_cities,
    SUM(gmv IS NULL) AS missing_gmv,
    SUM(order_date IS NULL) AS missing_order_dates
FROM clean_delivered_orders;

-- 6. Check invalid delivery durations
SELECT COUNT(*) AS invalid_delivery_records
FROM clean_delivered_orders
WHERE delivered_minutes IS NULL
   OR promised_minutes IS NULL
   OR delivered_minutes < 0
   OR promised_minutes <= 0;