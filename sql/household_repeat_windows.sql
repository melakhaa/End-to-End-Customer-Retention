-- Run first on the same connection as the reporting queries.
-- Removing days 1–7 re-anchors first visits without changing the observation end.
CREATE TEMP TABLE household_repeat_windows AS
WITH variants(basket_rule, start_day) AS (
    VALUES ('paid', 1), ('all', 1), ('paid', 8), ('all', 8)
),
windows(window_days) AS (
    VALUES (30), (60), (90)
),
observation AS (
    SELECT MAX(study_day) AS end_day FROM baskets
),
shopping_days AS (
    SELECT v.basket_rule, v.start_day, b.household_key, b.study_day,
           MIN(b.study_week) AS study_week
    FROM variants AS v
    CROSS JOIN baskets AS b
    WHERE b.study_day >= v.start_day
      AND (v.basket_rule = 'all' OR b.is_paid = 1)
    GROUP BY v.basket_rule, v.start_day, b.household_key, b.study_day
),
ordered_days AS (
    SELECT *,
           ROW_NUMBER() OVER history AS day_number,
           LEAD(study_day) OVER history AS next_day
    FROM shopping_days
    WINDOW history AS (PARTITION BY basket_rule, start_day, household_key ORDER BY study_day)
)
SELECT d.basket_rule, d.start_day, d.household_key,
       d.study_day AS first_day, d.study_week AS first_week, d.next_day, w.window_days,
       -- NULL means incomplete follow-up, not a non-return.
       CASE WHEN d.study_day + w.window_days <= o.end_day
            THEN COALESCE(d.next_day - d.study_day <= w.window_days, 0)
       END AS returned
FROM ordered_days AS d
CROSS JOIN windows AS w
CROSS JOIN observation AS o
WHERE d.day_number = 1;
