
-- ==========================================
-- ZIPPTO NIGHT OWL: SQL JOINS
-- ==========================================

-- 1. INNER JOIN: Combine orders and store details

SELECT
    o.order_id,
    o.customer_id,
    o.store_id,
    o.city,
    s.night_enabled,
    o.status
FROM orders AS o
INNER JOIN stores AS s
    ON o.store_id = s.store_id
LIMIT 10;


-- 2. Count orders from night-enabled stores

SELECT
    s.night_enabled,
    COUNT(*) AS total_orders
FROM orders AS o
INNER JOIN stores AS s
    ON o.store_id = s.store_id
GROUP BY s.night_enabled
ORDER BY total_orders DESC;


-- 3. City-wise order count using JOIN

SELECT
    s.city,
    COUNT(*) AS total_orders
FROM orders AS o
INNER JOIN stores AS s
    ON o.store_id = s.store_id
GROUP BY s.city
ORDER BY total_orders DESC;


-- 4. LEFT JOIN: Find orders without matching stores

SELECT
    COUNT(*) AS unmatched_orders
FROM orders AS o
LEFT JOIN stores AS s
    ON o.store_id = s.store_id
WHERE s.store_id IS NULL;


-- 5. Compare total orders with joined orders

SELECT
    (SELECT COUNT(*) FROM orders) AS original_orders,
    COUNT(*) AS joined_orders
FROM orders AS o
INNER JOIN stores AS s
    ON o.store_id = s.store_id;
