# Quick Start

This guide will get you up and running with gdelt-py in 5 minutes.

## Your First Query

This script shows up to ten events from yesterday’s original-language files whose first actor is affiliated with the United States. The first request downloads the file index. Later requests can use the local cache.

```
import asyncio
from datetime import date, timedelta
from py_gdelt import GDELTClient
from py_gdelt.filters import DateRange, EventFilter


async def main():
    async with GDELTClient() as client:
        # Query yesterday's events
        yesterday = date.today() - timedelta(days=1)

        event_filter = EventFilter(
            date_range=DateRange(start=yesterday, end=yesterday),
            actor1_country="USA",
            include_translated=False,
        )

        result = await client.events.query(event_filter, limit=10)
        print(f"Showing {len(result)} events")

        if result:
            event = result.data[0]
            print(f"First event: {event.global_event_id}")


if __name__ == "__main__":
    asyncio.run(main())
```

The remaining async snippets assume the imports above and an async function or notebook.

## Search Articles

Use the DOC API to search for articles:

```
from py_gdelt.filters import DocFilter

async with GDELTClient() as client:
    doc_filter = DocFilter(
        query="climate change",
        timespan="24h",
        max_results=10,
    )

    articles = await client.doc.query(doc_filter)

    for article in articles:
        print(f"{article.title}")
        print(f"  {article.url}")
```

## Article locations

The GEO search service currently returns HTTP 404. GKG files provide locations extracted from each document. This example reads up to ten records and prints each mention with coordinates. A place can occur several times in one document.

```
from datetime import date, timedelta
from py_gdelt import GDELTClient
from py_gdelt.filters import DateRange, GKGFilter

async with GDELTClient() as client:
    filters = GKGFilter(
        date_range=DateRange(start=date.today() - timedelta(days=1)),
        include_translated=False,
    )
    async for record in client.gkg.stream(filters, limit=10):
        for place in record.locations:
            if place.lat is not None and place.lon is not None:
                print(place.name, place.lat, place.lon, record.source_url)
```

## Sentence search

Context searches for words in the same sentence. Try a short time window such as the past 24 hours.

```
async with GDELTClient() as client:
    articles = await client.context.search(
        "earthquake",
        timespan="24h",
        max_results=5,
    )

    for article in articles:
        print(article.sentence, article.url)
```

## Streaming Large Datasets

For memory efficiency, use streaming:

```
async with GDELTClient() as client:
    yesterday = date.today() - timedelta(days=1)

    event_filter = EventFilter(
        date_range=DateRange(start=yesterday, end=yesterday),
    )

    count = 0
    async for event in client.events.stream(event_filter):
        count += 1
        # Process event without loading all into memory

    print(f"Processed {count} events")
```

## Synchronous Usage

For non-async code:

```
with GDELTClient() as client:
    yesterday = date.today() - timedelta(days=1)

    event_filter = EventFilter(
        date_range=DateRange(start=yesterday, end=yesterday),
        actor1_country="USA",
    )

    result = client.events.query_sync(event_filter, limit=10)
    print(f"Showing {len(result)} events")
```

## Using Lookup Tables

Access CAMEO codes and other lookups:

```
async with GDELTClient() as client:
    # CAMEO event codes
    cameo = client.lookups.cameo
    event_code = cameo.get("14")
    print(f"Code 14: {event_code.name}")  # "PROTEST"

    # Country conversions
    countries = client.lookups.countries
    iso3 = countries.fips_to_iso3("US")
    print(f"US -> {iso3}")  # "USA"
```

## Error Handling

Always handle errors gracefully:

```
from py_gdelt.exceptions import APIError, DataError

async with GDELTClient() as client:
    try:
        result = await client.doc.query(doc_filter)
    except APIError as e:
        print(f"API error: {e}")
    except DataError as e:
        print(f"Data error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
```

## Next Steps

- [Configuration Guide](https://rbozydar.github.io/py-gdelt/getting-started/configuration/index.md) - Customize settings
- [User Guide](https://rbozydar.github.io/py-gdelt/user-guide/events/index.md) - Deep dive into features
- [Examples](https://rbozydar.github.io/py-gdelt/examples/index.md) - More complete examples
- [API Reference](https://rbozydar.github.io/py-gdelt/api/client/index.md) - Full API documentation
