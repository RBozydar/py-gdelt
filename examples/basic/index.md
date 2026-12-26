# Basic Usage Examples

Common usage patterns for gdelt-py.

## Query Events

```
from datetime import date, timedelta
from py_gdelt import GDELTClient
from py_gdelt.filters import DateRange, EventFilter

async with GDELTClient() as client:
    yesterday = date.today() - timedelta(days=1)

    event_filter = EventFilter(
        date_range=DateRange(start=yesterday, end=yesterday),
        actor1_country="USA",
    )

    result = await client.events.query(event_filter)
    print(f"Found {len(result)} events")
```

## Search Articles

```
from py_gdelt.filters import DocFilter

async with GDELTClient() as client:
    doc_filter = DocFilter(
        query="climate change",
        timespan="24h",
        max_results=10,
    )

    articles = await client.doc.query(doc_filter)
```

## Article locations

The upstream GEO route currently returns HTTP 404. The [GKG example](https://rbozydar.github.io/py-gdelt/getting-started/quickstart/#article-locations) shows how to retrieve coordinates from recent documents.

See complete examples in `examples/` directory.
