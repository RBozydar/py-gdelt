# Installation

## Requirements

- Python 3.11 or higher
- pip (Python package manager)

## Basic Installation

Install `gdelt-py` using pip:

```bash
pip install gdelt-py
```

This installs the core library with support for:
- Events and GKG endpoints, plus raw Mentions files
- NGrams endpoint
- All REST APIs (DOC, GEO, Context, TV, TVAI)
- Lookup tables

## Optional Dependencies

### BigQuery Support

For BigQuery data access and automatic fallback:

```bash
pip install 'gdelt-py[bigquery]'
```

This adds:
- `google-cloud-bigquery>=3.0`
- Ability to query GDELT BigQuery datasets
- Automatic fallback when file sources fail

### Pandas Integration

For data analysis and manipulation:

```bash
pip install 'gdelt-py[pandas]'
```

This adds:
- `pandas>=2.0`
- DataFrame conversion utilities
- Easier data manipulation

### Parquet export

Install PyArrow support to convert downloaded Events, GKG and Mentions data into typed Parquet files.

```bash
pip install 'gdelt-py[parquet]'
```

### Combined installation

Install the client with its data analysis and MCP extras.

```bash
pip install 'gdelt-py[bigquery,pandas,mcp,fuzzy,parquet]'
```

## Development Installation

For contributing to py-gdelt:

```bash
# Clone the repository
git clone https://github.com/RBozydar/py-gdelt.git
cd py-gdelt

# Install development dependencies
uv sync --all-extras

# Install pre-commit hooks
uv run pre-commit install --install-hooks
```

Development dependencies include:
- pytest for testing
- pytest-asyncio for async tests
- pytest-cov for coverage
- pytest-timeout for test timeouts
- mypy for type checking
- ruff for linting
- respx for HTTP mocking

## Verification

Verify your installation:

```python
import py_gdelt

print(py_gdelt.__version__)

from py_gdelt import GDELTClient

print("Installation successful!")
```

## Upgrading

Upgrade to the latest version:

```bash
pip install --upgrade gdelt-py
```

## Uninstallation

Remove `gdelt-py`:

```bash
pip uninstall gdelt-py
```

## Next Steps

- [Quick Start Guide](quickstart.md)
- [Configuration](configuration.md)
- [Examples](../examples/index.md)
