# Grocery Repeat Purchase and Retention Analysis

How soon do households shop again after their first observed purchase? This portfolio project uses dunnhumby’s *The Complete Journey* to study repeat purchases within a panel of frequent shoppers at one grocery retailer.

**Status:** SQL repeat-rate and cohort analysis is ready for review. No dashboard yet.

## Dataset

Use only `data/transaction_data.csv` from the [Kaggle mirror, version 1](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey) of [dunnhumby’s original release](https://www.dunnhumby.com/source-files/). The file contains 2,595,732 item lines, 276,484 baskets, and 2,500 households across 711 study days. See the [validation report](docs/complete_journey_validation.md) for the field dictionary, checksum, quality checks, and reuse caveat.

From the project root, rerun the Python checks with the standard library:

```bash
python3 -m venv .venv  # Only if it doesn't already exist
.venv/bin/python scripts/validate_complete_journey.py
```

## Analysis rules

- Count distinct qualifying baskets as shopping trips and link them by `household_key`. Before reporting metrics, reconcile item and basket counts, review unusual quantities and zero-value baskets, and test sensitivity to the provisional rule of at least one line with positive quantity and positive sales.
- Start at the **first observed qualifying basket**, not household acquisition. For an N-day repeat rate, look for a qualifying basket on study days 1 through N after that first trip. Include only households with the full N days of follow-up. Day 711 is the observed cutoff, not independent proof of complete capture.
- Compare relative study-week or four-week cohorts at the same age, not calendar months. Report eligible household counts, leave incomplete cells blank, and check sensitivity to lower volume at the start of the extract.
- If the data supports a coupon comparison, use recorded coupon discounts on the first observed qualifying shopping day and compare groups with equivalent follow-up. Report uncertainty and confounders; redemption is not exposure, and association is not causation.

## Roadmap

1. **Define the Problem — done.** Ask how soon households shop again.
2. **Data Collection — done.** Obtain and validate the Complete Journey transaction data.
3. **Data Cleaning — done.** [Build and verify the basket-level SQLite table](docs/basket_cleaning.md).
4. **Analyzing the Data — ready for review.** [Calculate 30-, 60-, and 90-day repeat rates and compare relative cohorts](docs/repeat_analysis.md).
5. **Data Visualization.** Build one dashboard in Excel or Looker Studio and reconcile it with SQL.
6. **Interpret & Make Decision.** Document findings, limitations, and evidence-backed next actions.

See the [implementation plan](docs/implementation_plan.md) for section deliverables and review gates. Follow the [workflow and Python conventions](docs/workflow.md) and [data and analysis conventions](docs/data_analysis.md). No warehouse, production ETL, or Docker is needed. Keep the source file out of Git and verify original reuse terms before publishing derived artifacts.
