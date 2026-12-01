# Step 4 Review — Household Repeat Rates

The [analysis notebook](../notebooks/retention_analysis.ipynb) runs the [SQL queries](../sql/). They collapse qualifying baskets on the same study day, then find each household’s first qualifying day and earliest later day. A return exactly N days later counts. A household is eligible only if its first day plus N is at or before day 711, even if it returned before then.

## Findings and checks

- **Basket rule:** Both rules had 2,500 eligible households at 30 days and 2,499 at 60 and 90 days. The rates differed by at most 0.08 percentage points. Use paid baskets for the headline to count trips with a recorded positive-quantity, positive-sales line; keep all baskets as a sensitivity check.
- **Start of the extract:** Ignoring study days 1–7 before finding each first visit changed overall rates by at most about 0.12 percentage points. The paid weeks 1–4 cohort was more sensitive: its 30-day rate moved from 81.88% (447 eligible) to 83.29% (413 eligible). The groups differ after re-anchoring, so don't interpret small differences between early cohorts as a trend.
- **Cohort size:** 13 of 30 paid weekly entry cohorts had fewer than 30 households. Four-week groups leave five reportable paid cohorts (223–681 households each). Compare at the same 30-, 60-, or 90-day age. The 30-household floor is descriptive, not a significance test; rates and returning counts stay blank for sparse groups or if any member lacks full follow-up.
- **Verification:** Synthetic cases passed for same-day baskets, returns exactly on all three window boundaries, cutoff day 711, and blank incomplete cohorts. Seven local histories matched the SQL, and cohort denominators reconciled to the overall denominators at both widths.

These rates describe this frequent-shopper panel at one retailer, not new-customer acquisition or visits elsewhere. Day 711 is an observed cutoff, not independently verified capture. Coupon analysis was not run.

## Rerun

Use the [cleaning setup](basket_cleaning.md#rerun), then from the project root:

```bash
.venv/bin/python -m nbconvert --to notebook --execute --output-dir data notebooks/retention_analysis.ipynb
.venv/bin/python scripts/check_repeat_analysis.py
```

The notebook writes two aggregate CSVs under ignored `data/`. Rates are fractions from 0 to 1.

- `repeat_rates.csv`: counts and rates for both basket rules. Use `start_day=1` for the full extract and `start_day=8` only for the start-of-extract sensitivity check.
- `repeat_cohorts.csv`: four-week groups from the full extract, with cohort sizes, eligible denominators, and `cohort_status`. Display rates only for `reportable` cells; do not replace blanks with zero.

Confirm reuse terms before publishing derived artifacts. No household identifiers are exported by the analysis.
