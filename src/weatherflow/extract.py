"""Download daily weather from the Open-Meteo archive API and save it untouched"""

from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path
from typing import Any

import requests

from weatherflow.config import City, Settings

logger = logging.getLogger(__name__)

DAILY_VARIABLES = (
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "sunshine_duration",
)


def build_params(city: City, start: date, end: date) -> dict[str, str | float]:
    """Query parameters for one city and period, exactly as the API expects them."""
    return {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "auto",
    }


def raw_path(raw_dir: Path, city: City, start: date, end: date) -> Path:
    """Where the raw file for one city and period lives: warsaw_2024-01-01_2024-12-31.json."""
    slug = city.name.lower().replace(" ", "_")

    return raw_dir / f"{slug}_{start.isoformat()}_{end.isoformat()}.json"


def fetch_city(session: requests.Session, settings: Settings, city: City) -> dict[str, Any]:
    """Download one city's daily weather and return the API's answer as a dict."""
    params = build_params(city=city, start=settings.start_date, end=settings.end_date)
    response = session.get(settings.base_url, params=params, timeout=settings.timeout_seconds)

    if response.status_code == 400:
        reason = response.json().get("reason", "unknown reason")
        raise ValueError(f"API rejected the request for {city.name}: {reason}")

    response.raise_for_status()

    return response.json()


def save_raw(payload: dict[str, Any], path: Path) -> None:
    """Write the API's answer to disk exactly as received, in readable JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def fetch_all(settings: Settings, *, force: bool = False) -> int:
    """Donwload every city. Returns the number of cities that failed."""
    failures = 0
    with requests.Session() as session:
        for city in settings.cities:
            path = raw_path(settings.raw_dir, city, settings.start_date, settings.end_date)
            if path.exists() and not force:
                logger.info("%s: already downloaded, skipping (%s)", city.name, path.name)
                continue
            try:
                payload = fetch_city(session=session, settings=settings, city=city)
            except (requests.RequestException, ValueError) as error:
                logger.error("%s: download failed: %s", city.name, error)
                failures += 1
                continue
            save_raw(payload, path)
            logger.info(
                "%s: saved %d days to %s", city.name, len(payload["daily"]["time"]), path.name
            )

    return failures
