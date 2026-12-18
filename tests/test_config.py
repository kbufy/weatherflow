from datetime import date
from pathlib import Path

import pytest

from weatherflow.config import load_settings

VALID_CONFIG = """
[api]
base_url = "https://example.com/archive"
timeout_seconds = 10

[period]
start_date = 2024-01-01
end_date = 2024-01-31

[paths]
raw_dir = "data/raw"
processed_dir = "data/processed"
database = "data/weather.db"
report_dir = "output"
sql_dir = "sql"

[[cities]]
name = "Warsaw"
latitude = 52.23
longitude = 21.01
"""


def write_config(folder: Path, text: str) -> Path:
    path = folder / "config.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_settings_reads_dates_and_cities(tmp_path: Path) -> None:
    settings = load_settings(write_config(tmp_path, VALID_CONFIG))

    assert settings.start_date == date(2024, 1, 1)
    assert [city.name for city in settings.cities] == ["Warsaw"]


def test_paths_are_relative_to_the_config_file(tmp_path: Path) -> None:
    settings = load_settings(write_config(tmp_path, VALID_CONFIG))

    assert settings.raw_dir == tmp_path / "data" / "raw"


def test_start_after_end_is_rejected(tmp_path: Path) -> None:
    bad_config = VALID_CONFIG.replace("end_date = 2024-01-31", "end_date = 2023-12-31")

    with pytest.raises(ValueError, match="after end_date"):
        load_settings(write_config(tmp_path, bad_config))


def test_config_without_cities_is_rejected(tmp_path: Path) -> None:
    without_cities = VALID_CONFIG.split("[[cities]]")[0]
    bad_config = "cities = []\n" + without_cities

    with pytest.raises(ValueError, match="config must list at least one city"):
        load_settings(write_config(tmp_path, bad_config))
