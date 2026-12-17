-- What was the longest run of consecutive dry days (under 0.1 mm) in each city?
WITH dry_days AS (
    SELECT
        w.city_id,
        w.date,
        julianday(w.date) - ROW_NUMBER() OVER (PARTITION BY w.city_id ORDER BY w.date) AS spell_id
    FROM daily_weather AS w
    WHERE w.precipitation_mm < 0.1
),
spells AS (
    SELECT
        city_id,
        MIN(date) AS start_date,
        MAX(date) AS end_date,
        COUNT(*) AS days
    FROM dry_days
    GROUP BY city_id, spell_id
),
ranked AS (
    SELECT
        city_id,
        start_date,
        end_date,
        days,
        ROW_NUMBER() OVER (PARTITION BY city_id ORDER BY days DESC, start_date) AS rank_in_city
    FROM spells
)
SELECT
    c.name AS city,
    r.start_date,
    r.end_date,
    r.days
FROM ranked AS r
JOIN cities AS c ON c.city_id = r.city_id
WHERE r.rank_in_city = 1
ORDER BY r.days DESC;