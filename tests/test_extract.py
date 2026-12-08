from datetime import date
from pathlib import Path

from weatherflow.config import City
from weatherflow.extract import build_params, raw_path

WARSAW = City(name="Warsaw", latitude=52.23, longitude=21.01)


def test_build_params_formats_dates_and_variables() -> None:
    params = build_params(WARSAW, date(2024, 1, 1), date(2024, 1, 7))

    assert params["start_date"] == "2024-01-01"
    assert params["end_date"] == "2024-01-07"
    assert params["daily"].startswith("temperature_2m_max,temperature_2m_min,")


def test_raw_path_makes_a_safe_file_name() -> None:

    new_york = City(name="New York", latitude=40.71, longitude=-74.01)
    path = raw_path(Path("data/raw"), new_york, date(2024, 1, 1), date(2024, 12, 31))

    assert path == Path("data/raw/new_york_2024-01-01_2024-12-31.json")
