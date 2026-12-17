-- Which city was sunniest each month, and how did the others rank?
WITH monthly AS (
    SELECT
        w.city_id,
        strftime('%Y-%m', w.date) AS month,
        SUM(w.sunshine_h) AS sunshine_h
    FROM daily_weather AS w
    GROUP BY w.city_id, month
)
SELECT
    m.month,
    c.name AS city,
    ROUND(m.sunshine_h) AS sunshine_h,
    RANK() OVER (PARTITION BY m.month ORDER BY m.sunshine_h DESC) AS sunshine_rank
FROM monthly AS m
JOIN cities AS c ON c.city_id = m.city_id
ORDER BY m.month, sunshine_rank;