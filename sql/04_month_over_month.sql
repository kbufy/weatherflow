-- How much warmer or colder was each month than the month before?
WITH monthly AS (
    SELECT
        w.city_id,
        strftime('%Y-%m', w.date) AS month,
        AVG(w.temp_max_c) AS avg_max_c
    FROM daily_weather AS w
    GROUP BY w.city_id, month
)
SELECT
    c.name AS city,
    m.month,
    ROUND(m.avg_max_c, 1) AS avg_max_c,
    ROUND(
        m.avg_max_c - LAG(m.avg_max_c) OVER (PARTITION BY m.city_id ORDER BY m.month),
        1
    ) AS change_c
FROM monthly AS m
JOIN cities AS c ON c.city_id = m.city_id
ORDER BY c.name, m.month;