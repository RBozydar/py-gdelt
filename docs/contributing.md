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

# Unit and integration tests
make test
make integration

# Integration tests (requires live API access)
uv run pytest tests/integration/ -m integration
```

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
