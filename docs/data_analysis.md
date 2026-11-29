# Data and Analysis Conventions

- Leave the source CSV unchanged. Keep raw data and local exports in ignored `data/`; do not commit household identifiers or restricted outputs. Check reuse terms before publishing extracts, notebooks with stored outputs, workbooks, or dashboards.
- Name the unit and time axis explicitly: one raw row is an item line, one shopping trip is a basket, the repeat metric counts households, and the time axis is relative study days.
- Follow the [analysis rules](../README.md#analysis-rules) and keep one source of truth for core metrics. Reconcile item and basket counts, check window boundaries and follow-up eligibility, report denominators, and keep incomplete cohort cells blank rather than zero.
