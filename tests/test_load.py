import sqlite3
from datetime import date

import pandas as pd
import pytest

from weatherflow.config import City
from weatherflow.load import SCHEMA_SQL, load_days

CITIES = (City("Warsaw", 52.23, 21.01),)


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.executescript(SCHEMA_SQL)
    yield connection
    connection.close()


@pytest.fixture
def days() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "city": ["Warsaw", "Warsaw"],
            "date": [date(2024, 1, 1), date(2024, 1, 2)],
            "temp_max_c": [1.5, float("nan")],
            "temp_min_c": [-3.0, -4.1],
            "precipitation_mm": [0.0, 2.3],
            "wind_max_kmh": [12.0, 20.1],
            "sunshine_h": [2.0, 0.0],
        }
    )


def count_rows(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM daily_weather").fetchone()[0]


def test_loading_twice_does_not_duplicate_rows(conn, days) -> None:
    load_days(conn, days, CITIES)
    load_days(conn, days, CITIES)

    assert count_rows(conn) == 2


def test_reloading_updates_changed_values(conn, days) -> None:
    load_days(conn, days, CITIES)
    load_days(conn, days.assign(temp_min_c=[-5.0, -6.0]), CITIES)

    temps = conn.execute("SELECT temp_min_c FROM daily_weather ORDER BY date").fetchall()
    assert temps == [(-5.0,), (-6.0,)]


def test_missing_values_become_null(conn, days) -> None:
    load_days(conn, days, CITIES)

    value = conn.execute(
        "SELECT temp_max_c FROM daily_weather WHERE date = '2024-01-02'"
    ).fetchone()[0]
    assert value is None


def test_negative_precipitation_is_rejected(conn, days) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        load_days(conn, days.assign(precipitation_mm=[-1.0, 0.0]), CITIES)

    assert count_rows(conn) == 0
