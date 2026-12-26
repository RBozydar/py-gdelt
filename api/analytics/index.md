# Analytics API

SQL-level analytics that push computation to BigQuery for time-series analysis, trend detection, comparison pivots, and approximate aggregations.

Requires BigQuery

All analytics methods require BigQuery credentials and can incur query charges. See [Configuration](https://rbozydar.github.io/py-gdelt/getting-started/configuration/index.md) for setup.

## Domain Types

### TimeGranularity

### `TimeGranularity`

Bases: `StrEnum`

Time bucketing granularity for time-series queries.

Source code in `src/py_gdelt/analytics/types.py`

```
class TimeGranularity(StrEnum):
    """Time bucketing granularity for time-series queries."""

    DAY = "DAY"
    WEEK = "WEEK"
    MONTH = "MONTH"
    QUARTER = "QUARTER"
    YEAR = "YEAR"
```

### EventMetric

### `EventMetric`

Bases: `StrEnum`

Pre-defined metrics for Events table analytics.

Source code in `src/py_gdelt/analytics/types.py`

```
class EventMetric(StrEnum):
    """Pre-defined metrics for Events table analytics."""

    COUNT = "count"
    AVG_GOLDSTEIN = "avg_goldstein"
    AVG_TONE = "avg_tone"
    AVG_NUM_MENTIONS = "avg_num_mentions"
    AVG_NUM_SOURCES = "avg_num_sources"
    AVG_NUM_ARTICLES = "avg_num_articles"
    STDDEV_GOLDSTEIN = "stddev_goldstein"
```

## Result Models

### TimeSeriesResult

### `TimeSeriesResult`

Bases: `BaseModel`

Result of a time-series analytics query.

Attributes:

| Name                    | Type                   | Description                                                                                                                          |
| ----------------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `buckets`               | `list[dict[str, Any]]` | Time buckets with metric values. Keys: "bucket" (ISO date), one key per metric, optional "{metric}\_ma{window}" for moving averages. |
| `granularity`           | `str`                  | Time bucketing granularity used.                                                                                                     |
| `metrics`               | `list[str]`            | Metric names included in each bucket.                                                                                                |
| `moving_average_window` | \`int                  | None\`                                                                                                                               |
| `meta`                  | \`QueryMetadata        | None\`                                                                                                                               |
| `sql`                   | \`str                  | None\`                                                                                                                               |

Source code in `src/py_gdelt/analytics/results.py`

```
class TimeSeriesResult(BaseModel):
    """Result of a time-series analytics query.

    Attributes:
        buckets: Time buckets with metric values. Keys: ``"bucket"`` (ISO date),
            one key per metric, optional ``"{metric}_ma{window}"`` for moving averages.
        granularity: Time bucketing granularity used.
        metrics: Metric names included in each bucket.
        moving_average_window: Window size if moving averages were computed.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    buckets: list[dict[str, Any]]
    granularity: str
    metrics: list[str]
    moving_average_window: int | None = None
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return (
            f"{len(self.buckets)} buckets ({self.granularity}), metrics: {', '.join(self.metrics)}"
        )

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return (
        f"{len(self.buckets)} buckets ({self.granularity}), metrics: {', '.join(self.metrics)}"
    )
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

### ExtremeEventsResult

### `ExtremeEventsResult`

Bases: `BaseModel`

Result of an extremes analytics query.

Attributes:

| Name                 | Type                   | Description                               |
| -------------------- | ---------------------- | ----------------------------------------- |
| `most_negative`      | `list[dict[str, Any]]` | Event rows with lowest criterion values.  |
| `most_positive`      | `list[dict[str, Any]]` | Event rows with highest criterion values. |
| `criterion`          | `str`                  | Column used to rank events.               |
| `requested_negative` | `int`                  | Number of negative extremes requested.    |
| `requested_positive` | `int`                  | Number of positive extremes requested.    |
| `meta`               | \`QueryMetadata        | None\`                                    |
| `sql`                | \`str                  | None\`                                    |

Source code in `src/py_gdelt/analytics/results.py`

```
class ExtremeEventsResult(BaseModel):
    """Result of an extremes analytics query.

    Attributes:
        most_negative: Event rows with lowest criterion values.
        most_positive: Event rows with highest criterion values.
        criterion: Column used to rank events.
        requested_negative: Number of negative extremes requested.
        requested_positive: Number of positive extremes requested.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    most_negative: list[dict[str, Any]]
    most_positive: list[dict[str, Any]]
    criterion: str
    requested_negative: int
    requested_positive: int
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return (
            f"{len(self.most_negative)} negative, "
            f"{len(self.most_positive)} positive extremes by {self.criterion}"
        )

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return (
        f"{len(self.most_negative)} negative, "
        f"{len(self.most_positive)} positive extremes by {self.criterion}"
    )
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

### ComparisonResult

### `ComparisonResult`

Bases: `BaseModel`

Result of a comparison analytics query.

Attributes:

| Name          | Type                   | Description                                       |
| ------------- | ---------------------- | ------------------------------------------------- |
| `rows`        | `list[dict[str, Any]]` | Time buckets with per-value metric columns.       |
| `compare_by`  | `str`                  | Column used to compare (e.g., Actor1CountryCode). |
| `values`      | `list[str]`            | Values being compared.                            |
| `metric`      | `str`                  | Metric computed for each value.                   |
| `granularity` | `str`                  | Time bucketing granularity used.                  |
| `meta`        | \`QueryMetadata        | None\`                                            |
| `sql`         | \`str                  | None\`                                            |

Source code in `src/py_gdelt/analytics/results.py`

```
class ComparisonResult(BaseModel):
    """Result of a comparison analytics query.

    Attributes:
        rows: Time buckets with per-value metric columns.
        compare_by: Column used to compare (e.g., Actor1CountryCode).
        values: Values being compared.
        metric: Metric computed for each value.
        granularity: Time bucketing granularity used.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    rows: list[dict[str, Any]]
    compare_by: str
    values: list[str]
    metric: str
    granularity: str
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return (
            f"Comparing {', '.join(self.values)} by {self.compare_by} "
            f"({len(self.rows)} buckets, {self.metric})"
        )

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return (
        f"Comparing {', '.join(self.values)} by {self.compare_by} "
        f"({len(self.rows)} buckets, {self.metric})"
    )
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

### TrendResult

### `TrendResult`

Bases: `BaseModel`

Result of a trend detection analytics query.

Attributes:

| Name          | Type            | Description                                                  |
| ------------- | --------------- | ------------------------------------------------------------ |
| `slope`       | `float`         | Linear regression slope (metric units per time unit).        |
| `r_squared`   | `float`         | Coefficient of determination (0-1).                          |
| `direction`   | `str`           | Trend direction: "escalating", "de-escalating", or "stable". |
| `p_value`     | \`float         | None\`                                                       |
| `data_points` | `int`           | Number of time buckets used for regression.                  |
| `metric`      | `str`           | Metric analyzed.                                             |
| `granularity` | `str`           | Time bucketing granularity used.                             |
| `meta`        | \`QueryMetadata | None\`                                                       |
| `sql`         | \`str           | None\`                                                       |

Source code in `src/py_gdelt/analytics/results.py`

```
class TrendResult(BaseModel):
    """Result of a trend detection analytics query.

    Attributes:
        slope: Linear regression slope (metric units per time unit).
        r_squared: Coefficient of determination (0-1).
        direction: Trend direction: ``"escalating"``, ``"de-escalating"``, or ``"stable"``.
        p_value: Approximate p-value, or None if insufficient data.
        data_points: Number of time buckets used for regression.
        metric: Metric analyzed.
        granularity: Time bucketing granularity used.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    slope: float
    r_squared: float
    direction: str
    p_value: float | None = None
    data_points: int = 0
    metric: str = ""
    granularity: str = ""
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return (
            f"{self.direction} (slope={self.slope:.4f}, "
            f"R\u00b2={self.r_squared:.3f}, n={self.data_points})"
        )

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return (
        f"{self.direction} (slope={self.slope:.4f}, "
        f"R\u00b2={self.r_squared:.3f}, n={self.data_points})"
    )
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

### DyadResult

### `DyadResult`

Bases: `BaseModel`

Result of a dyadic (actor pair) analytics query.

Attributes:

| Name          | Type                   | Description                                           |
| ------------- | ---------------------- | ----------------------------------------------------- |
| `a_to_b`      | `list[dict[str, Any]]` | Time-series buckets for Actor1=a, Actor2=b direction. |
| `b_to_a`      | `list[dict[str, Any]]` | Time-series buckets for Actor1=b, Actor2=a direction. |
| `actor_a`     | `str`                  | First actor code.                                     |
| `actor_b`     | `str`                  | Second actor code.                                    |
| `granularity` | `str`                  | Time bucketing granularity used.                      |
| `metrics`     | `list[str]`            | Metric names included in each bucket.                 |
| `meta`        | \`QueryMetadata        | None\`                                                |
| `sql`         | \`str                  | None\`                                                |

Source code in `src/py_gdelt/analytics/results.py`

```
class DyadResult(BaseModel):
    """Result of a dyadic (actor pair) analytics query.

    Attributes:
        a_to_b: Time-series buckets for Actor1=a, Actor2=b direction.
        b_to_a: Time-series buckets for Actor1=b, Actor2=a direction.
        actor_a: First actor code.
        actor_b: Second actor code.
        granularity: Time bucketing granularity used.
        metrics: Metric names included in each bucket.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    a_to_b: list[dict[str, Any]]
    b_to_a: list[dict[str, Any]]
    actor_a: str
    actor_b: str
    granularity: str
    metrics: list[str]
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return (
            f"{self.actor_a}\u2192{self.actor_b}: {len(self.a_to_b)} buckets, "
            f"{self.actor_b}\u2192{self.actor_a}: {len(self.b_to_a)} buckets"
        )

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return (
        f"{self.actor_a}\u2192{self.actor_b}: {len(self.a_to_b)} buckets, "
        f"{self.actor_b}\u2192{self.actor_a}: {len(self.b_to_a)} buckets"
    )
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

### PartitionedTopNResult

### `PartitionedTopNResult`

Bases: `BaseModel`

Result of a top-N per group analytics query.

Attributes:

| Name           | Type                              | Description                                          |
| -------------- | --------------------------------- | ---------------------------------------------------- |
| `groups`       | `dict[str, list[dict[str, Any]]]` | Mapping from group key to top-N rows for that group. |
| `partition_by` | `str`                             | Column used to partition groups.                     |
| `order_by`     | `str`                             | Column used to rank within each group.               |
| `n`            | `int`                             | Maximum items per group.                             |
| `ascending`    | `bool`                            | Whether ranking is ascending.                        |
| `meta`         | \`QueryMetadata                   | None\`                                               |
| `sql`          | \`str                             | None\`                                               |

Source code in `src/py_gdelt/analytics/results.py`

```
class PartitionedTopNResult(BaseModel):
    """Result of a top-N per group analytics query.

    Attributes:
        groups: Mapping from group key to top-N rows for that group.
        partition_by: Column used to partition groups.
        order_by: Column used to rank within each group.
        n: Maximum items per group.
        ascending: Whether ranking is ascending.
        meta: Query metadata from BigQuery.
        sql: Generated SQL for debugging.
    """

    groups: dict[str, list[dict[str, Any]]]
    partition_by: str
    order_by: str
    n: int
    ascending: bool = False
    meta: QueryMetadata | None = None
    sql: str | None = None

    def to_compact(self) -> str:
        """Return a brief one-line summary suitable for LLM consumption.

        Returns:
            str: Compact summary string.
        """
        return f"{len(self.groups)} groups, top {self.n} by {self.order_by} per {self.partition_by}"

    def __str__(self) -> str:
        """Return compact string representation.

        Returns:
            str: Compact summary string.
        """
        return self.to_compact()
```

#### `to_compact()`

Return a brief one-line summary suitable for LLM consumption.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def to_compact(self) -> str:
    """Return a brief one-line summary suitable for LLM consumption.

    Returns:
        str: Compact summary string.
    """
    return f"{len(self.groups)} groups, top {self.n} by {self.order_by} per {self.partition_by}"
```

#### `__str__()`

Return compact string representation.

Returns:

| Name  | Type  | Description             |
| ----- | ----- | ----------------------- |
| `str` | `str` | Compact summary string. |

Source code in `src/py_gdelt/analytics/results.py`

```
def __str__(self) -> str:
    """Return compact string representation.

    Returns:
        str: Compact summary string.
    """
    return self.to_compact()
```

## Cost Tracking

### SessionCostTracker

### `SessionCostTracker`

Cumulative BigQuery cost tracker for analytics sessions.

Tracks bytes processed across queries and optionally enforces a byte budget. Thread-safe for forward compatibility with free-threaded Python.

Parameters:

| Name           | Type  | Description | Default                                                 |
| -------------- | ----- | ----------- | ------------------------------------------------------- |
| `budget_bytes` | \`int | None\`      | Maximum cumulative bytes to process. None for no limit. |

Source code in `src/py_gdelt/analytics/_cost.py`

```
class SessionCostTracker:
    """Cumulative BigQuery cost tracker for analytics sessions.

    Tracks bytes processed across queries and optionally enforces a byte
    budget. Thread-safe for forward compatibility with free-threaded Python.

    Args:
        budget_bytes: Maximum cumulative bytes to process. None for no limit.
    """

    def __init__(self, budget_bytes: int | None = None) -> None:
        self._budget_bytes = budget_bytes
        self._cumulative_bytes: int = 0
        self._query_count: int = 0
        self._lock = threading.Lock()

    @property
    def cumulative_bytes(self) -> int:
        """Total bytes processed across all recorded queries."""
        return self._cumulative_bytes

    @property
    def remaining_bytes(self) -> int | None:
        """Bytes remaining in budget, or None if no budget set."""
        if self._budget_bytes is None:
            return None
        return max(0, self._budget_bytes - self._cumulative_bytes)

    @property
    def query_count(self) -> int:
        """Number of queries recorded."""
        return self._query_count

    def record(self, bytes_processed: int) -> None:
        """Record bytes from a completed query.

        Args:
            bytes_processed: Bytes processed by the query.

        Raises:
            BudgetExceededError: If cumulative bytes exceed the budget.
        """
        from py_gdelt.exceptions import BudgetExceededError  # noqa: PLC0415

        with self._lock:
            self._cumulative_bytes += bytes_processed
            self._query_count += 1
            if self._budget_bytes is not None and self._cumulative_bytes > self._budget_bytes:
                msg = (
                    f"Session budget exceeded: {self._cumulative_bytes:,} bytes processed "
                    f"vs {self._budget_bytes:,} byte budget"
                )
                raise BudgetExceededError(msg)

    def check_budget(self, estimated_bytes: int) -> None:
        """Pre-flight check before executing a query.

        Args:
            estimated_bytes: Estimated bytes the query will process.

        Raises:
            BudgetExceededError: If the estimate would exceed the remaining budget.
        """
        from py_gdelt.exceptions import BudgetExceededError  # noqa: PLC0415

        if self._budget_bytes is None:
            return
        with self._lock:
            if self._cumulative_bytes + estimated_bytes > self._budget_bytes:
                msg = (
                    f"Query would exceed session budget: "
                    f"{self._cumulative_bytes:,} + {estimated_bytes:,} estimated "
                    f"> {self._budget_bytes:,} budget"
                )
                raise BudgetExceededError(msg)

    def reset(self) -> None:
        """Reset tracker to zero."""
        with self._lock:
            self._cumulative_bytes = 0
            self._query_count = 0
```

#### `cumulative_bytes`

Total bytes processed across all recorded queries.

#### `remaining_bytes`

Bytes remaining in budget, or None if no budget set.

#### `query_count`

Number of queries recorded.

#### `record(bytes_processed)`

Record bytes from a completed query.

Parameters:

| Name              | Type  | Description                   | Default    |
| ----------------- | ----- | ----------------------------- | ---------- |
| `bytes_processed` | `int` | Bytes processed by the query. | *required* |

Raises:

| Type                  | Description                            |
| --------------------- | -------------------------------------- |
| `BudgetExceededError` | If cumulative bytes exceed the budget. |

Source code in `src/py_gdelt/analytics/_cost.py`

```
def record(self, bytes_processed: int) -> None:
    """Record bytes from a completed query.

    Args:
        bytes_processed: Bytes processed by the query.

    Raises:
        BudgetExceededError: If cumulative bytes exceed the budget.
    """
    from py_gdelt.exceptions import BudgetExceededError  # noqa: PLC0415

    with self._lock:
        self._cumulative_bytes += bytes_processed
        self._query_count += 1
        if self._budget_bytes is not None and self._cumulative_bytes > self._budget_bytes:
            msg = (
                f"Session budget exceeded: {self._cumulative_bytes:,} bytes processed "
                f"vs {self._budget_bytes:,} byte budget"
            )
            raise BudgetExceededError(msg)
```

#### `check_budget(estimated_bytes)`

Pre-flight check before executing a query.

Parameters:

| Name              | Type  | Description                             | Default    |
| ----------------- | ----- | --------------------------------------- | ---------- |
| `estimated_bytes` | `int` | Estimated bytes the query will process. | *required* |

Raises:

| Type                  | Description                                        |
| --------------------- | -------------------------------------------------- |
| `BudgetExceededError` | If the estimate would exceed the remaining budget. |

Source code in `src/py_gdelt/analytics/_cost.py`

```
def check_budget(self, estimated_bytes: int) -> None:
    """Pre-flight check before executing a query.

    Args:
        estimated_bytes: Estimated bytes the query will process.

    Raises:
        BudgetExceededError: If the estimate would exceed the remaining budget.
    """
    from py_gdelt.exceptions import BudgetExceededError  # noqa: PLC0415

    if self._budget_bytes is None:
        return
    with self._lock:
        if self._cumulative_bytes + estimated_bytes > self._budget_bytes:
            msg = (
                f"Query would exceed session budget: "
                f"{self._cumulative_bytes:,} + {estimated_bytes:,} estimated "
                f"> {self._budget_bytes:,} budget"
            )
            raise BudgetExceededError(msg)
```

#### `reset()`

Reset tracker to zero.

Source code in `src/py_gdelt/analytics/_cost.py`

```
def reset(self) -> None:
    """Reset tracker to zero."""
    with self._lock:
        self._cumulative_bytes = 0
        self._query_count = 0
```

## Events Analytics Mixin

### `EventsAnalyticsMixin`

Bases: `SyncEndpoint`

Analytics methods for the Events table.

Provides prebuilt BigQuery analytics methods. Composed into :class:`~py_gdelt.endpoints.events.EventsEndpoint` via multiple inheritance.

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
class EventsAnalyticsMixin(SyncEndpoint):
    """Analytics methods for the Events table.

    Provides prebuilt BigQuery analytics methods. Composed into
    :class:`~py_gdelt.endpoints.events.EventsEndpoint` via multiple
    inheritance.
    """

    _fetcher: DataFetcher

    # ── Async analytics methods ────────────────────────────────────────

    async def time_series(
        self,
        filter_obj: EventFilter,
        *,
        granularity: TimeGranularity = TimeGranularity.DAY,
        metrics: Collection[EventMetric] = (EventMetric.COUNT,),
        moving_average_window: int | None = None,
        limit: int | None = None,
    ) -> TimeSeriesResult:
        """Compute a time-series of event metrics bucketed by time period.

        Args:
            filter_obj: Event filter with date range and query parameters.
            granularity: Time bucketing granularity.
            metrics: Metrics to compute per bucket.
            moving_average_window: Window size for moving averages (None to skip).
            limit: Maximum number of buckets to return.

        Returns:
            TimeSeriesResult with ordered time buckets.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If moving_average_window is not None and less than 2.
        """
        if moving_average_window is not None and moving_average_window < 2:
            msg = "moving_average_window must be >= 2 for a meaningful moving average"
            raise ValueError(msg)

        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_time_series_sql  # noqa: PLC0415

        metrics_tuple = tuple(metrics)
        sql, params = build_time_series_sql(
            filter_obj,
            granularity=granularity,
            metrics=metrics_tuple,
            moving_average_window=moving_average_window,
            limit=limit,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata
        return TimeSeriesResult(
            buckets=[{k: _serialize_value(v) for k, v in row.items()} for row in rows],
            granularity=granularity.value,
            metrics=[m.value for m in metrics_tuple],
            moving_average_window=moving_average_window,
            meta=meta,
            sql=sql,
        )

    async def extremes(
        self,
        filter_obj: EventFilter,
        *,
        criterion: str = "GoldsteinScale",
        most_negative: int = 10,
        most_positive: int = 10,
    ) -> ExtremeEventsResult:
        """Retrieve the most extreme events by a numeric criterion.

        Args:
            filter_obj: Event filter with date range and query parameters.
            criterion: Column name to rank by (validated against allowlist).
            most_negative: Number of lowest-valued rows to return.
            most_positive: Number of highest-valued rows to return.

        Returns:
            ExtremeEventsResult with most_negative and most_positive lists.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
        """
        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_extremes_sql  # noqa: PLC0415

        sql, params = build_extremes_sql(
            filter_obj,
            criterion=criterion,
            most_negative=most_negative,
            most_positive=most_positive,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata

        negative_rows: list[dict[str, Any]] = []
        positive_rows: list[dict[str, Any]] = []
        for row in rows:
            extreme_type = row.get("_extreme_type")
            cleaned: dict[str, Any] = {
                k: _serialize_value(v) for k, v in row.items() if k != "_extreme_type"
            }
            if extreme_type == "negative":
                negative_rows.append(cleaned)
            else:
                positive_rows.append(cleaned)

        return ExtremeEventsResult(
            most_negative=negative_rows,
            most_positive=positive_rows,
            criterion=criterion,
            requested_negative=most_negative,
            requested_positive=most_positive,
            meta=meta,
            sql=sql,
        )

    async def compare(
        self,
        filter_obj: EventFilter,
        *,
        compare_by: str,
        values: list[str],
        metric: EventMetric = EventMetric.COUNT,
        granularity: TimeGranularity = TimeGranularity.DAY,
    ) -> ComparisonResult:
        """Compare a metric across category values over time.

        Args:
            filter_obj: Event filter with date range and query parameters.
            compare_by: Column name to compare across (validated against allowlist).
            values: List of category values to pivot on (2-10 entries, no duplicates).
            metric: Metric to compute per category.
            granularity: Time bucketing granularity.

        Returns:
            ComparisonResult with per-value metric columns.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If values has fewer than 2 or more than 10 entries, or
                contains duplicates.
        """
        if len(values) < 2 or len(values) > 10:
            msg = f"values must have 2-10 entries, got {len(values)}"
            raise ValueError(msg)
        if len(values) != len(set(values)):
            msg = "values must not contain duplicates"
            raise ValueError(msg)

        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_comparison_sql  # noqa: PLC0415

        sql, params = build_comparison_sql(
            filter_obj,
            compare_by=compare_by,
            values=values,
            metric=metric,
            granularity=granularity,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata

        return ComparisonResult(
            rows=[{k: _serialize_value(v) for k, v in row.items()} for row in rows],
            compare_by=compare_by,
            values=values,
            metric=metric.value,
            granularity=granularity.value,
            meta=meta,
            sql=sql,
        )

    async def trend(
        self,
        filter_obj: EventFilter,
        *,
        metric: EventMetric = EventMetric.AVG_GOLDSTEIN,
        granularity: TimeGranularity = TimeGranularity.DAY,
    ) -> TrendResult:
        """Detect a linear trend in a metric over time.

        Args:
            filter_obj: Event filter with date range and query parameters.
            metric: Metric to analyse for trend.
            granularity: Time bucketing granularity.

        Returns:
            TrendResult with slope, R-squared, direction, and p-value.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If there are fewer than 2 data points for regression.
        """
        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_trend_sql  # noqa: PLC0415

        sql, params = build_trend_sql(
            filter_obj,
            metric=metric,
            granularity=granularity,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata

        if not rows:
            msg = "Trend requires at least 2 data points"
            raise ValueError(msg)

        row = rows[0]
        slope: float = float(row.get("slope") or 0.0)
        r_squared: float = float(row.get("r_squared") or 0.0)
        data_points: int = int(row.get("data_points") or 0)

        if data_points < 2:
            msg = "Trend requires at least 2 data points"
            raise ValueError(msg)

        # Determine direction from slope
        if abs(slope) < 1e-10:
            direction = "stable"
        elif slope > 0:
            direction = "escalating"
        else:
            direction = "de-escalating"

        p_value = _approx_p_value(r_squared, data_points)

        return TrendResult(
            slope=slope,
            r_squared=r_squared,
            direction=direction,
            p_value=p_value,
            data_points=data_points,
            metric=metric.value,
            granularity=granularity.value,
            meta=meta,
            sql=sql,
        )

    async def dyad_analysis(
        self,
        filter_obj: EventFilter,
        *,
        actor_a: str,
        actor_b: str,
        granularity: TimeGranularity = TimeGranularity.DAY,
        metrics: Collection[EventMetric] = (EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN),
    ) -> DyadResult:
        """Analyse bilateral interactions between two country actors.

        Args:
            filter_obj: Event filter with date range and query parameters.
            actor_a: Country code for Actor A.
            actor_b: Country code for Actor B.
            granularity: Time bucketing granularity.
            metrics: Metrics to compute per direction.

        Returns:
            DyadResult with a_to_b and b_to_a time-series.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
        """
        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_dyad_sql  # noqa: PLC0415

        metrics_tuple = tuple(metrics)
        sql, params = build_dyad_sql(
            filter_obj,
            actor_a=actor_a,
            actor_b=actor_b,
            granularity=granularity,
            metrics=metrics_tuple,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata

        a_to_b_rows: list[dict[str, Any]] = []
        b_to_a_rows: list[dict[str, Any]] = []
        for row in rows:
            a_row: dict[str, Any] = {"bucket": _serialize_value(row["bucket"])}
            b_row: dict[str, Any] = {"bucket": _serialize_value(row["bucket"])}
            for key, val in row.items():
                if key == "bucket":
                    continue
                if key.startswith("a_to_b_"):
                    a_row[key.removeprefix("a_to_b_")] = _serialize_value(val)
                elif key.startswith("b_to_a_"):
                    b_row[key.removeprefix("b_to_a_")] = _serialize_value(val)
            a_to_b_rows.append(a_row)
            b_to_a_rows.append(b_row)

        return DyadResult(
            a_to_b=a_to_b_rows,
            b_to_a=b_to_a_rows,
            actor_a=actor_a,
            actor_b=actor_b,
            granularity=granularity.value,
            metrics=[m.value for m in metrics_tuple],
            meta=meta,
            sql=sql,
        )

    async def top_n_per_group(
        self,
        filter_obj: EventFilter,
        *,
        partition_by: str,
        order_by: str,
        n: int = 10,
        ascending: bool = False,
    ) -> PartitionedTopNResult:
        """Retrieve the top N events per group.

        Args:
            filter_obj: Event filter with date range and query parameters.
            partition_by: Column to partition by (validated against allowlist).
            order_by: Column to rank within each partition (validated against allowlist).
            n: Number of rows to keep per group.
            ascending: If True, rank in ascending order.

        Returns:
            PartitionedTopNResult with groups mapping.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
        """
        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_top_n_per_group_sql  # noqa: PLC0415

        sql, params = build_top_n_per_group_sql(
            filter_obj,
            partition_by=partition_by,
            order_by=order_by,
            n=n,
            ascending=ascending,
        )
        rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata

        groups: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            group_key = str(row.get(partition_by, ""))
            cleaned = {k: _serialize_value(v) for k, v in row.items()}
            groups.setdefault(group_key, []).append(cleaned)

        return PartitionedTopNResult(
            groups=groups,
            partition_by=partition_by,
            order_by=order_by,
            n=n,
            ascending=ascending,
            meta=meta,
            sql=sql,
        )

    # ── Sync wrappers ──────────────────────────────────────────────────

    def time_series_sync(
        self,
        filter_obj: EventFilter,
        *,
        granularity: TimeGranularity = TimeGranularity.DAY,
        metrics: Collection[EventMetric] = (EventMetric.COUNT,),
        moving_average_window: int | None = None,
        limit: int | None = None,
    ) -> TimeSeriesResult:
        """Synchronous wrapper for time_series().

        Args:
            filter_obj: Event filter with date range and query parameters.
            granularity: Time bucketing granularity.
            metrics: Metrics to compute per bucket.
            moving_average_window: Window size for moving averages (None to skip).
            limit: Maximum number of buckets to return.

        Returns:
            TimeSeriesResult with ordered time buckets.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If moving_average_window is not None and less than 2.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(
            self.time_series,
            filter_obj,
            granularity=granularity,
            metrics=metrics,
            moving_average_window=moving_average_window,
            limit=limit,
        )

    def extremes_sync(
        self,
        filter_obj: EventFilter,
        *,
        criterion: str = "GoldsteinScale",
        most_negative: int = 10,
        most_positive: int = 10,
    ) -> ExtremeEventsResult:
        """Synchronous wrapper for extremes().

        Args:
            filter_obj: Event filter with date range and query parameters.
            criterion: Column name to rank by (validated against allowlist).
            most_negative: Number of lowest-valued rows to return.
            most_positive: Number of highest-valued rows to return.

        Returns:
            ExtremeEventsResult with most_negative and most_positive lists.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(
            self.extremes,
            filter_obj,
            criterion=criterion,
            most_negative=most_negative,
            most_positive=most_positive,
        )

    def compare_sync(
        self,
        filter_obj: EventFilter,
        *,
        compare_by: str,
        values: list[str],
        metric: EventMetric = EventMetric.COUNT,
        granularity: TimeGranularity = TimeGranularity.DAY,
    ) -> ComparisonResult:
        """Synchronous wrapper for compare().

        Args:
            filter_obj: Event filter with date range and query parameters.
            compare_by: Column name to compare across (validated against allowlist).
            values: List of category values to pivot on (2-10 entries, no duplicates).
            metric: Metric to compute per category.
            granularity: Time bucketing granularity.

        Returns:
            ComparisonResult with per-value metric columns.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If values has fewer than 2 or more than 10 entries, or
                contains duplicates.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(
            self.compare,
            filter_obj,
            compare_by=compare_by,
            values=values,
            metric=metric,
            granularity=granularity,
        )

    def trend_sync(
        self,
        filter_obj: EventFilter,
        *,
        metric: EventMetric = EventMetric.AVG_GOLDSTEIN,
        granularity: TimeGranularity = TimeGranularity.DAY,
    ) -> TrendResult:
        """Synchronous wrapper for trend().

        Args:
            filter_obj: Event filter with date range and query parameters.
            metric: Metric to analyse for trend.
            granularity: Time bucketing granularity.

        Returns:
            TrendResult with slope, R-squared, direction, and p-value.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If there are fewer than 2 data points for regression.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(self.trend, filter_obj, metric=metric, granularity=granularity)

    def dyad_analysis_sync(
        self,
        filter_obj: EventFilter,
        *,
        actor_a: str,
        actor_b: str,
        granularity: TimeGranularity = TimeGranularity.DAY,
        metrics: Collection[EventMetric] = (EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN),
    ) -> DyadResult:
        """Synchronous wrapper for dyad_analysis().

        Args:
            filter_obj: Event filter with date range and query parameters.
            actor_a: Country code for Actor A.
            actor_b: Country code for Actor B.
            granularity: Time bucketing granularity.
            metrics: Metrics to compute per direction.

        Returns:
            DyadResult with a_to_b and b_to_a time-series.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(
            self.dyad_analysis,
            filter_obj,
            actor_a=actor_a,
            actor_b=actor_b,
            granularity=granularity,
            metrics=metrics,
        )

    def top_n_per_group_sync(
        self,
        filter_obj: EventFilter,
        *,
        partition_by: str,
        order_by: str,
        n: int = 10,
        ascending: bool = False,
    ) -> PartitionedTopNResult:
        """Synchronous wrapper for top_n_per_group().

        Args:
            filter_obj: Event filter with date range and query parameters.
            partition_by: Column to partition by (validated against allowlist).
            order_by: Column to rank within each partition (validated against allowlist).
            n: Number of rows to keep per group.
            ascending: If True, rank in ascending order.

        Returns:
            PartitionedTopNResult with groups mapping.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(
            self.top_n_per_group,
            filter_obj,
            partition_by=partition_by,
            order_by=order_by,
            n=n,
            ascending=ascending,
        )
```

#### `time_series(filter_obj, *, granularity=TimeGranularity.DAY, metrics=(EventMetric.COUNT,), moving_average_window=None, limit=None)`

Compute a time-series of event metrics bucketed by time period.

Parameters:

| Name                    | Type                      | Description                                        | Default                                         |
| ----------------------- | ------------------------- | -------------------------------------------------- | ----------------------------------------------- |
| `filter_obj`            | `EventFilter`             | Event filter with date range and query parameters. | *required*                                      |
| `granularity`           | `TimeGranularity`         | Time bucketing granularity.                        | `DAY`                                           |
| `metrics`               | `Collection[EventMetric]` | Metrics to compute per bucket.                     | `(COUNT,)`                                      |
| `moving_average_window` | \`int                     | None\`                                             | Window size for moving averages (None to skip). |
| `limit`                 | \`int                     | None\`                                             | Maximum number of buckets to return.            |

Returns:

| Type               | Description                                 |
| ------------------ | ------------------------------------------- |
| `TimeSeriesResult` | TimeSeriesResult with ordered time buckets. |

Raises:

| Type                 | Description                                           |
| -------------------- | ----------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.           |
| `BigQueryError`      | If the query fails.                                   |
| `ValueError`         | If moving_average_window is not None and less than 2. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def time_series(
    self,
    filter_obj: EventFilter,
    *,
    granularity: TimeGranularity = TimeGranularity.DAY,
    metrics: Collection[EventMetric] = (EventMetric.COUNT,),
    moving_average_window: int | None = None,
    limit: int | None = None,
) -> TimeSeriesResult:
    """Compute a time-series of event metrics bucketed by time period.

    Args:
        filter_obj: Event filter with date range and query parameters.
        granularity: Time bucketing granularity.
        metrics: Metrics to compute per bucket.
        moving_average_window: Window size for moving averages (None to skip).
        limit: Maximum number of buckets to return.

    Returns:
        TimeSeriesResult with ordered time buckets.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If moving_average_window is not None and less than 2.
    """
    if moving_average_window is not None and moving_average_window < 2:
        msg = "moving_average_window must be >= 2 for a meaningful moving average"
        raise ValueError(msg)

    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_time_series_sql  # noqa: PLC0415

    metrics_tuple = tuple(metrics)
    sql, params = build_time_series_sql(
        filter_obj,
        granularity=granularity,
        metrics=metrics_tuple,
        moving_average_window=moving_average_window,
        limit=limit,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata
    return TimeSeriesResult(
        buckets=[{k: _serialize_value(v) for k, v in row.items()} for row in rows],
        granularity=granularity.value,
        metrics=[m.value for m in metrics_tuple],
        moving_average_window=moving_average_window,
        meta=meta,
        sql=sql,
    )
```

#### `extremes(filter_obj, *, criterion='GoldsteinScale', most_negative=10, most_positive=10)`

Retrieve the most extreme events by a numeric criterion.

Parameters:

| Name            | Type          | Description                                           | Default            |
| --------------- | ------------- | ----------------------------------------------------- | ------------------ |
| `filter_obj`    | `EventFilter` | Event filter with date range and query parameters.    | *required*         |
| `criterion`     | `str`         | Column name to rank by (validated against allowlist). | `'GoldsteinScale'` |
| `most_negative` | `int`         | Number of lowest-valued rows to return.               | `10`               |
| `most_positive` | `int`         | Number of highest-valued rows to return.              | `10`               |

Returns:

| Type                  | Description                                                     |
| --------------------- | --------------------------------------------------------------- |
| `ExtremeEventsResult` | ExtremeEventsResult with most_negative and most_positive lists. |

Raises:

| Type                 | Description                                 |
| -------------------- | ------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured. |
| `BigQueryError`      | If the query fails.                         |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def extremes(
    self,
    filter_obj: EventFilter,
    *,
    criterion: str = "GoldsteinScale",
    most_negative: int = 10,
    most_positive: int = 10,
) -> ExtremeEventsResult:
    """Retrieve the most extreme events by a numeric criterion.

    Args:
        filter_obj: Event filter with date range and query parameters.
        criterion: Column name to rank by (validated against allowlist).
        most_negative: Number of lowest-valued rows to return.
        most_positive: Number of highest-valued rows to return.

    Returns:
        ExtremeEventsResult with most_negative and most_positive lists.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
    """
    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_extremes_sql  # noqa: PLC0415

    sql, params = build_extremes_sql(
        filter_obj,
        criterion=criterion,
        most_negative=most_negative,
        most_positive=most_positive,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata

    negative_rows: list[dict[str, Any]] = []
    positive_rows: list[dict[str, Any]] = []
    for row in rows:
        extreme_type = row.get("_extreme_type")
        cleaned: dict[str, Any] = {
            k: _serialize_value(v) for k, v in row.items() if k != "_extreme_type"
        }
        if extreme_type == "negative":
            negative_rows.append(cleaned)
        else:
            positive_rows.append(cleaned)

    return ExtremeEventsResult(
        most_negative=negative_rows,
        most_positive=positive_rows,
        criterion=criterion,
        requested_negative=most_negative,
        requested_positive=most_positive,
        meta=meta,
        sql=sql,
    )
```

#### `compare(filter_obj, *, compare_by, values, metric=EventMetric.COUNT, granularity=TimeGranularity.DAY)`

Compare a metric across category values over time.

Parameters:

| Name          | Type              | Description                                                        | Default    |
| ------------- | ----------------- | ------------------------------------------------------------------ | ---------- |
| `filter_obj`  | `EventFilter`     | Event filter with date range and query parameters.                 | *required* |
| `compare_by`  | `str`             | Column name to compare across (validated against allowlist).       | *required* |
| `values`      | `list[str]`       | List of category values to pivot on (2-10 entries, no duplicates). | *required* |
| `metric`      | `EventMetric`     | Metric to compute per category.                                    | `COUNT`    |
| `granularity` | `TimeGranularity` | Time bucketing granularity.                                        | `DAY`      |

Returns:

| Type               | Description                                     |
| ------------------ | ----------------------------------------------- |
| `ComparisonResult` | ComparisonResult with per-value metric columns. |

Raises:

| Type                 | Description                                                                 |
| -------------------- | --------------------------------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.                                 |
| `BigQueryError`      | If the query fails.                                                         |
| `ValueError`         | If values has fewer than 2 or more than 10 entries, or contains duplicates. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def compare(
    self,
    filter_obj: EventFilter,
    *,
    compare_by: str,
    values: list[str],
    metric: EventMetric = EventMetric.COUNT,
    granularity: TimeGranularity = TimeGranularity.DAY,
) -> ComparisonResult:
    """Compare a metric across category values over time.

    Args:
        filter_obj: Event filter with date range and query parameters.
        compare_by: Column name to compare across (validated against allowlist).
        values: List of category values to pivot on (2-10 entries, no duplicates).
        metric: Metric to compute per category.
        granularity: Time bucketing granularity.

    Returns:
        ComparisonResult with per-value metric columns.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If values has fewer than 2 or more than 10 entries, or
            contains duplicates.
    """
    if len(values) < 2 or len(values) > 10:
        msg = f"values must have 2-10 entries, got {len(values)}"
        raise ValueError(msg)
    if len(values) != len(set(values)):
        msg = "values must not contain duplicates"
        raise ValueError(msg)

    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_comparison_sql  # noqa: PLC0415

    sql, params = build_comparison_sql(
        filter_obj,
        compare_by=compare_by,
        values=values,
        metric=metric,
        granularity=granularity,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata

    return ComparisonResult(
        rows=[{k: _serialize_value(v) for k, v in row.items()} for row in rows],
        compare_by=compare_by,
        values=values,
        metric=metric.value,
        granularity=granularity.value,
        meta=meta,
        sql=sql,
    )
```

#### `trend(filter_obj, *, metric=EventMetric.AVG_GOLDSTEIN, granularity=TimeGranularity.DAY)`

Detect a linear trend in a metric over time.

Parameters:

| Name          | Type              | Description                                        | Default         |
| ------------- | ----------------- | -------------------------------------------------- | --------------- |
| `filter_obj`  | `EventFilter`     | Event filter with date range and query parameters. | *required*      |
| `metric`      | `EventMetric`     | Metric to analyse for trend.                       | `AVG_GOLDSTEIN` |
| `granularity` | `TimeGranularity` | Time bucketing granularity.                        | `DAY`           |

Returns:

| Type          | Description                                                |
| ------------- | ---------------------------------------------------------- |
| `TrendResult` | TrendResult with slope, R-squared, direction, and p-value. |

Raises:

| Type                 | Description                                           |
| -------------------- | ----------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.           |
| `BigQueryError`      | If the query fails.                                   |
| `ValueError`         | If there are fewer than 2 data points for regression. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def trend(
    self,
    filter_obj: EventFilter,
    *,
    metric: EventMetric = EventMetric.AVG_GOLDSTEIN,
    granularity: TimeGranularity = TimeGranularity.DAY,
) -> TrendResult:
    """Detect a linear trend in a metric over time.

    Args:
        filter_obj: Event filter with date range and query parameters.
        metric: Metric to analyse for trend.
        granularity: Time bucketing granularity.

    Returns:
        TrendResult with slope, R-squared, direction, and p-value.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If there are fewer than 2 data points for regression.
    """
    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_trend_sql  # noqa: PLC0415

    sql, params = build_trend_sql(
        filter_obj,
        metric=metric,
        granularity=granularity,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata

    if not rows:
        msg = "Trend requires at least 2 data points"
        raise ValueError(msg)

    row = rows[0]
    slope: float = float(row.get("slope") or 0.0)
    r_squared: float = float(row.get("r_squared") or 0.0)
    data_points: int = int(row.get("data_points") or 0)

    if data_points < 2:
        msg = "Trend requires at least 2 data points"
        raise ValueError(msg)

    # Determine direction from slope
    if abs(slope) < 1e-10:
        direction = "stable"
    elif slope > 0:
        direction = "escalating"
    else:
        direction = "de-escalating"

    p_value = _approx_p_value(r_squared, data_points)

    return TrendResult(
        slope=slope,
        r_squared=r_squared,
        direction=direction,
        p_value=p_value,
        data_points=data_points,
        metric=metric.value,
        granularity=granularity.value,
        meta=meta,
        sql=sql,
    )
```

#### `dyad_analysis(filter_obj, *, actor_a, actor_b, granularity=TimeGranularity.DAY, metrics=(EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN))`

Analyse bilateral interactions between two country actors.

Parameters:

| Name          | Type                      | Description                                        | Default                  |
| ------------- | ------------------------- | -------------------------------------------------- | ------------------------ |
| `filter_obj`  | `EventFilter`             | Event filter with date range and query parameters. | *required*               |
| `actor_a`     | `str`                     | Country code for Actor A.                          | *required*               |
| `actor_b`     | `str`                     | Country code for Actor B.                          | *required*               |
| `granularity` | `TimeGranularity`         | Time bucketing granularity.                        | `DAY`                    |
| `metrics`     | `Collection[EventMetric]` | Metrics to compute per direction.                  | `(COUNT, AVG_GOLDSTEIN)` |

Returns:

| Type         | Description                                    |
| ------------ | ---------------------------------------------- |
| `DyadResult` | DyadResult with a_to_b and b_to_a time-series. |

Raises:

| Type                 | Description                                 |
| -------------------- | ------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured. |
| `BigQueryError`      | If the query fails.                         |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def dyad_analysis(
    self,
    filter_obj: EventFilter,
    *,
    actor_a: str,
    actor_b: str,
    granularity: TimeGranularity = TimeGranularity.DAY,
    metrics: Collection[EventMetric] = (EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN),
) -> DyadResult:
    """Analyse bilateral interactions between two country actors.

    Args:
        filter_obj: Event filter with date range and query parameters.
        actor_a: Country code for Actor A.
        actor_b: Country code for Actor B.
        granularity: Time bucketing granularity.
        metrics: Metrics to compute per direction.

    Returns:
        DyadResult with a_to_b and b_to_a time-series.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
    """
    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_dyad_sql  # noqa: PLC0415

    metrics_tuple = tuple(metrics)
    sql, params = build_dyad_sql(
        filter_obj,
        actor_a=actor_a,
        actor_b=actor_b,
        granularity=granularity,
        metrics=metrics_tuple,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata

    a_to_b_rows: list[dict[str, Any]] = []
    b_to_a_rows: list[dict[str, Any]] = []
    for row in rows:
        a_row: dict[str, Any] = {"bucket": _serialize_value(row["bucket"])}
        b_row: dict[str, Any] = {"bucket": _serialize_value(row["bucket"])}
        for key, val in row.items():
            if key == "bucket":
                continue
            if key.startswith("a_to_b_"):
                a_row[key.removeprefix("a_to_b_")] = _serialize_value(val)
            elif key.startswith("b_to_a_"):
                b_row[key.removeprefix("b_to_a_")] = _serialize_value(val)
        a_to_b_rows.append(a_row)
        b_to_a_rows.append(b_row)

    return DyadResult(
        a_to_b=a_to_b_rows,
        b_to_a=b_to_a_rows,
        actor_a=actor_a,
        actor_b=actor_b,
        granularity=granularity.value,
        metrics=[m.value for m in metrics_tuple],
        meta=meta,
        sql=sql,
    )
```

#### `top_n_per_group(filter_obj, *, partition_by, order_by, n=10, ascending=False)`

Retrieve the top N events per group.

Parameters:

| Name           | Type          | Description                                                         | Default    |
| -------------- | ------------- | ------------------------------------------------------------------- | ---------- |
| `filter_obj`   | `EventFilter` | Event filter with date range and query parameters.                  | *required* |
| `partition_by` | `str`         | Column to partition by (validated against allowlist).               | *required* |
| `order_by`     | `str`         | Column to rank within each partition (validated against allowlist). | *required* |
| `n`            | `int`         | Number of rows to keep per group.                                   | `10`       |
| `ascending`    | `bool`        | If True, rank in ascending order.                                   | `False`    |

Returns:

| Type                    | Description                                |
| ----------------------- | ------------------------------------------ |
| `PartitionedTopNResult` | PartitionedTopNResult with groups mapping. |

Raises:

| Type                 | Description                                 |
| -------------------- | ------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured. |
| `BigQueryError`      | If the query fails.                         |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
async def top_n_per_group(
    self,
    filter_obj: EventFilter,
    *,
    partition_by: str,
    order_by: str,
    n: int = 10,
    ascending: bool = False,
) -> PartitionedTopNResult:
    """Retrieve the top N events per group.

    Args:
        filter_obj: Event filter with date range and query parameters.
        partition_by: Column to partition by (validated against allowlist).
        order_by: Column to rank within each partition (validated against allowlist).
        n: Number of rows to keep per group.
        ascending: If True, rank in ascending order.

    Returns:
        PartitionedTopNResult with groups mapping.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
    """
    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_top_n_per_group_sql  # noqa: PLC0415

    sql, params = build_top_n_per_group_sql(
        filter_obj,
        partition_by=partition_by,
        order_by=order_by,
        n=n,
        ascending=ascending,
    )
    rows, _ = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata

    groups: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        group_key = str(row.get(partition_by, ""))
        cleaned = {k: _serialize_value(v) for k, v in row.items()}
        groups.setdefault(group_key, []).append(cleaned)

    return PartitionedTopNResult(
        groups=groups,
        partition_by=partition_by,
        order_by=order_by,
        n=n,
        ascending=ascending,
        meta=meta,
        sql=sql,
    )
```

#### `time_series_sync(filter_obj, *, granularity=TimeGranularity.DAY, metrics=(EventMetric.COUNT,), moving_average_window=None, limit=None)`

Synchronous wrapper for time_series().

Parameters:

| Name                    | Type                      | Description                                        | Default                                         |
| ----------------------- | ------------------------- | -------------------------------------------------- | ----------------------------------------------- |
| `filter_obj`            | `EventFilter`             | Event filter with date range and query parameters. | *required*                                      |
| `granularity`           | `TimeGranularity`         | Time bucketing granularity.                        | `DAY`                                           |
| `metrics`               | `Collection[EventMetric]` | Metrics to compute per bucket.                     | `(COUNT,)`                                      |
| `moving_average_window` | \`int                     | None\`                                             | Window size for moving averages (None to skip). |
| `limit`                 | \`int                     | None\`                                             | Maximum number of buckets to return.            |

Returns:

| Type               | Description                                 |
| ------------------ | ------------------------------------------- |
| `TimeSeriesResult` | TimeSeriesResult with ordered time buckets. |

Raises:

| Type                 | Description                                           |
| -------------------- | ----------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.           |
| `BigQueryError`      | If the query fails.                                   |
| `ValueError`         | If moving_average_window is not None and less than 2. |
| `RuntimeError`       | If called from within an already running event loop.  |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def time_series_sync(
    self,
    filter_obj: EventFilter,
    *,
    granularity: TimeGranularity = TimeGranularity.DAY,
    metrics: Collection[EventMetric] = (EventMetric.COUNT,),
    moving_average_window: int | None = None,
    limit: int | None = None,
) -> TimeSeriesResult:
    """Synchronous wrapper for time_series().

    Args:
        filter_obj: Event filter with date range and query parameters.
        granularity: Time bucketing granularity.
        metrics: Metrics to compute per bucket.
        moving_average_window: Window size for moving averages (None to skip).
        limit: Maximum number of buckets to return.

    Returns:
        TimeSeriesResult with ordered time buckets.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If moving_average_window is not None and less than 2.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(
        self.time_series,
        filter_obj,
        granularity=granularity,
        metrics=metrics,
        moving_average_window=moving_average_window,
        limit=limit,
    )
```

#### `extremes_sync(filter_obj, *, criterion='GoldsteinScale', most_negative=10, most_positive=10)`

Synchronous wrapper for extremes().

Parameters:

| Name            | Type          | Description                                           | Default            |
| --------------- | ------------- | ----------------------------------------------------- | ------------------ |
| `filter_obj`    | `EventFilter` | Event filter with date range and query parameters.    | *required*         |
| `criterion`     | `str`         | Column name to rank by (validated against allowlist). | `'GoldsteinScale'` |
| `most_negative` | `int`         | Number of lowest-valued rows to return.               | `10`               |
| `most_positive` | `int`         | Number of highest-valued rows to return.              | `10`               |

Returns:

| Type                  | Description                                                     |
| --------------------- | --------------------------------------------------------------- |
| `ExtremeEventsResult` | ExtremeEventsResult with most_negative and most_positive lists. |

Raises:

| Type                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.          |
| `BigQueryError`      | If the query fails.                                  |
| `RuntimeError`       | If called from within an already running event loop. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def extremes_sync(
    self,
    filter_obj: EventFilter,
    *,
    criterion: str = "GoldsteinScale",
    most_negative: int = 10,
    most_positive: int = 10,
) -> ExtremeEventsResult:
    """Synchronous wrapper for extremes().

    Args:
        filter_obj: Event filter with date range and query parameters.
        criterion: Column name to rank by (validated against allowlist).
        most_negative: Number of lowest-valued rows to return.
        most_positive: Number of highest-valued rows to return.

    Returns:
        ExtremeEventsResult with most_negative and most_positive lists.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(
        self.extremes,
        filter_obj,
        criterion=criterion,
        most_negative=most_negative,
        most_positive=most_positive,
    )
```

#### `compare_sync(filter_obj, *, compare_by, values, metric=EventMetric.COUNT, granularity=TimeGranularity.DAY)`

Synchronous wrapper for compare().

Parameters:

| Name          | Type              | Description                                                        | Default    |
| ------------- | ----------------- | ------------------------------------------------------------------ | ---------- |
| `filter_obj`  | `EventFilter`     | Event filter with date range and query parameters.                 | *required* |
| `compare_by`  | `str`             | Column name to compare across (validated against allowlist).       | *required* |
| `values`      | `list[str]`       | List of category values to pivot on (2-10 entries, no duplicates). | *required* |
| `metric`      | `EventMetric`     | Metric to compute per category.                                    | `COUNT`    |
| `granularity` | `TimeGranularity` | Time bucketing granularity.                                        | `DAY`      |

Returns:

| Type               | Description                                     |
| ------------------ | ----------------------------------------------- |
| `ComparisonResult` | ComparisonResult with per-value metric columns. |

Raises:

| Type                 | Description                                                                 |
| -------------------- | --------------------------------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.                                 |
| `BigQueryError`      | If the query fails.                                                         |
| `ValueError`         | If values has fewer than 2 or more than 10 entries, or contains duplicates. |
| `RuntimeError`       | If called from within an already running event loop.                        |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def compare_sync(
    self,
    filter_obj: EventFilter,
    *,
    compare_by: str,
    values: list[str],
    metric: EventMetric = EventMetric.COUNT,
    granularity: TimeGranularity = TimeGranularity.DAY,
) -> ComparisonResult:
    """Synchronous wrapper for compare().

    Args:
        filter_obj: Event filter with date range and query parameters.
        compare_by: Column name to compare across (validated against allowlist).
        values: List of category values to pivot on (2-10 entries, no duplicates).
        metric: Metric to compute per category.
        granularity: Time bucketing granularity.

    Returns:
        ComparisonResult with per-value metric columns.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If values has fewer than 2 or more than 10 entries, or
            contains duplicates.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(
        self.compare,
        filter_obj,
        compare_by=compare_by,
        values=values,
        metric=metric,
        granularity=granularity,
    )
```

#### `trend_sync(filter_obj, *, metric=EventMetric.AVG_GOLDSTEIN, granularity=TimeGranularity.DAY)`

Synchronous wrapper for trend().

Parameters:

| Name          | Type              | Description                                        | Default         |
| ------------- | ----------------- | -------------------------------------------------- | --------------- |
| `filter_obj`  | `EventFilter`     | Event filter with date range and query parameters. | *required*      |
| `metric`      | `EventMetric`     | Metric to analyse for trend.                       | `AVG_GOLDSTEIN` |
| `granularity` | `TimeGranularity` | Time bucketing granularity.                        | `DAY`           |

Returns:

| Type          | Description                                                |
| ------------- | ---------------------------------------------------------- |
| `TrendResult` | TrendResult with slope, R-squared, direction, and p-value. |

Raises:

| Type                 | Description                                           |
| -------------------- | ----------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.           |
| `BigQueryError`      | If the query fails.                                   |
| `ValueError`         | If there are fewer than 2 data points for regression. |
| `RuntimeError`       | If called from within an already running event loop.  |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def trend_sync(
    self,
    filter_obj: EventFilter,
    *,
    metric: EventMetric = EventMetric.AVG_GOLDSTEIN,
    granularity: TimeGranularity = TimeGranularity.DAY,
) -> TrendResult:
    """Synchronous wrapper for trend().

    Args:
        filter_obj: Event filter with date range and query parameters.
        metric: Metric to analyse for trend.
        granularity: Time bucketing granularity.

    Returns:
        TrendResult with slope, R-squared, direction, and p-value.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If there are fewer than 2 data points for regression.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(self.trend, filter_obj, metric=metric, granularity=granularity)
```

#### `dyad_analysis_sync(filter_obj, *, actor_a, actor_b, granularity=TimeGranularity.DAY, metrics=(EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN))`

Synchronous wrapper for dyad_analysis().

Parameters:

| Name          | Type                      | Description                                        | Default                  |
| ------------- | ------------------------- | -------------------------------------------------- | ------------------------ |
| `filter_obj`  | `EventFilter`             | Event filter with date range and query parameters. | *required*               |
| `actor_a`     | `str`                     | Country code for Actor A.                          | *required*               |
| `actor_b`     | `str`                     | Country code for Actor B.                          | *required*               |
| `granularity` | `TimeGranularity`         | Time bucketing granularity.                        | `DAY`                    |
| `metrics`     | `Collection[EventMetric]` | Metrics to compute per direction.                  | `(COUNT, AVG_GOLDSTEIN)` |

Returns:

| Type         | Description                                    |
| ------------ | ---------------------------------------------- |
| `DyadResult` | DyadResult with a_to_b and b_to_a time-series. |

Raises:

| Type                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.          |
| `BigQueryError`      | If the query fails.                                  |
| `RuntimeError`       | If called from within an already running event loop. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def dyad_analysis_sync(
    self,
    filter_obj: EventFilter,
    *,
    actor_a: str,
    actor_b: str,
    granularity: TimeGranularity = TimeGranularity.DAY,
    metrics: Collection[EventMetric] = (EventMetric.COUNT, EventMetric.AVG_GOLDSTEIN),
) -> DyadResult:
    """Synchronous wrapper for dyad_analysis().

    Args:
        filter_obj: Event filter with date range and query parameters.
        actor_a: Country code for Actor A.
        actor_b: Country code for Actor B.
        granularity: Time bucketing granularity.
        metrics: Metrics to compute per direction.

    Returns:
        DyadResult with a_to_b and b_to_a time-series.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(
        self.dyad_analysis,
        filter_obj,
        actor_a=actor_a,
        actor_b=actor_b,
        granularity=granularity,
        metrics=metrics,
    )
```

#### `top_n_per_group_sync(filter_obj, *, partition_by, order_by, n=10, ascending=False)`

Synchronous wrapper for top_n_per_group().

Parameters:

| Name           | Type          | Description                                                         | Default    |
| -------------- | ------------- | ------------------------------------------------------------------- | ---------- |
| `filter_obj`   | `EventFilter` | Event filter with date range and query parameters.                  | *required* |
| `partition_by` | `str`         | Column to partition by (validated against allowlist).               | *required* |
| `order_by`     | `str`         | Column to rank within each partition (validated against allowlist). | *required* |
| `n`            | `int`         | Number of rows to keep per group.                                   | `10`       |
| `ascending`    | `bool`        | If True, rank in ascending order.                                   | `False`    |

Returns:

| Type                    | Description                                |
| ----------------------- | ------------------------------------------ |
| `PartitionedTopNResult` | PartitionedTopNResult with groups mapping. |

Raises:

| Type                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.          |
| `BigQueryError`      | If the query fails.                                  |
| `RuntimeError`       | If called from within an already running event loop. |

Source code in `src/py_gdelt/analytics/_events_mixin.py`

```
def top_n_per_group_sync(
    self,
    filter_obj: EventFilter,
    *,
    partition_by: str,
    order_by: str,
    n: int = 10,
    ascending: bool = False,
) -> PartitionedTopNResult:
    """Synchronous wrapper for top_n_per_group().

    Args:
        filter_obj: Event filter with date range and query parameters.
        partition_by: Column to partition by (validated against allowlist).
        order_by: Column to rank within each partition (validated against allowlist).
        n: Number of rows to keep per group.
        ascending: If True, rank in ascending order.

    Returns:
        PartitionedTopNResult with groups mapping.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(
        self.top_n_per_group,
        filter_obj,
        partition_by=partition_by,
        order_by=order_by,
        n=n,
        ascending=ascending,
    )
```

## GKG Analytics Mixin

### `GKGAnalyticsMixin`

Bases: `SyncEndpoint`

Analytics methods for the GKG table.

Provides prebuilt BigQuery analytics methods. Composed into :class:`~py_gdelt.endpoints.gkg.GKGEndpoint` via multiple inheritance.

Source code in `src/py_gdelt/analytics/_gkg_mixin.py`

```
class GKGAnalyticsMixin(SyncEndpoint):
    """Analytics methods for the GKG table.

    Provides prebuilt BigQuery analytics methods. Composed into
    :class:`~py_gdelt.endpoints.gkg.GKGEndpoint` via multiple
    inheritance.
    """

    _fetcher: DataFetcher

    async def aggregate_themes(
        self,
        filter_obj: GKGFilter,
        *,
        top_n: int = 50,
    ) -> AggregationResult:
        """Count theme occurrences across GKG records.

        Convenience wrapper around :meth:`aggregate_gkg` that unnests the
        semicolon-delimited themes column, counts occurrences, and returns
        the top-N themes ordered by frequency.

        Args:
            filter_obj: GKG filter with date range and query parameters.
            top_n: Number of top themes to return.

        Returns:
            AggregationResult with theme names and counts.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
        """
        bq = _require_bigquery(self)
        return await bq.aggregate_gkg(
            filter_obj,
            group_by=[GKGUnnestField.THEMES],
            aggregations=[Aggregation(func=AggFunc.COUNT, alias="count")],
            order_by="count",
            ascending=False,
            limit=top_n,
        )

    async def approx_top(
        self,
        filter_obj: GKGFilter,
        *,
        field: GKGUnnestField = GKGUnnestField.THEMES,
        n: int = 20,
    ) -> AggregationResult:
        """Approximate top-N values for a high-cardinality GKG field.

        Uses BigQuery's ``APPROX_TOP_COUNT`` for efficient approximate
        counting without full GROUP BY aggregation.

        Args:
            filter_obj: GKG filter with date range and query parameters.
            field: GKG field to count (themes, persons, or organizations).
            n: Number of top values to return (1-1000).

        Returns:
            AggregationResult with entity names and approximate counts.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If n is out of range (1-1000).
        """
        bq = _require_bigquery(self)
        from py_gdelt.analytics._builders import build_gkg_approx_top_sql  # noqa: PLC0415

        sql, params = build_gkg_approx_top_sql(filter_obj, field=field, n=n)
        rows, bytes_processed = await bq._execute_query_batch(sql, params)  # noqa: SLF001
        meta = bq.last_query_metadata
        return AggregationResult(
            rows=rows,
            group_by=[field.value],
            total_rows=len(rows),
            bytes_processed=bytes_processed,
            meta=meta,
            sql=sql,
        )

    def aggregate_themes_sync(
        self,
        filter_obj: GKGFilter,
        *,
        top_n: int = 50,
    ) -> AggregationResult:
        """Synchronous wrapper for aggregate_themes().

        Args:
            filter_obj: GKG filter with date range and query parameters.
            top_n: Number of top themes to return.

        Returns:
            AggregationResult with theme names and counts.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(self.aggregate_themes, filter_obj, top_n=top_n)

    def approx_top_sync(
        self,
        filter_obj: GKGFilter,
        *,
        field: GKGUnnestField = GKGUnnestField.THEMES,
        n: int = 20,
    ) -> AggregationResult:
        """Synchronous wrapper for approx_top().

        Args:
            filter_obj: GKG filter with date range and query parameters.
            field: GKG field to count (themes, persons, or organizations).
            n: Number of top values to return (1-1000).

        Returns:
            AggregationResult with entity names and approximate counts.

        Raises:
            ConfigurationError: If BigQuery credentials are not configured.
            BigQueryError: If the query fails.
            ValueError: If n is out of range (1-1000).
            RuntimeError: If called from within an already running event loop.
        """
        return self._run_sync(self.approx_top, filter_obj, field=field, n=n)
```

#### `aggregate_themes(filter_obj, *, top_n=50)`

Count theme occurrences across GKG records.

Convenience wrapper around :meth:`aggregate_gkg` that unnests the semicolon-delimited themes column, counts occurrences, and returns the top-N themes ordered by frequency.

Parameters:

| Name         | Type        | Description                                      | Default    |
| ------------ | ----------- | ------------------------------------------------ | ---------- |
| `filter_obj` | `GKGFilter` | GKG filter with date range and query parameters. | *required* |
| `top_n`      | `int`       | Number of top themes to return.                  | `50`       |

Returns:

| Type                | Description                                    |
| ------------------- | ---------------------------------------------- |
| `AggregationResult` | AggregationResult with theme names and counts. |

Raises:

| Type                 | Description                                 |
| -------------------- | ------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured. |
| `BigQueryError`      | If the query fails.                         |

Source code in `src/py_gdelt/analytics/_gkg_mixin.py`

```
async def aggregate_themes(
    self,
    filter_obj: GKGFilter,
    *,
    top_n: int = 50,
) -> AggregationResult:
    """Count theme occurrences across GKG records.

    Convenience wrapper around :meth:`aggregate_gkg` that unnests the
    semicolon-delimited themes column, counts occurrences, and returns
    the top-N themes ordered by frequency.

    Args:
        filter_obj: GKG filter with date range and query parameters.
        top_n: Number of top themes to return.

    Returns:
        AggregationResult with theme names and counts.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
    """
    bq = _require_bigquery(self)
    return await bq.aggregate_gkg(
        filter_obj,
        group_by=[GKGUnnestField.THEMES],
        aggregations=[Aggregation(func=AggFunc.COUNT, alias="count")],
        order_by="count",
        ascending=False,
        limit=top_n,
    )
```

#### `approx_top(filter_obj, *, field=GKGUnnestField.THEMES, n=20)`

Approximate top-N values for a high-cardinality GKG field.

Uses BigQuery's `APPROX_TOP_COUNT` for efficient approximate counting without full GROUP BY aggregation.

Parameters:

| Name         | Type             | Description                                             | Default    |
| ------------ | ---------------- | ------------------------------------------------------- | ---------- |
| `filter_obj` | `GKGFilter`      | GKG filter with date range and query parameters.        | *required* |
| `field`      | `GKGUnnestField` | GKG field to count (themes, persons, or organizations). | `THEMES`   |
| `n`          | `int`            | Number of top values to return (1-1000).                | `20`       |

Returns:

| Type                | Description                                                 |
| ------------------- | ----------------------------------------------------------- |
| `AggregationResult` | AggregationResult with entity names and approximate counts. |

Raises:

| Type                 | Description                                 |
| -------------------- | ------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured. |
| `BigQueryError`      | If the query fails.                         |
| `ValueError`         | If n is out of range (1-1000).              |

Source code in `src/py_gdelt/analytics/_gkg_mixin.py`

```
async def approx_top(
    self,
    filter_obj: GKGFilter,
    *,
    field: GKGUnnestField = GKGUnnestField.THEMES,
    n: int = 20,
) -> AggregationResult:
    """Approximate top-N values for a high-cardinality GKG field.

    Uses BigQuery's ``APPROX_TOP_COUNT`` for efficient approximate
    counting without full GROUP BY aggregation.

    Args:
        filter_obj: GKG filter with date range and query parameters.
        field: GKG field to count (themes, persons, or organizations).
        n: Number of top values to return (1-1000).

    Returns:
        AggregationResult with entity names and approximate counts.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If n is out of range (1-1000).
    """
    bq = _require_bigquery(self)
    from py_gdelt.analytics._builders import build_gkg_approx_top_sql  # noqa: PLC0415

    sql, params = build_gkg_approx_top_sql(filter_obj, field=field, n=n)
    rows, bytes_processed = await bq._execute_query_batch(sql, params)  # noqa: SLF001
    meta = bq.last_query_metadata
    return AggregationResult(
        rows=rows,
        group_by=[field.value],
        total_rows=len(rows),
        bytes_processed=bytes_processed,
        meta=meta,
        sql=sql,
    )
```

#### `aggregate_themes_sync(filter_obj, *, top_n=50)`

Synchronous wrapper for aggregate_themes().

Parameters:

| Name         | Type        | Description                                      | Default    |
| ------------ | ----------- | ------------------------------------------------ | ---------- |
| `filter_obj` | `GKGFilter` | GKG filter with date range and query parameters. | *required* |
| `top_n`      | `int`       | Number of top themes to return.                  | `50`       |

Returns:

| Type                | Description                                    |
| ------------------- | ---------------------------------------------- |
| `AggregationResult` | AggregationResult with theme names and counts. |

Raises:

| Type                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.          |
| `BigQueryError`      | If the query fails.                                  |
| `RuntimeError`       | If called from within an already running event loop. |

Source code in `src/py_gdelt/analytics/_gkg_mixin.py`

```
def aggregate_themes_sync(
    self,
    filter_obj: GKGFilter,
    *,
    top_n: int = 50,
) -> AggregationResult:
    """Synchronous wrapper for aggregate_themes().

    Args:
        filter_obj: GKG filter with date range and query parameters.
        top_n: Number of top themes to return.

    Returns:
        AggregationResult with theme names and counts.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(self.aggregate_themes, filter_obj, top_n=top_n)
```

#### `approx_top_sync(filter_obj, *, field=GKGUnnestField.THEMES, n=20)`

Synchronous wrapper for approx_top().

Parameters:

| Name         | Type             | Description                                             | Default    |
| ------------ | ---------------- | ------------------------------------------------------- | ---------- |
| `filter_obj` | `GKGFilter`      | GKG filter with date range and query parameters.        | *required* |
| `field`      | `GKGUnnestField` | GKG field to count (themes, persons, or organizations). | `THEMES`   |
| `n`          | `int`            | Number of top values to return (1-1000).                | `20`       |

Returns:

| Type                | Description                                                 |
| ------------------- | ----------------------------------------------------------- |
| `AggregationResult` | AggregationResult with entity names and approximate counts. |

Raises:

| Type                 | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `ConfigurationError` | If BigQuery credentials are not configured.          |
| `BigQueryError`      | If the query fails.                                  |
| `ValueError`         | If n is out of range (1-1000).                       |
| `RuntimeError`       | If called from within an already running event loop. |

Source code in `src/py_gdelt/analytics/_gkg_mixin.py`

```
def approx_top_sync(
    self,
    filter_obj: GKGFilter,
    *,
    field: GKGUnnestField = GKGUnnestField.THEMES,
    n: int = 20,
) -> AggregationResult:
    """Synchronous wrapper for approx_top().

    Args:
        filter_obj: GKG filter with date range and query parameters.
        field: GKG field to count (themes, persons, or organizations).
        n: Number of top values to return (1-1000).

    Returns:
        AggregationResult with entity names and approximate counts.

    Raises:
        ConfigurationError: If BigQuery credentials are not configured.
        BigQueryError: If the query fails.
        ValueError: If n is out of range (1-1000).
        RuntimeError: If called from within an already running event loop.
    """
    return self._run_sync(self.approx_top, filter_obj, field=field, n=n)
```
