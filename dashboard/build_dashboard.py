"""Build one Excel dashboard from the notebook's aggregate CSVs."""

import csv
from itertools import groupby
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side

DATA = Path("data")
WINDOWS = (30, 60, 90)


def read_paid(name):
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return [row for row in csv.DictReader(file) if row["basket_rule"] == "paid"]


def by_window(rows):
    ordered = sorted(rows, key=lambda row: int(row["window_days"]))
    if tuple(int(row["window_days"]) for row in ordered) != WINDOWS:
        raise ValueError("Expected one aggregate row per 30-, 60-, and 90-day window")
    return ordered


def read_rate(text):
    rate = float(text)
    if not 0 <= rate <= 1:
        raise ValueError("Repeat rate must be a fraction between 0 and 1")
    return rate


def main():
    headline = by_window(row for row in read_paid("repeat_rates.csv") if row["start_day"] == "1")
    cohorts = read_paid("repeat_cohorts.csv")
    if not cohorts:
        raise ValueError("The cohort export has no paid-basket rows")

    book = Workbook()
    sheet = book.active
    sheet.title = "Dashboard"
    sheet.sheet_view.showGridLines = False
    sheet.sheet_view.showRowColHeaders = False
    for column, width in zip("ABCDEF", (3, 26, 16, 17, 17, 17), strict=True):
        sheet.column_dimensions[column].width = width

    plum, ink, muted = "382740", "252D27", "4C6253"
    paper, lilac, leaf = "F2F5F0", "EFEAF2", "DDE9DD"

    def style(name, *, size=11, color=ink, bg="FFFFFF", bold=False, display=False, center=False,
              fmt="General", rule=False):
        book.add_named_style(NamedStyle(
            name=name,
            font=Font(name="Georgia" if display else "Calibri", size=size, color=color, bold=bold),
            fill=PatternFill("solid", fgColor=bg),
            alignment=Alignment(horizontal="center" if center else "left", vertical="center", indent=0 if center else 1),
            number_format=fmt,
            border=Border(bottom=Side(style="hair", color="DDE5DA")) if rule else Border(),
        ))

    style("title", size=24, color="FFFFFF", bg=plum, display=True, bold=True)
    style("subtitle", color="FFFFFF", bg=plum)
    style("section", size=13, color=plum, bold=True)
    style("heading", bg=leaf, bold=True)
    style("window", bg=leaf, bold=True, center=True)
    style("summary_label", bg=lilac, color=plum)
    style("summary_rate", size=21, bg=lilac, color=plum, display=True, bold=True, center=True, fmt="0.00%")
    style("summary_count", bg=lilac, color=plum, center=True, fmt="#,##0")
    style("note", size=10, color=muted)
    style("cohort_label", bg=paper, rule=True)
    style("cohort_size", bg=paper, center=True, fmt="#,##0", rule=True)
    for name, fill in (("blank", "FFFFFF"), ("low", "EEF4EB"), ("mid", "D2E7CF"), ("high", "AED4B6")):
        style(name, bg=fill, center=True, fmt="0.00%", rule=True)

    def put(row, column, value, cell_style, through=None):
        if through:
            sheet.merge_cells(start_row=row, start_column=column, end_row=row, end_column=through)
        sheet.cell(row, column, value).style = cell_style

    for row, height in {1: 8, 2: 39, 3: 24, 4: 11, 5: 24, 6: 38, 7: 20, 8: 23, 9: 15, 10: 22, 11: 19, 12: 24}.items():
        sheet.row_dimensions[row].height = height
    put(2, 2, "When households shop again", "title", 6)
    put(3, 2, "First observed paid trip in a frequent-shopper panel", "subtitle", 6)
    put(5, 2, "Overall household repeat", "heading", 3)
    put(6, 2, "Repeat rate", "summary_label", 3)
    put(7, 2, "Returned households", "summary_label", 3)
    put(8, 2, "Eligible households", "summary_label", 3)
    for col, window, point in zip(range(4, 7), WINDOWS, headline, strict=True):
        put(5, col, f"{window} days", "window")
        put(6, col, read_rate(point["repeat_rate"]), "summary_rate")
        put(7, col, int(point["returning_households"]), "summary_count")
        put(8, col, int(point["eligible_households"]), "summary_count")
        put(12, col, f"{window} days", "window")

    put(10, 2, "Repeat by first study week", "section", 6)
    put(11, 2, "Four-week entry groups. The cohort size is the denominator for each visible rate.", "note", 6)
    put(12, 2, "Entry study weeks", "heading")
    put(12, 3, "Cohort size", "window")

    def cohort_key(row):
        return int(row["cohort_start_week"]), int(row["cohort_end_week"])

    groups = groupby(sorted(cohorts, key=cohort_key), key=cohort_key)
    for row, ((start, end), cells) in enumerate(groups, 13):
        points = by_window(cells)
        size = int(points[0]["cohort_households"])
        if any(int(point["cohort_households"]) != size for point in points):
            raise ValueError("Cohort size differs between windows")
        sheet.row_dimensions[row].height = 20
        put(row, 2, f"Weeks {start}–{end}", "cohort_label")
        put(row, 3, size, "cohort_size")
        for col, point in enumerate(points, 4):
            status, rate = point["cohort_status"], point["repeat_rate"]
            if status in ("sparse", "incomplete") and not rate:
                put(row, col, None, "blank")
            elif status == "reportable" and int(point["eligible_households"]) == size:
                rate = read_rate(rate)
                shade = "high" if rate >= 0.95 else "mid" if rate >= 0.85 else "low"
                put(row, col, rate, shade)
            else:
                raise ValueError("Cohort rate or denominator disagrees with its status")

    notes = (
        "Shading: below 85%, 85% to below 95%, and 95% or higher.",
        "Blank rates: fewer than 30 households or incomplete follow-up.",
        "Returns are later paid shopping days. Only households with full follow-up are eligible.",
        "The first observed trip is not an acquisition date.",
        "Source: dunnhumby’s The Complete Journey. One retailer; observed through study day 711.",
    )
    sheet.row_dimensions[row + 1].height = 10
    for row, note in enumerate(notes, row + 2):
        put(row, 2, note, "note", 6)
        sheet.row_dimensions[row].height = 16
    sheet.print_area = f"B2:F{row}"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.orientation = sheet.ORIENTATION_PORTRAIT
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.fitToWidth = sheet.page_setup.fitToHeight = 1
    sheet.print_options.horizontalCentered = True

    output = DATA / "retention_dashboard.xlsx"
    book.save(output)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
