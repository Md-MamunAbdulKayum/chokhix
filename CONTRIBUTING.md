# Contributing to Chokhix

Thanks for your interest in improving Chokhix. This project is in early
development, so contributions, issues, and ideas are all welcome.

## Ground rules

- Keep pull requests small and focused on a single change.
- Add or update tests for any behavior change.
- Never commit secrets. Use `.env` (git-ignored) for local configuration.
- Never log or persist credential values. Redaction is a core safety property.

## Development setup

See [`docs/development/README.md`](docs/development/README.md) for the full
contributor setup. In short:

```bash
cd services/api
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
ruff check .
```

## Commit and PR conventions

- Write clear, imperative commit messages ("Add bearer provider", not "added").
- Describe the change and how you tested it in the PR description.
- Ensure `ruff check` and the test suite pass before requesting review.

## Architecture decisions

Significant decisions are recorded as ADRs in [`docs/decisions/`](docs/decisions/).
If you propose a change that affects the architecture, add a new ADR using the
[template](docs/decisions/ADR-000-template.md).

## Code of conduct

By participating you agree to abide by the
[Code of Conduct](CODE_OF_CONDUCT.md).
