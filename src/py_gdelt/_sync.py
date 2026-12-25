"""Loop ownership for synchronous client sessions and standalone endpoints."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from contextlib import contextmanager
from contextvars import Context, copy_context
from typing import TYPE_CHECKING, Any, ParamSpec, Self, TypeVar


if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Callable, Coroutine, Iterator


_T = TypeVar("_T")
_P = ParamSpec("_P")
StreamContexts = dict[AsyncGenerator[Any, None], Context]


def require_sync_context() -> None:
    """Reject nested loops before creating a coroutine or an owned runner.

    Raises:
        RuntimeError: If an event loop is already running on this thread.
    """
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return
    msg = "Cannot use synchronous methods from a running event loop. Use the async API instead."
    raise RuntimeError(msg)


class SyncEndpoint:
    """Share a client's runner or own a temporary runner for a standalone call."""

    _sync_runner: asyncio.Runner | None = None
    _sync_streams: StreamContexts | None = None

    def bind_runner(self, runner: asyncio.Runner | None, streams: StreamContexts) -> Self:
        """Attach this endpoint to its client's synchronous session.

        Args:
            runner: The client's runner, or None for an async client.
            streams: Open generators and their contexts for cleanup on session exit.

        Returns:
            This endpoint bound to the session.
        """
        self._sync_runner = runner
        self._sync_streams = streams if runner is not None else None
        return self

    @contextmanager
    def _runner_scope(self) -> Iterator[asyncio.Runner]:
        """Borrow the session runner or close a standalone runner on exit.

        Yields:
            asyncio.Runner: The runner for this call or iteration.
        """
        require_sync_context()
        if self._sync_runner is not None:
            # Reject endpoints retained after their session closed before
            # creating a coroutine that could never be awaited.
            self._sync_runner.get_loop()
            yield self._sync_runner
        else:
            with asyncio.Runner(loop_factory=asyncio.new_event_loop) as runner:
                yield runner

    def _run_sync(
        self,
        call: Callable[_P, Coroutine[Any, Any, _T]],
        /,
        *args: _P.args,
        **kwargs: _P.kwargs,
    ) -> _T:
        """Call an async method on the appropriate loop.

        Args:
            call: Async method to invoke.
            *args: Positional arguments.
            **kwargs: Keyword arguments.

        Returns:
            The awaited result.
        """
        with self._runner_scope() as runner:
            return runner.run(call(*args, **kwargs), context=copy_context())

    def _stream_sync(self, stream: AsyncIterator[_T]) -> Iterator[_T]:
        """Advance an async iterator lazily and close it on early exit.

        Args:
            stream: Async stream to consume.

        Yields:
            _T: One item at a time.
        """

        async def next_item() -> _T:
            """Wrap anext for runners that require a coroutine."""
            return await anext(stream)

        with self._runner_scope() as runner:
            loop = runner.get_loop()
            # Generator-local ContextVar tokens must also be reset in this
            # context if a caller closes the stream between iterations.
            context = copy_context()
            if self._sync_streams is not None and isinstance(stream, AsyncGenerator):
                self._sync_streams[stream] = context
            try:
                while not loop.is_closed():
                    try:
                        item = runner.run(next_item(), context=context)
                    except StopAsyncIteration:
                        return
                    yield item
            finally:
                # The client closes retained generators when the session ends.
                if isinstance(stream, AsyncGenerator) and not loop.is_closed():
                    if self._sync_streams is not None:
                        self._sync_streams.pop(stream, None)
                    runner.run(stream.aclose(), context=context)
