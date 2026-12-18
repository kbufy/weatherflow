"""Build a formatted Excel report from the SQL queries in sql/."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(fill_type="solid", fgColor="1F4E78")


def run_query(conn: sqlite3.Connection, sql_path: Path) -> pd.DataFrame:
    """Run one .sql file and return its result as a DataFrame."""
    return pd.read_sql_query(sql_path.read_text(encoding="utf-8"), conn)


def style_sheet(ws: Worksheet) -> None:
    """Bold colored header, column widths that fit, frozen header row, filters."""
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    for column in ws.columns:
        longest = max(len(str(cell.value)) for cell in column if cell.value is not None)
        ws.column_dimensions[get_column_letter(column[0].column)].width = longest + 2
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions


def add_temperature_chart(ws: Worksheet) -> None:
    """A line chart of the Temperature sheet: one line per city, months along the bottom."""
    last_row = ws.max_row
    last_col = ws.max_column
    chart = LineChart()
    chart.title = "Average daily maximum temperature by month"
    chart.y_axis.title = "°C"
    chart.x_axis.title = "Month"
    # without these two lines, recent Excel hides the axes
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    cities = Reference(ws, min_col=2, max_col=last_col, min_row=1, max_row=last_row)
    months = Reference(ws, min_col=1, min_row=2, max_row=last_row)
    chart.add_data(cities, titles_from_data=True)
    chart.set_categories(months)
    for series in chart.series:
        series.smooth = False
    chart.width = 24
    chart.height = 12
    ws.add_chart(chart, f"{get_column_letter(last_col + 2)}2")


def build_report(db_path: Path, sql_dir: Path, output_path: Path) -> None:
    """Run the queries, write three sheets, then style them and add the chart."""
    with closing(sqlite3.connect(db_path)) as conn:
        monthly = run_query(conn, sql_dir / "01_monthly_summary.sql")
        hottest = run_query(conn, sql_dir / "02_hottest_day.sql")

    temperature = monthly.pivot(index="month", columns="city", values="avg_max_c").reset_index()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        temperature.to_excel(writer, sheet_name="Temperature", index=False)
        monthly.to_excel(writer, sheet_name="Monthly", index=False)
        hottest.to_excel(writer, sheet_name="Hottest days", index=False)

    workbook = load_workbook(filename=output_path)
    for ws in workbook.worksheets:
        style_sheet(ws)
    add_temperature_chart(workbook["Temperature"])
    workbook.save(filename=output_path)
