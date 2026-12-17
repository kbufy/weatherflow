-- What was the hottest day in each city?
WITH ranked AS (
    SELECT
        c.name AS city,
        w.date,
        w.temp_max_c,
        ROW_NUMBER() OVER (
            PARTITION BY w.city_id
            ORDER BY w.temp_max_c DESC
        ) AS rank_in_city
    FROM daily_weather AS w
    JOIN cities AS c ON c.city_id = w.city_id
    WHERE w.temp_max_c IS NOT NULL
)
SELECT city, date, temp_max_c
FROM ranked
WHERE rank_in_city = 1
ORDER BY temp_max_c DESC;