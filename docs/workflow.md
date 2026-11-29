# Workflow and Python Conventions

- Work one [roadmap](../README.md#roadmap) section at a time. At each checkpoint, explain what changed, why, how to rerun it, what the checks found, and any limitations. Wait for review before starting the next section.
- Create the local environment with `python3 -m venv .venv` if it does not exist. Run Python with `.venv/bin/python`, install dependencies with `.venv/bin/python -m pip`, and use the same interpreter for the notebook kernel. Do not install or upgrade project packages globally.
- Use English for code, comments, and documentation. Run commands from the project root and keep notebook sections runnable in order.

## Commits

- Make each commit atomic: the smallest complete change that does one thing and can be described in one concise sentence. Keep the diff and the context needed to review it as small as possible; split independent changes, not pieces that only work together.
- Do not mix unrelated concerns, such as formatting and logic changes. Include the tests or documentation needed for the change, and run the relevant checks so each commit leaves the project working on its own.
- Use [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) for commit messages: `type(scope): description`, with an optional scope. Example: `docs: document commit conventions`.
