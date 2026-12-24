SELECT
    s.night_enabled,

    COUNT(*) AS total_night_records,

    COUNT(
        CASE WHEN o.status = 'DELIVERED' THEN 1 END
    ) AS delivered_orders,

    COUNT(
        CASE WHEN o.status = 'REFUNDED' THEN 1 END
    ) AS refunded_orders,

    COUNT(
        CASE WHEN o.status = 'CANCELLED' THEN 1 END
    ) AS cancelled_orders

FROM orders AS o

INNER JOIN stores AS s
    ON o.store_id = s.store_id

WHERE EXTRACT(HOUR FROM o.created_at_ist) BETWEEN 0 AND 3

GROUP BY s.night_enabled

ORDER BY s.night_enabled DESC;