# REST APIs

GDELT provides several REST APIs for searching and analyzing global news.

## DOC 2.0 API - Article Search

Search for news articles:

```python
from py_gdelt.filters import DocFilter

async with GDELTClient() as client:
    doc_filter = DocFilter(
        query="climate change",
        timespan="24h",
        max_results=100,
        sort_by="relevance",
    )

    articles = await client.doc.query(doc_filter)

    for article in articles:
        print(f"{article.title}")
        print(f"  {article.url}")
```

### Timeline Analysis

```python
timeline = await client.doc.timeline(
    query="artificial intelligence",
    timespan="7d",
)

for point in timeline.points:
    print(f"{point.date}: {point.count} articles")
```

## GEO 2.0 API - Geographic Search

!!! warning "GEO is currently unavailable"
    The [documented GEO URL](https://blog.gdeltproject.org/gdelt-geo-2-0-api-debuts/) returned HTTP 404 in December 2026. Both `search()` and `to_geojson()` raise `APIUnavailableError` on this response. For document-level locations, use [GKG records](../getting-started/quickstart.md#article-locations). They do not reproduce the GEO keyword map.

If service resumes, use the existing client methods to query GEO.

```python
async with GDELTClient() as client:
    result = await client.geo.search(
        "earthquake",
        timespan="7d",
        max_points=50,
    )

    for point in result.points:
        print(f"{point.name}: {point.count} articles")
        print(f"  ({point.lat}, {point.lon})")
```

### Bounding Box Filtering

The client filters the points returned by GEO. The service may already have limited the response, so a bounding box can produce fewer matches than requested.

```python
# Europe bounding box
europe_bbox = (35.0, -10.0, 70.0, 40.0)

result = await client.geo.search(
    "protests",
    timespan="7d",
    bounding_box=europe_bbox,
)
```

### GeoJSON Output

```python
geojson = await client.geo.to_geojson(
    "climate protest",
    timespan="24h",
)

# Use with folium, leaflet, etc.
```

## Context 2.0 API - Sentence search

The [Context API](https://blog.gdeltproject.org/announcing-the-gdelt-context-2-0-api/) looks for search terms within the same sentence. Use `sentence` for the match and `context` for the surrounding passage.

```python
async with GDELTClient() as client:
    articles = await client.context.search(
        "earthquake",
        timespan="24h",
        max_results=10,
    )

    for article in articles:
        print(article.title, article.url)
        print(article.context or article.sentence)
```

Existing callers of `analyze()` can read `result.articles` and `result.article_count`. GDELT's article list supplies no aggregate themes, entities or tone. The legacy fields can be empty even when articles match. For theme and entity counts, see [GKG analytics](gkg.md#theme-counting).

## TV API - Television News

Search TV transcripts:

```python
async with GDELTClient() as client:
    clips = await client.tv.search(
        "healthcare",
        timespan="24h",
        station="CNN",
        max_results=20,
    )

    for clip in clips:
        print(f"{clip.station} - {clip.show_name}")
        print(f"  {clip.snippet}")
```

### TV Timeline

```python
timeline = await client.tv.timeline(
    "election",
    timespan="7d",
)
```

### Station Comparison

```python
chart = await client.tv.station_chart(
    "immigration",
    timespan="7d",
)

for station in chart.stations:
    print(f"{station.station}: {station.count} ({station.percentage}%)")
```

## TVAI API - AI-Enhanced TV Search

Use AI for better TV transcript search:

```python
clips = await client.tv_ai.search(
    "impact of artificial intelligence on employment",
    timespan="7d",
    max_results=10,
)
```

## Timespan Options

The maximum window depends on the endpoint. Context rejects `7d`, so start with `24h`. Examples of timespan syntax include
- `"15min"` - Last 15 minutes
- `"30min"` - Last 30 minutes
- `"1h"` - Last hour
- `"6h"` - Last 6 hours
- `"24h"` - Last 24 hours
- `"7d"` - Last 7 days
- `"30d"` - Last 30 days

## Rate Limiting

GDELT APIs may return `429 Too Many Requests`. py-gdelt parses `Retry-After`
headers and opens an endpoint-local circuit so repeated calls through the same
endpoint instance fail fast instead of continuing to hit GDELT.

The circuit is local to each endpoint object. It uses the capped `Retry-After`
value when GDELT provides one, otherwise it uses `rate_limit_circuit_seconds`.
Later local `RateLimitError.retry_after` values report the remaining circuit
time, so they count down as the circuit expires. Successful requests reset
transient-error tracking, but an open rate-limit circuit expires by time instead
of being cleared early.

Circuit state is not protected by locks. For strict isolation across concurrent
workers, threads, or separate retry policies, create separate `GDELTClient`
instances instead of sharing the same endpoint object.

```python
import asyncio

from py_gdelt.exceptions import RateLimitError

try:
    result = await client.doc.query(doc_filter)
except RateLimitError as e:
    if e.retry_after is not None:
        await asyncio.sleep(e.retry_after)
```

## Best Practices

- Use appropriate timespans (shorter = faster)
- Limit result counts to what you need
- Handle empty results gracefully
- Respect rate limits
- Cache results when appropriate
