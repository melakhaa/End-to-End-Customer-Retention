# Step 5 Review — Excel Dashboard

Open `data/retention_dashboard.xlsx` locally. The **Dashboard** sheet shows paid-basket repeat rates and returned and eligible household counts at 30, 60, and 90 days. It also shows four-week cohorts by first qualifying study week. The cohort size is the denominator for every visible rate. Blank cells are sparse or lack full follow-up; they are not zero. Shading groups rates into bands, not performance targets.

The workbook uses only the aggregate CSVs from the [Step 4 analysis](repeat_analysis.md). It contains no household-level data and does not recompute any metrics.

## Rerun

Regenerate the CSVs using the [Step 4 rerun instructions](repeat_analysis.md#rerun), then run from the project root:

```bash
.venv/bin/python -m pip install openpyxl
.venv/bin/python dashboard/build_dashboard.py
.venv/bin/python scripts/check_dashboard.py
```

Close the workbook before rebuilding it. The check compares the workbook's displayed values directly to the SQL: all three headline rates and their household counts, all 15 reportable cohort rates and their denominators, and 19 sparse and 2 incomplete cells that must be blank.

The workbook was previewed as a single page in LibreOffice; desktop Excel was not tested. Keep the workbook under ignored `data/` and confirm reuse terms before sharing it.
