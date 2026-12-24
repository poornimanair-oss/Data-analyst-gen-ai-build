-- Investigate night records at non-night-enabled stores

SELECT
    s.city,
    s.store_id,
    s.night_enabled,
    o.status,
    COUNT(*) AS order_count

FROM orders AS o

INNER JOIN stores AS s
    ON o.store_id = s.store_id

WHERE EXTRACT(HOUR FROM o.created_at_ist) BETWEEN 0 AND 3
  AND s.night_enabled = FALSE

GROUP BY
    s.city,
    s.store_id,
    s.night_enabled,
    o.status

ORDER BY
    s.city,
    s.store_id,
    order_count DESC;