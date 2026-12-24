
-- ==========================================
-- ZIPPTO NIGHT OWL: SQL DATA VALIDATION
-- ==========================================

-- 1. Check total number of orders
SELECT COUNT(*) AS total_orders
FROM orders;


-- 2. Check unique customers
SELECT COUNT(DISTINCT customer_id) AS unique_customers
FROM orders;


-- 3. Check order status distribution
SELECT
    status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY status
ORDER BY total_orders DESC;


-- 4. Check city-wise order distribution
SELECT
    city,
    COUNT(*) AS total_orders
FROM orders
GROUP BY city
ORDER BY total_orders DESC;


-- 5. Check whether duplicate order IDs remain
SELECT
    COUNT(*) AS duplicate_order_ids
FROM (
    SELECT order_id
    FROM orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
) AS duplicates;


-- 6. Categorise orders as Night or Day using CASE WHEN
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_period
ORDER BY total_orders DESC;


-- 7. Check monthly order distribution
SELECT
    DATE_TRUNC('month', created_at_ist) AS order_month,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_month
ORDER BY order_month;
