# Step 3 Review — Basket Cleaning

[The notebook](../notebooks/retention_analysis.ipynb) builds `data/retention.sqlite` from the validated transaction CSV. It keeps one row per basket so the next step can compare paid-only and all-basket results without rereading the item lines.

The `baskets` table has `basket_id` (64-bit integer primary key), `household_key`, `study_day`, `study_week`, `item_line_count`, and `is_paid` (0 or 1). A basket is flagged only if at least one item line has **both** positive quantity and positive sales.

## Checks

- **Counts and keys:** 276,484 unique baskets across 2,500 households. Each basket maps to one household, study day, and study week. Item-line counts sum to all 2,595,732 source rows.
- **Eligibility:** 275,539 baskets were flagged. Of the 945 unflagged baskets, 592 have neither positive quantity nor positive sales, 350 have positive quantity but no positive sales, and 3 have positive sales but no positive quantity. These baskets remain in the table. The zero values alone do not explain why the lines were recorded that way.
- **Quantities:** The median is 1, the 99th percentile is 10, and the maximum is 89,638. There are 14,466 zero-quantity lines and 23,101 lines above 1,000. Units are unconfirmed, so quantity is used only for the positive-value check; no values were capped and no lines were dropped.
- **Rerun:** Two notebook runs produced the same SQLite counts and no duplicate keys. The source CSV still matches the [validated checksum](complete_journey_validation.md#source-and-coverage).

## Rerun

From the project root with the local [`.venv/`](../README.md#reproduce-locally):

```bash
.venv/bin/python -m pip install pandas ipykernel nbconvert
.venv/bin/python -m nbconvert --to notebook --execute --output-dir data notebooks/retention_analysis.ipynb
```

The command writes the executed notebook under ignored `data/`, rebuilds the `baskets` table, and runs the [Step 4 analysis](repeat_analysis.md). To run only cleaning interactively, select the `.venv/` kernel and run the cells through **Save the basket table**.

Step 4 uses the provisional paid flag and compares repeat rates with the all-basket definition.
