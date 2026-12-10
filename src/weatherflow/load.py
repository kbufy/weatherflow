"""Load the tidy daily table into SQLite. Safe to run any number of times."""

from __future__ import annotations

import logging
import sqlite3
from contextlib import closing
from importlib.resources import files
from pathlib import Path

import pandas as pd

from weatherflow.config import City

logger = logging.getLogger(__name__)

SCHEMA_SQL = files("weatherflow").joinpath("schema.sql").read_text(encoding="utf-8")

UPSERT_CITY = """
    INSERT INTO cities (name, latitude, longitude) VALUES (?, ?, ?)
    ON CONFLICT (name) DO UPDATE SET
        latitude = excluded.latitude,
        longitude = excluded.longitude
"""

UPSERT_DAY = """
    INSERT INTO daily_weather
        (city_id, date, temp_max_c, temp_min_c, precipitation_mm, wind_max_kmh, sunshine_h)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT (city_id, date) DO UPDATE SET
        temp_max_c = excluded.temp_max_c,
        temp_min_c = excluded.temp_min_c,
        precipitation_mm = excluded.precipitation_mm,
        wind_max_kmh = excluded.wind_max_kmh,
        sunshine_h = excluded.sunshine_h
"""


def connect(db_path: Path) -> sqlite3.Connection:
    """Open the database, creating its folder and tables if they don't exist yet."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    return conn


def load_days(conn: sqlite3.Connection, df: pd.DataFrame, cities: tuple[City, ...]) -> int:
    """Insert or update every row of df in one transaction. Returns the number of rows."""
    df = df.astype(object).where(df.notna(), None)  # NaN -> None, stored as NULL
    with conn:  # a transaction: everything is saved, or nothing is
        city_rows = [(city.name, city.latitude, city.longitude) for city in cities]
        conn.executemany(UPSERT_CITY, city_rows)
        city_ids = dict(conn.execute("SELECT name, city_id FROM cities"))
        day_rows = [
            (
                city_ids[row.city],
                str(row.date),
                row.temp_max_c,
                row.temp_min_c,
                row.precipitation_mm,
                row.wind_max_kmh,
                row.sunshine_h,
            )
            for row in df.itertuples(index=False)
        ]
        conn.executemany(UPSERT_DAY, day_rows)
    return len(day_rows)


def load_file(db_path: Path, csv_path: Path, cities: tuple[City, ...]) -> int:
    """Read the processed CSV and load it into the database."""
    df = pd.read_csv(csv_path)
    with closing(connect(db_path)) as conn:
        return load_days(conn, df, cities)
