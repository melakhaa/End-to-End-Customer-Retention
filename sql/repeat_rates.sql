SELECT start_day, basket_rule, window_days,
       COUNT(returned) AS eligible_households,
       COALESCE(SUM(returned), 0) AS returning_households,
       AVG(returned) AS repeat_rate
FROM household_repeat_windows
GROUP BY start_day, basket_rule, window_days
ORDER BY start_day, basket_rule, window_days;
