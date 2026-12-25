"""Offline contract test for the public Events client path."""

from __future__ import annotations

import asyncio
import io
import zipfile
from contextlib import closing
from datetime import date
from typing import TYPE_CHECKING

import httpx
import pytest
import respx

from py_gdelt import GDELTClient
from py_gdelt.config import GDELTSettings
from py_gdelt.exceptions import APIUnavailableError
from py_gdelt.filters import DateRange, EventFilter, GKGFilter
from py_gdelt.sources.files import MASTER_FILE_LIST_URL


if TYPE_CHECKING:
    from pathlib import Path


def _event_zip() -> bytes:
    """Build valid v2 Events rows published late in the day.

    The non-USA row is intentionally first: a broken client-side actor filter
    would return it when ``limit=1`` instead of continuing to the USA match.
    """

    def row(global_event_id: str, actor_country: str, timestamp: str) -> str:
        values = [""] * 61
        values[0:5] = [global_event_id, "20240101", "202401", "2024", "2024.0"]
        values[5:8] = [actor_country, "ACTOR", actor_country]
        values[15:18] = ["RUS", "RUSSIA", "RUS"]
        values[25:35] = ["1", "010", "010", "01", "1", "1.0", "1", "1", "1", "0.0"]
        values[51:59] = ["1", "Washington", "US", "US.DC", "", "38.9", "-77.0", "531836"]
        # All rows share a deduplication key. The first matching row should win.
        values[59:61] = [timestamp, "https://example.test/shared-story"]
        return "\t".join(values)

    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "20240101234500.export.CSV",
            "\n".join(
                [
                    row("987654321", "RUS", "20240101230000"),
                    row("123456789", "USA", "20240101234500"),
                    row("123456790", "USA", "20240101234500"),
                ],
            )
            + "\n",
        )
    return output.getvalue()


def _gkg_zip() -> bytes:
    """Build a minimal GKG v2.1 record for exercising the real parser."""
    values = [""] * 27
    values[:5] = [
        "20240101234500-1",
        "20240101234500",
        "1",
        "example.test",
        "https://example.test/article",
    ]
    values[-1] = "<PAGE_TITLE>Example</PAGE_TITLE>"
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("20240101234500.gkg.csv", "\t".join(values))
    return output.getvalue()


@pytest.mark.parametrize("dataset", ["events", "gkg"])
@pytest.mark.parametrize("finish", ["close", "limit"])
def test_sync_file_stream_drains_downloads_before_returning(
    tmp_path: Path, dataset: str, finish: str
) -> None:
    """An early exit must cancel and await sibling downloads within the session."""
    suffix = "export.CSV.zip" if dataset == "events" else "gkg.csv.zip"
    first, second = [
        f"https://data.gdeltproject.org/gdeltv2/20240101{slot}.{suffix}"
        for slot in ("233000", "234500")
    ]
    started = asyncio.Event()
    finished = asyncio.Event()

    async def download(request: httpx.Request) -> httpx.Response:
        if str(request.url) == first:
            await asyncio.wait_for(started.wait(), timeout=3)
            return httpx.Response(200, content=_event_zip() if dataset == "events" else _gkg_zip())
        started.set()
        try:
            await asyncio.wait_for(asyncio.Event().wait(), timeout=3)
        finally:
            await asyncio.sleep(0)
            finished.set()
        pytest.fail("The second download must be cancelled")

    settings = GDELTSettings(cache_dir=tmp_path, max_concurrent_downloads=2)
    date_range = DateRange(start=date(2024, 1, 1))
    filter_type = EventFilter if dataset == "events" else GKGFilter
    query = filter_type(date_range=date_range, include_translated=False)
    with respx.mock, GDELTClient(settings=settings) as client:
        respx.get(MASTER_FILE_LIST_URL).respond(text=f"100 hash {first}\n100 hash {second}\n")
        respx.get(first).mock(side_effect=download)
        respx.get(second).mock(side_effect=download)
        endpoint = getattr(client, dataset)
        if finish == "close":
            with closing(endpoint.stream_sync(query)) as rows:
                assert next(rows) is not None
                assert not finished.is_set()
        else:
            assert len(endpoint.query_sync(query, limit=1)) == 1
        assert finished.is_set()
        assert not asyncio.all_tasks(client._sync_runner.get_loop())


@pytest.mark.asyncio
@pytest.mark.parametrize(("deduplicate", "limit"), [(False, 1), (True, None)])
async def test_public_events_query_and_stream_use_full_day_and_filter_actor(
    tmp_path: Path,
    deduplicate: bool,
    limit: int | None,
) -> None:
    """Exercise GDELTClient through the parser and file source with no network."""
    file_url = "https://data.gdeltproject.org/gdeltv2/20240101234500.export.CSV.zip"
    settings = GDELTSettings(cache_dir=tmp_path / "cache", max_concurrent_downloads=1)

    async with httpx.AsyncClient() as http_client:
        with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(
                    200,
                    text=f"100 hash {file_url}\n",
                ),
            )
            respx.get(file_url).mock(return_value=httpx.Response(200, content=_event_zip()))

            async with GDELTClient(settings=settings, http_client=http_client) as client:
                event_filter = EventFilter(
                    date_range=DateRange(start=date(2024, 1, 1)),
                    actor1_country="USA",
                    include_translated=False,
                )

                queried = await client.events.query(
                    event_filter, deduplicate=deduplicate, limit=limit
                )
                streamed = [
                    event
                    async for event in client.events.stream(
                        event_filter, deduplicate=deduplicate, limit=limit
                    )
                ]

    assert [event.global_event_id for event in queried] == [123456789]
    assert [event.global_event_id for event in streamed] == [123456789]


@pytest.mark.asyncio
async def test_public_events_query_raises_on_file_server_error_without_bigquery(
    tmp_path: Path,
) -> None:
    """Surface file-source outages instead of returning an empty result."""
    file_url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
    settings = GDELTSettings(
        cache_dir=tmp_path / "cache",
        fallback_to_bigquery=False,
        max_concurrent_downloads=1,
    )

    async with httpx.AsyncClient() as http_client:
        with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=f"100 hash {file_url}\n"),
            )
            respx.get(file_url).mock(return_value=httpx.Response(503))

            async with GDELTClient(settings=settings, http_client=http_client) as client:
                assert client.bigquery is None
                event_filter = EventFilter(
                    date_range=DateRange(start=date(2024, 1, 1)),
                    include_translated=False,
                )

                with pytest.raises(APIUnavailableError):
                    await client.events.query(event_filter)
