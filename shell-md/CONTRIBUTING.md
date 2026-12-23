# Contributing to Shell-Md

1. Create a virtual environment and install `python -m pip install -e '.[dev]'`.
2. Run tests with `pytest`.
3. Run linting with `ruff check .`.
4. Add regression tests for every Markdown or RTL rendering fix.

For RTL changes, include the original logical text and the expected visual output in the
pull request description. Never reverse or mutate the source Markdown file itself.
