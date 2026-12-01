"""Reconcile the Excel dashboard cells directly to the SQLite queries."""

import sqlite3
from collections import Counter
from contextlib import closing
from itertools import groupby
from math import isclose
from pathlib import Path

from openpyxl import load_workbook

SQL = Path("sql")


def check_rate(cell, expected):
    if expected is None:
        assert cell.value is None, f"{cell.coordinate} must be blank"
    else:
        assert cell.data_type == "n" and cell.number_format == "0.00%"
        assert isclose(cell.value, expected, rel_tol=0, abs_tol=1e-15), cell.coordinate


def main():
    with closing(sqlite3.connect("file:data/retention.sqlite?mode=ro", uri=True)) as db:
        db.execute((SQL / "household_repeat_windows.sql").read_text(encoding="utf-8"))
        headline = [row for row in db.execute((SQL / "repeat_rates.sql").read_text(encoding="utf-8"))
                    if row[:2] == (1, "paid")]
        cohorts = [row for row in db.execute(
            (SQL / "cohort_repeat_rates.sql").read_text(encoding="utf-8"),
            {"start_day": 1, "cohort_weeks": 4, "min_households": 30},
        ) if row[0] == "paid"]

    book = load_workbook("data/retention_dashboard.xlsx")
    assert book.sheetnames == ["Dashboard"]
    sheet = book.active
    columns = {30: 4, 60: 5, 90: 6}
    assert {row[2] for row in headline} == columns.keys()
    for _, _, window, eligible, returned, rate in headline:
        col = columns[window]
        assert sheet.cell(5, col).value == sheet.cell(12, col).value == f"{window} days"
        check_rate(sheet.cell(6, col), rate)
        assert (sheet.cell(7, col).value, sheet.cell(8, col).value) == (returned, eligible)

    assert cohorts, "Expected paid cohorts"
    checked = Counter()
    for row, ((start, end), points) in enumerate(groupby(cohorts, key=lambda point: point[1:3]), 13):
        assert sheet.cell(row, 2).value == f"Weeks {start}–{end}"
        for _, _, _, window, size, eligible, _, rate, status in points:
            assert sheet.cell(row, 3).value == size
            if status == "reportable":
                assert size == eligible and rate is not None
            else:
                assert rate is None
            check_rate(sheet.cell(row, columns[window]), rate)
            checked[status] += 1
    assert sheet.cell(row + 1, 2).value is None, "Unexpected additional cohort row"
    print(f"Headline rates and counts match SQL; {checked['reportable']} cohort rates match, "
          f"and {checked['sparse']} sparse and {checked['incomplete']} incomplete cells are blank.")


if __name__ == "__main__":
    main()
