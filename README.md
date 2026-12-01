# Grocery Repeat Purchase and Retention Analysis

How soon do households shop again after their first observed purchase? This portfolio project uses dunnhumby’s *The Complete Journey* to study repeat purchases within a panel of frequent shoppers at one grocery retailer.

**Status:** All six steps are complete for local use. [Publication permission](docs/complete_journey_validation.md#reuse-and-publication) has not been confirmed.

## Local outputs

The analysis produces 30-, 60-, and 90-day repeat rates, with returned and eligible household counts, sensitivity checks for the basket rule and the start of the extract, and four-week cohorts. [Rebuild locally](#reproduce-locally) to inspect the aggregate CSVs and the [Excel dashboard](docs/dashboard.md).

## Dataset

Use only `data/transaction_data.csv` from the [Kaggle mirror, version 1](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey) of [dunnhumby’s original release](https://www.dunnhumby.com/source-files/). The file contains 2,595,732 item lines, 276,484 baskets, and 2,500 households across 711 study days. See the [validation report](docs/complete_journey_validation.md) for the field dictionary, checksum, quality checks, and reuse caveat.

## Analysis rules

- Count distinct qualifying baskets as shopping trips and link them by `household_key`. A paid basket has at least one item line with both positive quantity and positive sales. See the [basket cleaning checks](docs/basket_cleaning.md#checks) for the count reconciliation and unusual values.
- Start at the **first observed qualifying basket**, not household acquisition. For an N-day repeat rate, look for a qualifying basket on study days 1 through N after that first trip. Include only households with the full N days of follow-up. Day 711 is the observed cutoff, not independent proof of complete capture.
- Compare relative study-week or four-week cohorts at the same age, not calendar months. Report eligible household counts, leave incomplete cells blank, and check sensitivity to lower volume at the start of the extract.
- If the data supports a coupon comparison, use recorded coupon discounts on the first observed qualifying shopping day and compare groups with equivalent follow-up. Report uncertainty and confounders; redemption is not exposure, and association is not causation.

## Limitations

- This is a panel of frequent shoppers at one retailer, not a sample of all shoppers. The first observed trip is not an acquisition date. Purchases elsewhere are invisible, so a gap between observed visits is not proof of churn.
- Study weeks are relative, not calendar weeks. Follow-up assumes the extract captured trips through study day 711; that coverage was not independently verified. Sparse and incomplete cohort cells are blank, not zero.
- The data records discounts, not who was offered a coupon. No coupon effect was estimated.

## Recommendations

1. **Monitor 30-day repeat, with 60 and 90 days for context.** Show returned and eligible household counts at matching follow-up ages. Treat the rates as panel baselines, not new-customer targets.
2. **Test a reminder before rolling it out.** For a pilot, start from one qualifying trip per opted-in household. After day 30, randomly assign households with no paid return to one reminder or no reminder. Compare paid returns on days 31–60 across the assigned groups, report uncertainty, and track opt-outs.

## Reproduce locally

From the project root, confirm `sha256sum data/transaction_data.csv` matches the [validated snapshot](docs/complete_journey_validation.md#source-and-coverage). Close `data/retention_dashboard.xlsx` if it is open, then run:

```bash
python3 -m venv .venv  # Only if it doesn't already exist
.venv/bin/python -m pip install pandas ipykernel nbconvert openpyxl
.venv/bin/python scripts/validate_complete_journey.py
.venv/bin/python -m nbconvert --to notebook --execute --output-dir data notebooks/retention_analysis.ipynb
.venv/bin/python scripts/check_repeat_analysis.py
.venv/bin/python dashboard/build_dashboard.py
.venv/bin/python scripts/check_dashboard.py
```

Open `data/retention_dashboard.xlsx` locally. The source CSV, SQLite database, executed notebook, aggregate CSVs, and workbook stay in ignored `data/`. Verify the original reuse terms before publishing any derived artifacts.

## Roadmap

1. **Define the Problem — done.** Ask how soon households shop again.
2. **Data Collection — done.** Obtain and validate the Complete Journey transaction data.
3. **Data Cleaning — done.** [Build and verify the basket-level SQLite table](docs/basket_cleaning.md).
4. **Analyzing the Data — done.** [Calculate 30-, 60-, and 90-day repeat rates and compare relative cohorts](docs/repeat_analysis.md).
5. **Data Visualization — done.** [Build and verify the local Excel dashboard](docs/dashboard.md).
6. **Interpret & Make Decision — done.** [Summarize findings and propose next actions](#recommendations).

See the [implementation plan](docs/implementation_plan.md) for section deliverables and review gates. Follow the [workflow and Python conventions](docs/workflow.md) and [data and analysis conventions](docs/data_analysis.md). No warehouse, production ETL, or Docker is needed.
