-- Bind :start_day (1 or 8), :cohort_weeks (1 or 4), and :min_households as integers.
WITH cohort_totals AS (
    SELECT basket_rule, 1 + ((first_week - 1) / :cohort_weeks) * :cohort_weeks AS cohort_start_week,
           window_days, COUNT(*) AS cohort_households, COUNT(returned) AS eligible_households,
           SUM(returned) AS returning_households, AVG(returned) AS repeat_rate
    FROM household_repeat_windows
    WHERE start_day = :start_day
    GROUP BY basket_rule, cohort_start_week, window_days
),
reviewed AS (
    SELECT *,
           CASE WHEN eligible_households < cohort_households THEN 'incomplete'
                WHEN cohort_households < :min_households THEN 'sparse'
                ELSE 'reportable'
           END AS cohort_status
    FROM cohort_totals
)
SELECT basket_rule, cohort_start_week, cohort_start_week + :cohort_weeks - 1 AS cohort_end_week,
       window_days, cohort_households, eligible_households,
       CASE WHEN cohort_status = 'reportable' THEN returning_households END AS returning_households,
       CASE WHEN cohort_status = 'reportable' THEN repeat_rate END AS repeat_rate,
       cohort_status
FROM reviewed
ORDER BY basket_rule, cohort_start_week, window_days;
