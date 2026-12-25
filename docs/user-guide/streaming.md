# Streaming Large Datasets

Memory-efficient data processing with streaming.

## Why Stream?

Loading large datasets into memory can exhaust resources. Streaming processes data incrementally:

- **Memory Efficient**: Process millions of records without loading all at once
- **Faster Start**: Begin processing immediately without waiting for complete download
- **Scalable**: Handle datasets of any size
- **Interruptible**: Stop early if you find what you need

## Basic Streaming

```python
from py_gdelt import GDELTClient
from py_gdelt.filters import DateRange, EventFilter
from datetime import date, timedelta

async with GDELTClient() as client:
    event_filter = EventFilter(
        date_range=DateRange(
            start=date(2024, 1, 1),
            end=date(2024, 1, 7),
        ),
    )

    # Stream instead of query()
    async for event in client.events.stream(event_filter):
        process(event)  # Process one at a time
```

## Filtering While Streaming

Pass filters into the stream so only matching events count toward the limit. Use a root code for all types of protest and an actor code for affiliation.

```python
protests = EventFilter(
    date_range=event_filter.date_range,
    actor1_country="USA",
    event_root_code="14",
)
async for event in client.events.stream(protests, limit=100):
    print(event.global_event_id)
```

## Early Exit

Stop processing when you have enough data:

```python
async for event in client.events.stream(event_filter, limit=1000):
    process(event)
```

For several batches from the same iterator, wrap it in `ResultStream`. Each call to `take()` leaves the next record available.

```python
from py_gdelt.utils.streaming import ResultStream

rows = ResultStream(client.events.stream(event_filter, limit=20))
first_batch = await rows.take(10)
second_batch = await rows.take(10)
```

## Batching

Process in batches for efficiency:

```python
batch_size = 100
batch = []

async for event in client.events.stream(event_filter):
    batch.append(event)

    if len(batch) >= batch_size:
        process_batch(batch)
        batch = []

# Process remaining
if batch:
    process_batch(batch)
```

## GKG Streaming

Stream GKG records similarly:

```python
from py_gdelt.filters import GKGFilter

gkg_filter = GKGFilter(
    date_range=DateRange(start=date(2024, 1, 1)),
    themes=["ENV_CLIMATECHANGE"],
)

async for record in client.gkg.stream(gkg_filter):
    # Process GKG record
    for theme in record.themes:
        print(theme.name)
```

## NGrams Streaming

Stream word/phrase occurrences:

```python
from py_gdelt.filters import NGramsFilter

ngrams_filter = NGramsFilter(
    date_range=DateRange(start=date(2024, 1, 1)),
    ngram="climate",
    language="en",
)

async for ngram in client.ngrams.stream(ngrams_filter):
    print(f"{ngram.context}")
```

## Memory Monitoring

Track memory usage during streaming:

```python
import psutil
import os

process = psutil.Process(os.getpid())

count = 0
async for event in client.events.stream(event_filter):
    count += 1

    if count % 10000 == 0:
        mem_mb = process.memory_info().rss / 1024 / 1024
        print(f"Processed {count} events, Memory: {mem_mb:.2f} MB")
```

## Error Handling

Handle errors gracefully during streaming:

```python
from py_gdelt.exceptions import DataError

try:
    async for event in client.events.stream(event_filter):
        try:
            process(event)
        except Exception as e:
            # Log and continue
            logger.error(f"Error processing event: {e}")
            continue
except DataError as e:
    logger.error(f"Data stream error: {e}")
```

## Comparison: Query vs Stream

```python
# query() - Loads all into memory
result = await client.events.query(event_filter)
for event in result:
    process(event)
# Memory: ~500MB for 100k events

# stream() - Process incrementally
async for event in client.events.stream(event_filter):
    process(event)
# Memory: ~50MB constant
```

## Best Practices

- Use `stream()` for >1000 records
- Use `query()` for <1000 records (simpler)
- Batch processing for efficiency
- Handle errors per-record, not per-stream
- Monitor memory in production
- Use early exit to save resources
- Apply filters early to reduce data volume
