# AGENTS.md

## Project

**Grocery Repeat Purchase and Retention Analysis** is a data analyst portfolio project using dunnhumby’s *The Complete Journey*. It studies when households in a frequent-shopper panel return to one retailer, using distinct baskets and relative study days. The core outputs are 30-, 60-, and 90-day repeat rates and relative cohorts where supported.

## Structure

| Path | Purpose |
| --- | --- |
| `data/` | Local, ignored transaction input and generated data |
| `docs/` | Project conventions and dataset validation |
| `scripts/` | Reproducible dataset checks |
| `notebooks/`, `sql/`, `dashboard/` | Planned cleaning and exploration, metric queries, and one dashboard |

## Start here

- [Workflow and Python conventions](docs/workflow.md): review checkpoints, `.venv/`, and notebooks.
- [Data and analysis conventions](docs/data_analysis.md): data handling, metric definitions, and checks.
- [Dataset validation](docs/complete_journey_validation.md): source, field dictionary, known limits, and rerun steps.
- [Implementation plan](docs/implementation_plan.md): outputs, verification, and review gates.
- [README](README.md): project scope, analysis rules, and roadmap.
