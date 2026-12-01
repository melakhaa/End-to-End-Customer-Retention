"""Check the repeat SQL against boundary cases and local basket histories."""

import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

SQL = Path("sql")
WINDOWS_SQL = (SQL / "household_repeat_windows.sql").read_text(encoding="utf-8")
RATES_SQL = (SQL / "repeat_rates.sql").read_text(encoding="utf-8")
COHORT_SQL = (SQL / "cohort_repeat_rates.sql").read_text(encoding="utf-8")


def check_boundaries():
    fixture = [
        (1, 681, 1), (1, 681, 1), (1, 711, 1),  # Return exactly at +30 and the cutoff.
        (2, 681, 1), (2, 681, 1),               # Same-day baskets only.
        (3, 682, 1), (3, 683, 1),               # Quick return, but one day short of full follow-up.
        (4, 651, 1), (4, 711, 1),               # Exactly +60.
        (5, 621, 1), (5, 711, 1),               # Exactly +90.
        (6, 1, 0), (6, 7, 1), (6, 10, 0), (6, 12, 1), (6, 50, 1),
        (7, 21, 0),                             # No paid baskets.
    ]
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE baskets (household_key, study_day, study_week, is_paid)")
        db.executemany("INSERT INTO baskets VALUES (?, ?, ?, ?)", (
            (key, day, (day + 1) // 7 + 1, paid) for key, day, paid in fixture
        ))
        db.execute(WINDOWS_SQL)
        flags = [flag for (flag,) in db.execute("""
            SELECT returned FROM household_repeat_windows
            WHERE basket_rule = 'paid' AND start_day = 1
            ORDER BY household_key, window_days
        """)]
        assert flags == [
            1, None, None,
            0, None, None,
            None, None, None,
            0, 1, None,
            0, 0, 1,
            1, 1, 1,
        ], "Window inclusion or same-day handling differs from the fixture"
        anchors = db.execute("""
            SELECT start_day, basket_rule, first_day, next_day FROM household_repeat_windows
            WHERE household_key = 6 AND window_days = 30 ORDER BY start_day, basket_rule
        """).fetchall()
        assert anchors == [(1, "all", 1, 7), (1, "paid", 7, 12), (8, "all", 10, 12), (8, "paid", 12, 50)]
        paid = [row[2:] for row in db.execute(RATES_SQL) if row[:2] == (1, "paid")]
        assert paid == [(30, 5, 2, 0.4), (60, 3, 2, 2 / 3), (90, 2, 2, 1.0)]

        for start, width, rule, week, expected in (
            (1, 1, "paid", 98, (3, 2, None, None, "incomplete")),
            (1, 1, "paid", 2, (1, 1, None, None, "sparse")),
            (1, 4, "all", 1, (2, 2, 1, 0.5, "reportable")),
            (8, 1, "all", 2, (1, 1, None, None, "sparse")),
        ):
            cells = db.execute(COHORT_SQL, {"start_day": start, "cohort_weeks": width, "min_households": 2})
            cell = next(row for row in cells if row[:2] == (rule, week) and row[3] == 30)
            assert cell[2] == week + width - 1 and cell[4:] == expected
    print("Synthetic repeat, cutoff, basket-rule and cohort cases passed.")


def check_local_histories():
    with closing(sqlite3.connect("file:data/retention.sqlite?mode=ro", uri=True)) as db:
        assert db.execute("SELECT MAX(study_day) FROM baskets").fetchone() == (711,)
        assert db.execute("""
            SELECT 1 FROM baskets GROUP BY study_day HAVING MIN(study_week) <> MAX(study_week) LIMIT 1
        """).fetchone() is None, "A study day maps to more than one study week"
        db.execute(WINDOWS_SQL)
        sample = db.execute("""
            SELECT household_key FROM (SELECT DISTINCT household_key FROM baskets ORDER BY household_key LIMIT 5)
            UNION SELECT MIN(household_key) FROM household_repeat_windows WHERE first_day < 8
            UNION SELECT household_key FROM household_repeat_windows WHERE returned IS NULL
        """).fetchall()
        for (key,) in sample:
            baskets = db.execute("""
                SELECT study_day, study_week, is_paid FROM baskets WHERE household_key = ?
            """, (key,)).fetchall()
            expected = []
            for rule in ("all", "paid"):
                for start in (1, 8):
                    days = sorted({(day, week) for day, week, paid in baskets if day >= start and (paid or rule == "all")})
                    if not days:
                        continue
                    first, week = days[0]
                    later = days[1][0] if len(days) > 1 else None
                    for window in (30, 60, 90):
                        flag = None if first + window > 711 else int(later is not None and later <= first + window)
                        expected.append((rule, start, first, week, later, window, flag))
            actual = db.execute("""
                SELECT basket_rule, start_day, first_day, first_week, next_day, window_days, returned
                FROM household_repeat_windows WHERE household_key = ?
                ORDER BY basket_rule, start_day, window_days
            """, (key,)).fetchall()
            assert actual == expected, "A household's SQL result differs from its basket history"

        rates = db.execute(RATES_SQL).fetchall()
        assert [n for start, rule, _, n, _, _ in rates if (start, rule) == (1, "paid")] == [2500, 2499, 2499]
        for start in (1, 8):
            headline = {(rule, days): n for scope, rule, days, n, _, _ in rates if scope == start}
            for width in (1, 4):
                eligible = Counter()
                cells = db.execute(COHORT_SQL, {"start_day": start, "cohort_weeks": width, "min_households": 30})
                for rule, _, _, days, _, n, _, _, _ in cells:
                    eligible[rule, days] += n
                assert eligible == headline, "Cohort denominators do not add up to the headline denominators"
    print(f"Spot-checked {len(sample)} household histories; cohort denominators reconcile at both widths.")


if __name__ == "__main__":
    check_boundaries()
    check_local_histories()
