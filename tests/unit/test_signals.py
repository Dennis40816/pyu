"""Unit tests for signal handling utilities.

Covers synchronous KeyboardInterrupt raising and async cancellation,
as well as handler restoration.
"""

from __future__ import annotations

import asyncio
import signal
from types import FrameType
from typing import Callable, Optional

import pytest

from pyu import SignalContext, AsyncSignalContext


def test_signal_context_raises_keyboardinterrupt_and_restores() -> None:
    prev = signal.getsignal(signal.SIGINT)
    with pytest.raises(KeyboardInterrupt):
        with SignalContext():
            signal.raise_signal(signal.SIGINT)
    # After context, previous handler should be restored
    assert signal.getsignal(signal.SIGINT) == prev


def test_signal_context_nested_restoration() -> None:
    # Install a sentinel handler and ensure restoration after nested contexts
    def sentinel_handler(signum: int, frame: Optional[FrameType]) -> None:  # noqa: ARG001
        pass

    original = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, sentinel_handler)
    try:
        with pytest.raises(KeyboardInterrupt):
            with SignalContext():
                with SignalContext():
                    signal.raise_signal(signal.SIGINT)
        # Exiting both contexts should restore sentinel
        assert signal.getsignal(signal.SIGINT) == sentinel_handler
    finally:
        # Restore original global state
        signal.signal(signal.SIGINT, original)


def test_async_signal_context_cancels_task() -> None:
    async def runner() -> None:
        async with AsyncSignalContext():
            # Schedule SIGINT shortly; it should cancel this task
            loop = asyncio.get_running_loop()
            loop.call_later(0.05, signal.raise_signal, signal.SIGINT)
            await asyncio.sleep(1.0)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(runner())

