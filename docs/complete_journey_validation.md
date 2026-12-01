# Step 2 Review — The Complete Journey

**Decision: accept with limits for local analysis.** The file supports measuring repeat grocery shopping by household, but not true household acquisition or calendar-month cohorts. See [reuse and publication](#reuse-and-publication) before sharing any data or derived artifacts.

## Source and coverage

- **Original source:** [dunnhumby — The Complete Journey](https://www.dunnhumby.com/source-files/), a panel of 2,500 frequent households with purchases at one retailer. This is not the 84.51° Complete Journey 2.0 release. Purchases elsewhere and the general shopper population are outside scope.
- **Downloaded copy:** [Kaggle mirror, version 1](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey), `data/transaction_data.csv` only. The mirror lists Open Database and Database Contents licenses. Raw files stay out of Git.
- **Snapshot SHA-256:** `3a685c0729cef664d634486189f774518b84f53cde7cbf701a5963238692b476`.
- **Observed period:** Study days 1–711, weeks 1–102, with baskets on every intervening day. No calendar anchor is present. The first seven days have 13–44 baskets per day, compared with 363–448 in the last seven. This difference does not establish missing data, but early cohort comparisons should check sensitivity to the start of the extract. Presence of transactions does not independently prove complete capture; use the file's bounds as the panel observation window and state that assumption.

## Reuse and publication

The Complete Journey download form links to [dunnhumby’s Terms and Conditions](https://www.dunnhumby.com/terms-and-conditions/). Section A.1 describes limited research, personal, or non-commercial use of unmodified site documents and graphics with the legal notice intact. It reserves rights not expressly granted and does not explicitly clear redistribution of this dataset or publication of derived results. The mirror’s license label does not resolve that uncertainty.

Keep the data and results local. Before sharing derived figures, a workbook, or screenshots, ask dunnhumby to confirm in writing which outputs may be shared and what conditions apply. Do not publish household identifiers.

## Field dictionary

| Field | Type and meaning |
| --- | --- |
| `household_key` | Integer household identifier; stable across baskets in the panel |
| `BASKET_ID` | Integer shopping basket identifier; repeats across item rows and is the candidate basket-level key |
| `DAY` | Integer study day, relative rather than a calendar date |
| `PRODUCT_ID` | Integer product identifier; with `BASKET_ID`, unique at observed item-row grain |
| `QUANTITY` | Integer item quantity; product units or scales are not confirmed |
| `SALES_VALUE` | Decimal recorded sales amount per line; confirm amount and discount semantics before using as revenue |
| `STORE_ID` | Integer store identifier; no store lookup was downloaded |
| `RETAIL_DISC` | Decimal recorded retail discount; contains both negative and positive values |
| `TRANS_TIME` | Integer time of day in HHMM, to the minute; leading zeroes are implicit, timezone unspecified |
| `WEEK_NO` | Integer study week, not an anchored calendar week |
| `COUPON_DISC` | Decimal recorded coupon discount |
| `COUPON_MATCH_DISC` | Decimal recorded coupon match discount |

## Measured checks

| Check | Result |
| --- | --- |
| Shape and completeness | 2,595,732 item rows, 12 columns. No malformed row widths, blank cells, failed numeric parses, or invalid HHMM values. |
| Keys and duplicates | 276,484 distinct baskets and 2,500 households. No exact duplicate rows or repeated basket/product pairs. Each basket maps to one household, day, store, transaction time, and study week. No lookups joined. |
| Purchase eligibility | 14,466 lines have zero quantity, 18,850 have zero sales; there are no negative quantities or sales values. A provisional paid-basket rule (at least one line with both positive quantity and positive sales) retains 275,539 baskets and excludes 945. This is for feasibility only; review zero-value baskets and check sensitivity before adopting the rule. |
| Extremes and discount signals | Maximum recorded quantity is 89,638, so check units before interpreting volume. 36,422 item rows have a nonzero coupon or coupon-match amount. That's evidence of a recorded signal, not proof of campaign exposure. |
| Household histories | Under the provisional paid-basket rule, 2,497 of 2,500 households have purchases on at least two different days. Median baskets per household: 78. Median gap to the next observed shopping day among households with one: 7 days. These are profile checks, not final retention KPIs. |
| Tied timestamps | 708 households have at least one pair of distinct baskets with the same study day and minute. Prefer a later study day for the repeat outcome unless we explicitly define same-day ordering. Don't infer chronology from basket ID. |
| Follow-up feasibility | Assuming capture through day 711, 2,500, 2,499, and 2,499 households have their first observed paid basket at least 30, 60, and 90 days before the end, respectively. These are potential denominators, not repeat counts. |

## Analysis implications

- **Core question:** Within this frequent-shopper panel, how soon do households return after their first observed paid basket? Report 30-, 60-, and 90-day repeat rates with explicit follow-up.
- **Cohorts:** Use relative study-week or four-week groups, not calendar months. Inspect group sizes before committing to a heatmap; the first observed basket is not household acquisition.
- **Optional:** Compare households with and without a recorded coupon discount on their first observed shopping day, only if group sizes and data definitions support it. This tests an association, not coupon effectiveness.

## Rerun

From the project root, using the existing `.venv/` and only Python's standard library:

```bash
.venv/bin/python scripts/validate_complete_journey.py
sha256sum data/transaction_data.csv
tail -n +2 data/transaction_data.csv | LC_ALL=C sort -S 128M | uniq -d | wc -l
```

The final command counts groups of identical physical data lines (zero in this snapshot). No source data was changed, and no cleaned basket table or dashboard was produced.
