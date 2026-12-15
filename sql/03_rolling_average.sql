-- What is the 7-day rolling average of the maximum temperature, per city and day?
SELECT
    c.name AS city,
    w.date,
    w.temp_max_c,
    ROUND(
        AVG(w.temp_max_c) OVER (
            PARTITION BY w.city_id
            ORDER BY w.date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ),
        1
    ) AS avg_7d_c
FROM daily_weather AS w
JOIN cities AS c ON c.city_id = w.city_id
ORDER BY c.name, w.date;