PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cities (
    city_id   INTEGER PRIMARY KEY,
    name      TEXT    NOT NULL UNIQUE,
    latitude  REAL    NOT NULL,
    longitude REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS daily_weather (
    city_id          INTEGER NOT NULL REFERENCES cities (city_id),
    date             TEXT    NOT NULL,
    temp_max_c       REAL,
    temp_min_c       REAL,
    precipitation_mm REAL CHECK (precipitation_mm >= 0),
    wind_max_kmh     REAL,
    sunshine_h       REAL CHECK (sunshine_h BETWEEN 0 AND 24),
    PRIMARY KEY (city_id, date)
);

