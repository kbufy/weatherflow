"""Load settings from config.toml into typed, read-only objects."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class City:
    name: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class Settings:
    base_url: str
    timeout_seconds: int
    start_date: date
    end_date: date
    raw_dir: Path
    processed_dir: Path
    database_path: Path
    report_dir: Path
    sql_dir: Path
    cities: tuple[City, ...]


def load_settings(config_path: Path) -> Settings:
    """Read the config file and check it makes sense before anything else runs."""
    with config_path.open("rb") as f:
        raw = tomllib.load(f)

    base_dir = config_path.parent
    settings = Settings(
        base_url=raw["api"]["base_url"],
        timeout_seconds=raw["api"]["timeout_seconds"],
        start_date=raw["period"]["start_date"],
        end_date=raw["period"]["end_date"],
        raw_dir=base_dir / raw["paths"]["raw_dir"],
        processed_dir=base_dir / raw["paths"]["processed_dir"],
        database_path=base_dir / raw["paths"]["database"],
        report_dir=base_dir / raw["paths"]["report_dir"],
        sql_dir=base_dir / raw["paths"]["sql_dir"],
        cities=tuple(City(**city) for city in raw["cities"]),
    )
    _validate(settings)
    return settings


def _validate(settings: Settings) -> None:
    if settings.start_date > settings.end_date:
        raise ValueError(
            f"start_date ({settings.start_date}) is after end_date ({settings.end_date})"
        )
    if not settings.cities:
        raise ValueError("config must list at least one city")
