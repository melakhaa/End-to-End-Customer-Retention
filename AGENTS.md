# AGENTS.md

## Project

**Grocery Repeat Purchase and Retention Analysis** is a data analyst portfolio project using dunnhumby’s *The Complete Journey*. It studies when households in a frequent-shopper panel return to one retailer, using distinct baskets and relative study days. The core outputs are 30-, 60-, and 90-day repeat rates and relative cohorts where supported.

## Structure

| Path | Purpose |
| --- | --- |
| `data/` | Ignored source CSV, generated outputs, and local findings |
| `docs/` | Dataset validation, analysis decisions, and rerun notes |
| `scripts/` | Validation and reconciliation checks |
| `notebooks/`, `sql/`, `dashboard/` | Basket cleaning, repeat metrics, and the Excel dashboard |

## Working rules

- Follow the [local rerun steps](README.md#reproduce-locally) from the project root. Use `.venv/bin/python` for scripts, package installs (`-m pip`), and the notebook kernel. Keep notebook cells runnable in order and commit notebooks without stored outputs.
- Leave the source CSV unchanged. Keep results in ignored `data/`; do not commit household identifiers or generated artifacts. Check [reuse and publication](docs/complete_journey_validation.md#reuse-and-publication) before sharing results.
- Keep repeat metrics in `sql/`, follow the [analysis rules](README.md#analysis-rules), and run the relevant checks before committing workflow changes.
- Keep commits focused and use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

See the [dataset validation report](docs/complete_journey_validation.md) and [implementation plan](docs/implementation_plan.md) for project decisions and verification.
