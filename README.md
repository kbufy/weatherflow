# weatherflow

A small data pipeline that downloads daily weather for several cities, stores it in SQLite, analyses it with SQL and produces a formatted Excel report.

![report.png](docs/report.png)
[Image blocked: Excel report with a monthly temperature chart]

## Why

The main objective of the project is to retrieve abstract data from a weather API and turns it into a database and an Excel report. Therefore, it covers training in SQLite and Python, including the use of the openpyxl, pandas, and pytest libraries.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

    git clone https://github.com/kbufy/weatherflow.git
    cd weatherflow
    uv sync
    uv run weatherflow run

The report appears in `output/`. Cities, dates and paths are set in `config.toml`.

## How it works

| Step | Command | Result |
| --- | --- | --- |
| Extract | `weatherflow fetch` | raw JSON per city from the Open-Meteo API, in `data/raw/` |
| Transform | `weatherflow transform` | one tidy CSV, one row per city per day |
| Load | `weatherflow load` | a SQLite database with `cities` and `daily_weather` tables |
| Report | `weatherflow report` | an Excel report built from the queries in `sql/` |

## Example findings (2024)
Given four localities - Lisbon, Oslo, Rome, Warsaw:
- Hottest day was recorded in Rome on 20th June (38.9 °C)
- The longest streak of days without precipitation occurred in Lisbon from 30th July to 17th September (50 days)
- The most sunshine was recorded in Oslo in May (431 hours)

## Tech

Python 3.13 · pandas · SQLite (CTEs, window functions) · openpyxl · pytest · ruff · uv