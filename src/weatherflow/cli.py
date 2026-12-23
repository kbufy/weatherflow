"""Command-line interface: 'weatherflow <command>'."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from weatherflow.config import Settings, load_settings
from weatherflow.extract import fetch_all
from weatherflow.load import load_file
from weatherflow.report import build_report
from weatherflow.transform import transform_all

logger = logging.getLogger("weatherflow")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="weatherflow",
        description="Download daily weather data, store it in SQLite and build an Excel report.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.toml"),
        help="path to the config file (default: config.toml)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug messages")

    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show-config", help="show the settings and exit")
    fetch = commands.add_parser("fetch", help="download raw weather data for every city")
    fetch.add_argument("--force", action="store_true", help="download again even if files exist")
    commands.add_parser("transform", help="turn the raw files into one tidy CSV")
    commands.add_parser("load", help="load the tidy CSV into the SQLite database")
    commands.add_parser("report", help="build the Excel report from the database")
    commands.add_parser("run", help="fetch, transform, load and report, in that order")

    return parser


def show_config(settings: Settings) -> int:
    """Log the main settings so they can be checked."""
    logger.info("Period: %s to %s", settings.start_date, settings.end_date)
    logger.info("Cities: %s", ", ".join(city.name for city in settings.cities))
    logger.info("Raw data folder: %s", settings.raw_dir)
    logger.info("Database: %s", settings.database_path)
    return 0


def run_fetch(settings: Settings, *, force: bool = False) -> int:
    """Download raw data for every city and return 1 if any city fails."""
    failures = fetch_all(settings, force=force)
    if failures:
        logger.error("%d of %d cities failed", failures, len(settings.cities))
        return 1
    return 0


def run_transform(settings: Settings) -> int:
    """Turn the raw files into one tidy CSV."""
    try:
        df = transform_all(settings)
    except FileNotFoundError as error:
        logger.error("%s", error)
        return 1
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
    output_path = settings.processed_dir / "daily_weather.csv"
    df.to_csv(output_path, index=False)
    logger.info("Wrote %d rows to %s", len(df), output_path)
    return 0


def run_load(settings: Settings) -> int:
    """Load the tidy CSV into the SQLite database."""
    csv_path = settings.processed_dir / "daily_weather.csv"
    if not csv_path.is_file():
        logger.error("No processed data at %s; run 'weatherflow transform' first", csv_path)
        return 1
    n_rows = load_file(settings.database_path, csv_path, settings.cities)
    logger.info("Loaded %d rows into %s", n_rows, settings.database_path)
    return 0


def run_report(settings: Settings) -> int:
    """Build the Excel report from the database."""
    if not settings.database_path.is_file():
        logger.error("No database at %s; run 'weatherflow load' first", settings.database_path)
        return 1
    output_path = settings.report_dir / f"weather_report_{settings.start_date.year}.xlsx"
    build_report(settings.database_path, settings.sql_dir, output_path)
    logger.info("Report written to %s", output_path)
    return 0


def run_all(settings: Settings) -> int:
    """Run every step in order and stop at the first one that fails."""
    for step in (run_fetch, run_transform, run_load, run_report):
        exit_code = step(settings)
        if exit_code != 0:
            return exit_code
    return 0


def main(argv: list[str] | None = None) -> int:
    """Read the command and the config, then run the chosen step."""
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    if not args.config.is_file():
        logger.error("Config file not found: %s", args.config)
        return 1
    settings = load_settings(args.config)
    logger.debug("Loaded config from %s", args.config.resolve())

    if args.command == "show-config":
        return show_config(settings)
    if args.command == "fetch":
        return run_fetch(settings, force=args.force)
    if args.command == "transform":
        return run_transform(settings)
    if args.command == "load":
        return run_load(settings)
    if args.command == "report":
        return run_report(settings)
    return run_all(settings)
