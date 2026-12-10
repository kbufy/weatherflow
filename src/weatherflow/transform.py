"""Turn raw API answers into one tidy table: one row per city per day."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from weatherflow.config import Settings
from weatherflow.extract import raw_path

logger = logging.getLogger(__name__)

# API name -> our column name. Units go in the name, so nobody has to guess.
COLUMN_NAMES = {
    "time": "date",
    "temperature_2m_max": "temp_max_c",
    "temperature_2m_min": "temp_min_c",
    "precipitation_sum": "precipitation_mm",
    "wind_speed_10m_max": "wind_max_kmh",
    "sunshine_duration": "sunshine_h",
}
SECONDS_PER_HOUR = 3600


def read_raw(path: Path) -> dict[str, Any]:
    """Load one raw JSON file back into a dict."""
    return json.loads(path.read_text(encoding="utf-8"))


def to_daily_frame(payload: dict[str, Any], city_name: str) -> pd.DataFrame:
    """One city's API answer -> a DataFrame with one row per day."""
    daily = payload["daily"]
    lengths = {name: len(values) for name, values in daily.items()}
    if len(set(lengths.values())) != 1:
        raise ValueError(f"{city_name}: daily lists have different lengths: {lengths}")

    df = pd.DataFrame(daily).rename(columns=COLUMN_NAMES)
    df = df.assign(
        city=city_name,
        date=pd.to_datetime(df["date"]).dt.date,
        sunshine_h=(df["sunshine_h"] / SECONDS_PER_HOUR).round(2),
    )

    missing = int(df.drop(columns=["city", "date"]).isna().sum().sum())
    if missing:
        logger.warning("%s: %d missing values (kept as empty)", city_name, missing)

    return df[["city", *COLUMN_NAMES.values()]]


def transform_all(settings: Settings) -> pd.DataFrame:
    """Read every city's raw file and stack them into one table."""
    frames = []
    for city in settings.cities:
        path = raw_path(settings.raw_dir, city, settings.start_date, settings.end_date)
        if not path.exists():
            raise FileNotFoundError(f"No raw data for {city.name}; run `weatherflow fetch` first")
        frames.append(to_daily_frame(read_raw(path), city.name))

    return pd.concat(frames, ignore_index=True)
