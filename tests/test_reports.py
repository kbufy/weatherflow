import sqlite3
from pathlib import Path

from openpyxl import load_workbook

from weatherflow.load import SCHEMA_SQL
from weatherflow.report import build_report

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"


def make_database(path: Path) -> None:
    """A tiny database: two cities, two days each, in two different months."""
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA_SQL)
    conn.executemany(
        "INSERT INTO cities (city_id, name, latitude, longitude) VALUES (?, ?, ?, ?)",
        [(1, "Oslo", 59.91, 10.75), (2, "Rome", 41.9, 12.5)],
    )
    conn.executemany(
        "INSERT INTO daily_weather (city_id, date, temp_max_c, precipitation_mm, sunshine_h)"
        "VALUES (?, ?, ?, ?, ?)",
        [
            (1, "2024-01-15", -2.0, 1.0, 3.0),
            (1, "2024-02-15", 1.0, 0.0, 5.0),
            (2, "2024-01-15", 12.0, 0.0, 6.0),
            (2, "2024-02-15", 14.0, 2.0, 7.0),
        ],
    )
    conn.commit()
    conn.close()


def workbook_rows(path: Path, sheet: str) -> list[list]:
    """All data rows of one sheet (without the header) as plain lists."""
    ws = load_workbook(path)[sheet]
    return [[cell.value for cell in row] for row in ws.iter_rows(min_row=2)]


def test_report_has_three_sheets_and_one_column_per_city(tmp_path: Path) -> None:
    db_path = tmp_path / "weather.db"
    output_path = tmp_path / "report.xlsx"
    make_database(db_path)

    build_report(db_path, SQL_DIR, output_path)

    workbook = load_workbook(output_path)
    assert workbook.sheetnames == ["Temperature", "Monthly", "Hottest days"]
    header = [cell.value for cell in workbook["Temperature"][1]]
    assert header == ["month", "Oslo", "Rome"]


def test_hottest_days_are_the_warmest(tmp_path: Path) -> None:
    db_path = tmp_path / "weather.db"
    output_path = tmp_path / "report.xlsx"
    make_database(db_path)

    build_report(db_path, SQL_DIR, output_path)

    rows = workbook_rows(output_path, sheet="Hottest days")
    assert rows == [["Rome", "2024-02-15", 14.0], ["Oslo", "2024-02-15", 1.0]]
