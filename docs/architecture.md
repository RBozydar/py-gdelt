# Architecture

This page describes the high-level architecture of gdelt-py and how it manages multiple data sources.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        GDELTClient                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌───────────┐ │
│  │   doc   │ │   geo   │ │ context │ │   tv    │ │   tv_ai   │ │
│  │  (API)  │ │  (API)  │ │  (API)  │ │  (API)  │ │   (API)   │ │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └───────────┘ │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌───────────┐ │
│  │ events  │ │mentions │ │   gkg   │ │ ngrams  │ │  lookups  │ │
│  │ (Both)  │ │  (BQ)   │ │ (Both)  │ │ (Files) │ │ (Bundled) │ │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └───────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  REST APIs    │    │   BigQuery    │    │  Raw Files    │
│  (Real-time)  │    │  (Fallback/   │    │   (HTTP)      │
│               │    │   Historical) │    │               │
└───────────────┘    └───────────────┘    └───────────────┘
```

### Endpoint Types

The client creates endpoints on first access. Each endpoint uses the sources listed below.

| Endpoint | Data source |
| --- | --- |
| `doc`, `geo`, `context`, `tv`, `tv_ai` | Each uses its own REST API. See [current availability](user-guide/rest-apis.md). |
| `events`, `gkg` | Raw files by default, with optional BigQuery access |
| `mentions` | BigQuery for event lookups. Use `FileSource` for bulk files. |
| `ngrams` | Raw files |
| `lookups` | Bundled reference data |

## Client lifetime

Use `async with GDELTClient()` in an application that already has an event loop. In a synchronous program, `with GDELTClient()` owns a single loop for that session. Calls such as `query_sync()`, `stream_sync()` and `trend_sync()` borrow it, so pooled connections stay on the loop that opened them. Separate clients own separate loops.

Use an iterator inside its client session. If you stop early and keep a reference to the iterator, close it explicitly to release resources promptly.

```python
from contextlib import closing
from datetime import date
from py_gdelt import GDELTClient
from py_gdelt.filters import DateRange, EventFilter

events = EventFilter(date_range=DateRange(start=date(2024, 1, 1)))
with GDELTClient() as client:
    with closing(client.events.stream_sync(events)) as rows:
        first = next(rows, None)
    sample = client.events.query_sync(events, limit=10)
```

On exit, the client closes its own transport and discards cached endpoints. A caller-supplied HTTP client remains the caller's responsibility. A standalone endpoint without a client session uses a temporary loop for each synchronous operation.

## Events and GKG source selection

File queries use an inclusive range of UTC publication dates. Request BigQuery explicitly with `use_bigquery=True`. A long date range alone never selects BigQuery.

```python
# Use files first. The endpoint stops after ten matches.
events = await client.events.query(event_filter, limit=10)

# Select columns in BigQuery. The result contains dictionaries.
rows = await client.events.query(
    event_filter,
    use_bigquery=True,
    columns=["GLOBALEVENTID", "EventCode"],
    limit=10,
)
```

When a file request fails before the file source yields a row, the fetcher can retry through a configured BigQuery project. BigQuery charges may apply. After the first row, the default policy raises the error so the client never replays a partially consumed stream. To restrict queries to files, set `fallback_to_bigquery=False` and leave `use_bigquery` at its default.

### Configuration

Control fallback behavior via settings:

```python
from py_gdelt import GDELTClient, GDELTSettings

settings = GDELTSettings(
    fallback_to_bigquery=True,  # Enable automatic fallback
    bigquery_project="my-gcp-project",  # Required for BigQuery
)

async with GDELTClient(settings=settings) as client:
    events = await client.events.query(event_filter, limit=10)
```

## Analytics Layer

The analytics layer pushes computation from Python to BigQuery SQL, enabling aggregation over millions of rows without downloading raw data.

```
┌─────────────────────────────────────────────────┐
│                  EventsEndpoint                  │
│                                                  │
│  Layer 1: Analytics    time_series(), trend(),   │
│           (SQL)        compare(), extremes()     │
│  Layer 2: Aggregation  aggregate(filter,         │
│           (SQL)        group_by, aggregations)   │
│  Layer 3: Raw Data     stream(filter)            │
│           (Rows)       query(filter)             │
└─────────────────────────────────────────────────┘
```

Analytics methods are implemented as **mixins** (`EventsAnalyticsMixin`, `GKGAnalyticsMixin`) composed into the endpoint classes. Each method:

1. Validates parameters against column allowlists
2. Calls a SQL builder function to generate parameterized SQL
3. Executes via `BigQuerySource._execute_query_batch()`
4. Wraps results in typed Pydantic models

## Data Flow

### Query Execution

1. User creates a filter object (e.g., `EventFilter`)
2. User calls endpoint method (e.g., `client.events.query(filter)`)
3. The fetcher selects files or BigQuery using the options above.
4. The source adapter fetches and parses data.
5. The endpoint returns a `FetchResult` containing typed records or projected dictionaries.

### Streaming

For large result sets, use streaming to process records without loading everything into memory:

```python
async with GDELTClient() as client:
    async for event in client.events.stream(filter):
        process(event)  # Memory efficient
```
