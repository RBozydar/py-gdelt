# Contributing

Contributions to py-gdelt are welcome!

## Development Setup

```bash
# Clone repository
git clone https://github.com/RBozydar/py-gdelt.git
cd py-gdelt

# Install development dependencies
uv sync --all-extras

# Install pre-commit hooks
uv run pre-commit install --install-hooks
```

## Running Tests

```bash
# All CI checks (lint + typecheck + coverage)
make ci

# Live integration tests (can incur BigQuery charges if configured)
make integration
```

### Validate BigQuery SQL

Use a [BigQuery dry run](https://cloud.google.com/bigquery/docs/running-queries#dry-run)
to check the default columns and filter parameters for Events, GKG and Mentions
against the public GDELT tables. BigQuery validates the SQL and estimates bytes
scanned without charging for query execution.

With Application Default Credentials configured, run the following command.
Replace `your-project-id` with a project where you can create BigQuery jobs.

```bash
GDELT_BIGQUERY_PROJECT=your-project-id make integration-bigquery-dry-run
```

For local development, sign in with `gcloud auth application-default login`
if your credentials are missing or expired. The dry run does not fetch rows.
To test returned data, `make integration-bigquery` runs the full module and
can incur charges. A SQL `LIMIT` restricts the rows returned and can still
allow a full table scan.

## Code Quality

```bash
# Linting
make lint

# Type checking
make typecheck

# Format code
make fmt

# Docstring coverage
make doc-coverage
```

## Guidelines

- Follow PEP 8 style guide
- Add type hints to all functions
- Write tests for new features
- Update documentation
- Use meaningful commit messages

## Pull Requests

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Update documentation
6. Run quality checks
7. Submit pull request

## Reporting Issues

Use GitHub issues for:
- Bug reports
- Feature requests
- Documentation improvements

Include:
- Python version
- py-gdelt version
- Minimal reproduction code
- Expected vs actual behavior

## License

By contributing, you agree your contributions will be licensed under the MIT License.
