-- For each city and month: average maximum temperature, total precipitation, days.
SELECT
    c.name AS city,
    strftime('%Y-%m', w.date) AS month,
    ROUND(AVG(w.temp_max_c), 1) AS avg_max_c,
    ROUND(SUM(w.precipitation_mm), 1) AS total_precipitation_mm,
    COUNT(*) AS days
FROM daily_weather AS w
JOIN cities AS c ON c.city_id = w.city_id
GROUP BY c.name, month
ORDER BY c.name, month;