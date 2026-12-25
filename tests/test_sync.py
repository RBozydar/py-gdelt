"""Loop ownership and resource cleanup for the public synchronous wrappers."""

from __future__ import annotations

import asyncio
from contextlib import closing
from contextvars import ContextVar
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from py_gdelt import GDELTClient
from py_gdelt.endpoints import NGramsEndpoint


if TYPE_CHECKING:
    from collections.abc import AsyncIterator


async def current_loop(*args: object, **kwargs: object) -> asyncio.AbstractEventLoop:
    """Return the loop that actually executed the endpoint method."""
    return asyncio.get_running_loop()


def test_session_uses_one_loop_from_entry_to_cleanup() -> None:
    loops = []

    class ObservedClient(GDELTClient):
        async def _initialize(self) -> None:
            loops.append(asyncio.get_running_loop())
            await super()._initialize()

        async def _cleanup(self) -> None:
            loops.append(asyncio.get_running_loop())
            await super()._cleanup()

    with ObservedClient() as client:
        with patch.object(client.events, "query", current_loop):
            assert client.events.query_sync(MagicMock()) is loops[0]
            assert client.events.query_sync(MagicMock()) is loops[0]
        with patch.object(client.gkg, "aggregate_themes", current_loop):
            assert client.gkg.aggregate_themes_sync(MagicMock()) is loops[0]
        with patch.object(client.events, "trend", current_loop):
            assert client.events.trend_sync(MagicMock()) is loops[0]
        with patch.object(client.vgkg, "get_latest", current_loop):
            assert client.vgkg.get_latest_sync() is loops[0]
        assert not loops[0].is_closed()
    assert loops == [loops[0], loops[0]]
    assert loops[0].is_closed()


def test_sync_session_copies_caller_context_for_each_operation() -> None:
    request = ContextVar("request", default="entry")
    seen = []

    class ObservedClient(GDELTClient):
        async def _initialize(self) -> None:
            seen.append(request.get())
            request.set("init-local")
            await super()._initialize()

        async def _cleanup(self) -> None:
            seen.append(request.get())
            await super()._cleanup()

    async def query(*args: object) -> None:
        seen.append(request.get())
        request.set("query-local")

    token = request.set("entry")
    try:
        with ObservedClient() as client, patch.object(client.ngrams, "query", query):
            for value in ("one", "two"):
                request.set(value)
                client.ngrams.query_sync(MagicMock())
                assert request.get() == value
            request.set("exit")
    finally:
        request.reset(token)
    assert seen == ["entry", "one", "two", "exit"]


def test_stream_preserves_its_own_context_through_close() -> None:
    request = ContextVar("request", default="entry")
    closed = []

    async def stream(*args: object) -> AsyncIterator[str]:
        initial = request.get()
        token = request.set("stream-local")
        try:
            yield initial
            yield request.get()
        finally:
            request.reset(token)
            closed.append(request.get())

    with GDELTClient() as client, patch.object(client.ngrams, "stream", stream):
        caller_token = request.set("first")
        try:
            with closing(client.ngrams.stream_sync(MagicMock())) as records:
                assert next(records) == "first"
                request.set("second")
                assert next(records) == "stream-local"
            assert request.get() == "second"
        finally:
            request.reset(caller_token)
    assert closed == ["first"]


def test_nested_clients_keep_distinct_loops() -> None:
    with GDELTClient() as outer, patch.object(outer.ngrams, "query", current_loop):
        outer_loop = outer.ngrams.query_sync(MagicMock())
        with GDELTClient() as inner, patch.object(inner.ngrams, "query", current_loop):
            inner_loop = inner.ngrams.query_sync(MagicMock())
            assert inner_loop is not outer_loop
            assert outer.ngrams.query_sync(MagicMock()) is outer_loop
        assert inner_loop.is_closed()
        assert outer.ngrams.query_sync(MagicMock()) is outer_loop
    assert outer_loop.is_closed()


@pytest.mark.parametrize(
    "name",
    ["events", "gkg", "mentions", "ngrams", "tv_ngrams", "radio_ngrams", "vgkg", "tv_gkg"],
)
def test_early_stream_close_finalizes_on_session_loop(name: str) -> None:
    closed = []

    async def stream(*args: object, **kwargs: object) -> AsyncIterator[int]:
        try:
            yield 1
            pytest.fail("A closed stream must not read ahead")
        finally:
            await asyncio.sleep(0)
            closed.append(asyncio.get_running_loop())

    with GDELTClient() as client:
        endpoint = getattr(client, name)
        args = (123, MagicMock()) if name == "mentions" else (MagicMock(),)
        with (
            patch.object(endpoint, "stream", stream),
            patch.object(endpoint, "query", current_loop),
        ):
            with closing(endpoint.stream_sync(*args)) as records:
                assert next(records) == 1
                assert not closed
            assert closed == [endpoint.query_sync(*args)]
            assert not closed[0].is_closed()
    assert closed[0].is_closed()


def test_session_exit_finalizes_retained_stream() -> None:
    closed = []
    request = ContextVar("request", default="entry")

    async def stream(*args: object) -> AsyncIterator[int]:
        token = request.set("stream-local")
        try:
            yield 1
            yield 2
        finally:
            request.reset(token)
            assert not client.doc._client.is_closed
            closed.append(asyncio.get_running_loop())

    with GDELTClient() as client, patch.object(client.ngrams, "stream", stream):
        records = client.ngrams.stream_sync(MagicMock())
        assert next(records) == 1
    assert len(closed) == 1
    assert closed[0].is_closed()
    assert list(records) == []


def test_standalone_stream_break_closes_generator_and_loop() -> None:
    closed = []

    async def stream(*args: object) -> AsyncIterator[int]:
        try:
            yield 1
        finally:
            closed.append(asyncio.get_running_loop())

    endpoint = NGramsEndpoint()
    with patch.object(endpoint, "stream", stream):
        for item in endpoint.stream_sync(MagicMock()):
            assert item == 1
            break
    assert len(closed) == 1
    assert closed[0].is_closed()


@pytest.mark.asyncio
async def test_sync_in_async_fails_before_creating_a_coroutine() -> None:
    client = GDELTClient()
    with patch.object(client, "_initialize", new_callable=AsyncMock) as initialize:
        with pytest.raises(RuntimeError, match="running event loop"), client:
            pytest.fail("sync context entered on an active loop")
        initialize.assert_not_called()
    async with client:
        with patch.object(client.ngrams, "query", new_callable=AsyncMock) as query:
            with pytest.raises(RuntimeError, match="running event loop"):
                client.ngrams.query_sync(MagicMock())
            query.assert_not_called()
        with pytest.raises(RuntimeError, match="running event loop"):
            next(client.ngrams.stream_sync(MagicMock()))
