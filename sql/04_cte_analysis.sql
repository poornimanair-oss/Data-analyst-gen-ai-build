
-- ==========================================
-- ZIPPTO NIGHT OWL: CTE ANALYSIS
-- ==========================================

-- QUERY 1: City-wise night order analysis

WITH order_details AS (
    SELECT
        o.order_id,
        o.city,
        o.status,
        EXTRACT(HOUR FROM o.created_at_ist) AS order_hour,
        s.night_enabled
    FROM orders AS o
    INNER JOIN stores AS s
        ON o.store_id = s.store_id
),

night_analysis AS (
    SELECT
        city,
        COUNT(*) AS total_night_orders,
        COUNT(DISTINCT order_id) AS unique_night_orders,
        COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END)
            AS delivered_night_orders
    FROM order_details
    WHERE order_hour BETWEEN 0 AND 3
    GROUP BY city
)

SELECT *
FROM night_analysis
ORDER BY total_night_orders DESC;


-- QUERY 2: Night-enabled vs non-night-enabled stores

WITH store_order_summary AS (
    SELECT
        s.store_id,
        s.city,
        s.night_enabled,
        COUNT(o.order_id) AS total_orders
    FROM stores AS s
    LEFT JOIN orders AS o
        ON s.store_id = o.store_id
    GROUP BY
        s.store_id,
        s.city,
        s.night_enabled
)

SELECT
    night_enabled,
    COUNT(*) AS number_of_stores,
    SUM(total_orders) AS total_orders,
    ROUND(AVG(total_orders), 2) AS avg_orders_per_store
FROM store_order_summary
GROUP BY night_enabled
ORDER BY night_enabled DESC;


-- QUERY 3: Monthly night order trends

WITH monthly_orders AS (
    SELECT
        DATE_TRUNC('month', created_at_ist) AS order_month,
        COUNT(*) AS total_orders,
        COUNT(
            CASE
                WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
                THEN 1
            END
        ) AS night_orders
    FROM orders
    GROUP BY DATE_TRUNC('month', created_at_ist)
)

SELECT
    order_month,
    total_orders,
    night_orders,
    ROUND(
        100.0 * night_orders / NULLIF(total_orders, 0),
        2
    ) AS night_order_percentage
FROM monthly_orders
ORDER BY order_month;
