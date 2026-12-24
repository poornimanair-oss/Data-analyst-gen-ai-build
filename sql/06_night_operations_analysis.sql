
-- ==================================================
-- ZIPPTO NIGHT OWL: NIGHT OPERATIONS ANALYSIS
-- ==================================================

-- QUERY 1: City-wise night operations performance

WITH night_orders AS (
    SELECT
        o.order_id,
        o.city,
        o.store_id,
        o.status,
        o.promised_minutes,
        o.delivered_minutes,
        s.night_enabled
    FROM orders AS o
    INNER JOIN stores AS s
        ON o.store_id = s.store_id
    WHERE EXTRACT(HOUR FROM o.created_at_ist) BETWEEN 0 AND 3
),

city_performance AS (
    SELECT
        city,
        COUNT(*) AS total_night_orders,
        COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END)
            AS delivered_orders,
        ROUND(
            100.0 * COUNT(
                CASE
                    WHEN status = 'DELIVERED'
                     AND delivered_minutes <= promised_minutes
                    THEN 1
                END
            ) / NULLIF(
                COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END), 0
            ), 2
        ) AS on_time_percentage
    FROM night_orders
    GROUP BY city
)

SELECT
    city,
    total_night_orders,
    delivered_orders,
    on_time_percentage,
    RANK() OVER (
        ORDER BY total_night_orders DESC
    ) AS night_order_rank
FROM city_performance
ORDER BY night_order_rank;


-- QUERY 2: Store-wise night operations performance

WITH store_night_performance AS (
    SELECT
        s.city,
        s.store_id,
        s.night_enabled,

        COUNT(o.order_id) AS total_night_orders,

        COUNT(
            CASE WHEN o.status = 'DELIVERED' THEN 1 END
        ) AS delivered_orders,

        COUNT(
            CASE
                WHEN o.status = 'DELIVERED'
                 AND o.delivered_minutes <= o.promised_minutes
                THEN 1
            END
        ) AS on_time_deliveries

    FROM stores AS s
    LEFT JOIN orders AS o
        ON s.store_id = o.store_id
       AND EXTRACT(HOUR FROM o.created_at_ist) BETWEEN 0 AND 3

    GROUP BY
        s.city,
        s.store_id,
        s.night_enabled
)

SELECT
    city,
    store_id,
    night_enabled,
    total_night_orders,
    delivered_orders,
    ROUND(
        100.0 * on_time_deliveries
        / NULLIF(delivered_orders, 0),
        2
    ) AS on_time_percentage,

    RANK() OVER (
        PARTITION BY city
        ORDER BY total_night_orders DESC
    ) AS store_rank_within_city

FROM store_night_performance
ORDER BY city, store_rank_within_city;


-- QUERY 3: Night vs Day delivery performance

SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS order_period,

    COUNT(*) AS total_orders,

    COUNT(
        CASE WHEN status = 'DELIVERED' THEN 1 END
    ) AS delivered_orders,

    ROUND(
        100.0 * COUNT(
            CASE
                WHEN status = 'DELIVERED'
                 AND delivered_minutes <= promised_minutes
                THEN 1
            END
        )
        / NULLIF(
            COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END),
            0
        ),
        2
    ) AS on_time_percentage

FROM orders
GROUP BY order_period
ORDER BY order_period;
