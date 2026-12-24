
-- ==========================================
-- ZIPPTO NIGHT OWL: WINDOW FUNCTIONS
-- ==========================================

-- QUERY 1: Rank cities by total order volume

WITH city_orders AS (
    SELECT
        city,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY city
)

SELECT
    city,
    total_orders,
    RANK() OVER (ORDER BY total_orders DESC) AS city_rank
FROM city_orders;


-- QUERY 2: Rank stores within each city

WITH store_orders AS (
    SELECT
        s.city,
        s.store_id,
        s.night_enabled,
        COUNT(o.order_id) AS total_orders
    FROM stores AS s
    LEFT JOIN orders AS o
        ON s.store_id = o.store_id
    GROUP BY
        s.city,
        s.store_id,
        s.night_enabled
)

SELECT
    city,
    store_id,
    night_enabled,
    total_orders,
    ROW_NUMBER() OVER (
        PARTITION BY city
        ORDER BY total_orders DESC
    ) AS store_row_number
FROM store_orders
ORDER BY city, store_row_number;


-- QUERY 3: Compare each month's orders with previous month

WITH monthly_orders AS (
    SELECT
        DATE_TRUNC('month', created_at_ist) AS order_month,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY DATE_TRUNC('month', created_at_ist)
)

SELECT
    order_month,
    total_orders,
    LAG(total_orders) OVER (
        ORDER BY order_month
    ) AS previous_month_orders,
    total_orders - LAG(total_orders) OVER (
        ORDER BY order_month
    ) AS order_difference
FROM monthly_orders
ORDER BY order_month;


-- QUERY 4: Calculate running total of monthly orders

WITH monthly_orders AS (
    SELECT
        DATE_TRUNC('month', created_at_ist) AS order_month,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY DATE_TRUNC('month', created_at_ist)
)

SELECT
    order_month,
    total_orders,
    SUM(total_orders) OVER (
        ORDER BY order_month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_orders
FROM monthly_orders
ORDER BY order_month;
