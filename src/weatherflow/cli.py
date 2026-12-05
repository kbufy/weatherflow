"""Command-line interface: 'weatherflow <command>'."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from weatherflow.config import Settings, load_settings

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
    commands.add_parser("show-config", help="print the settings and exit")

    return parser


def show_config(settings: Settings) -> None:
    logger.info("Period: %s to %s", settings.start_date, settings.end_date)
    logger.info("Cities: %s", ", ".join(city.name for city in settings.cities))
    logger.info("Raw data folder: %s", settings.raw_dir)
    logger.info("Database: %s", settings.database_path)


def main(argv: list[str] | None = None) -> int:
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

    if args.command == "show-config":
        show_config(settings)

    logger.debug("Loaded config from %s", args.config.resolve())

    return 0
