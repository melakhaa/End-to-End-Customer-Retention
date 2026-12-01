# Implementation Plan

**Status:** All six steps are complete for local use. Follow the [workflow conventions](workflow.md): use `.venv/`, show the checks for each section, and pause for review before moving on.

## 1. Define the Problem — complete

Ask how soon households in this grocery panel shop again after their first observed qualifying purchase. The [analysis rules](../README.md#analysis-rules) define the unit, repeat windows, and follow-up requirements.

## 2. Data Collection — complete

Obtain the original Complete Journey transaction file and confirm household linkage, basket identity, study-day coverage, and follow-up. The [validation report](complete_journey_validation.md) records the source, checks, and limits.

## 3. Data Cleaning — complete

See the [cleaning review](basket_cleaning.md) for results and rerun steps.

- Start `notebooks/retention_analysis.ipynb` with a cleaning section. Read the necessary columns from the unchanged `data/transaction_data.csv` with explicit types; use 64-bit basket IDs.
- Group item lines into one row per basket with basket ID, household ID, study day, study week, item-line count, and a provisional paid-basket flag. Flag a basket only if at least one line has **both** positive quantity and positive sales. Keep the flagged and unflagged baskets in the clean table so the eligibility rule can be reviewed without rereading the raw file.
- Save the basket table in a local SQLite database under ignored `data/`. Python’s built-in `sqlite3` is enough to run the planned queries without a database server.

**Review gate:** Verify key uniqueness and household/day consistency; reconcile item counts with 2,595,732 source lines and basket counts with 276,484 source baskets. Explain the 945 baskets excluded by the provisional rule and review unusual quantities without silently dropping rows. Re-running the section must not append duplicate baskets.

## 4. Analyzing the Data — complete

See the [repeat analysis review](repeat_analysis.md) for results and rerun steps.

- Add reusable queries under `sql/`. Derive each household’s first qualifying study day and earliest qualifying basket on a later day. For each 30-, 60-, and 90-day window, report eligible households, returning households, and their ratio. Run the SQL from the notebook instead of reimplementing the metrics in pandas.
- Compare the paid-basket results with an all-basket sensitivity check. Start with relative study-week cohorts; combine into four-week groups if weekly groups are too small to interpret. Compare cohorts at the same age and leave periods without full follow-up blank. Check whether the low volume at the start of the extract changes the interpretation.
- Keep coupon analysis optional. Only add it if the field definitions and group sizes support a useful comparison; use coupon discounts recorded on the first qualifying shopping day and compare households with equivalent follow-up.

**Review gate:** Check rules for same-day baskets, repeats exactly on the window boundary, and follow-up ending exactly at day 711. Spot-check household histories locally against query counts. Report denominators and compare the two eligibility rules before recommending which to use.

## 5. Data Visualization — complete

See the [dashboard review](dashboard.md) for the workbook, checks, and rerun steps.

- Build **one** dashboard in Excel or Looker Studio from aggregate query outputs. Show repeat rates and denominators, and include a cohort view only if group sizes support it.

**Review gate:** Reconcile displayed numbers with SQL, and verify that incomplete periods are not displayed as zero.

## 6. Interpret & Make Decision — complete

See the [local outputs](../README.md#local-outputs), [limitations](../README.md#limitations), [recommendations](../README.md#recommendations), and [local rerun steps](../README.md#reproduce-locally).

**Review gate:** Trace recommendations to the observed evidence, distinguish proposed actions from proven effects, and rerun the workflow from unchanged input. Confirm reuse terms before sharing any outputs; do not publish household identifiers or restricted data.

**Local verification:** A clean workspace with a fresh `.venv/` and only the validated source CSV in `data/` rebuilt the notebook outputs and workbook. The source SHA-256 still matched the validated snapshot, and both aggregate CSVs matched the earlier run byte for byte. Dataset validation, repeat analysis checks, and workbook reconciliation passed.

**Publication:** The original terms were reviewed, but [permission to share derived results](complete_journey_validation.md#reuse-and-publication) remains unconfirmed. The final findings and generated files stay local.
