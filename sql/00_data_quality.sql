-- Is every city complete: 366 days, first and last date right, few missing values?
SELECT
    c.name AS city,
    COUNT(*) AS days,
    MIN(w.date) AS first_date,
    MAX(w.date) AS last_date,
    SUM(w.temp_max_c IS NULL) AS missing_temp_max
FROM daily_weather AS w
JOIN cities AS c ON c.city_id = w.city_id
GROUP BY c.name
ORDER BY c.name;

