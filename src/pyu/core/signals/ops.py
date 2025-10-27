"""Signal handling utilities (core layer).

Provides predictable, nestable signal handling contexts for synchronous
and asynchronous code paths.

- SignalContext: install a handler that raises KeyboardInterrupt on SIGINT
  (or the provided signal). Restores the previous handler on exit.
- AsyncSignalContext: integrates with asyncio; on SIGINT, cancels the
  current task to allow immediate interruption during awaits. Falls back
  to synchronous handler on platforms without add_signal_handler.
"""

from __future__ import annotations

import asyncio
import signal
from types import FrameType
from typing import Callable, Optional


class SignalContext:
    """Context manager that raises KeyboardInterrupt on the specified signal.

    It saves and restores the previous signal handler, supporting nested
    usage without leaking global state.
    """

    def __init__(self, signum: int = signal.SIGINT) -> None:
        self.signum = signum
        self._prev: Optional[Callable[[int, Optional[FrameType]], None]] = None

    def __enter__(self) -> "SignalContext":
        self._prev = signal.getsignal(self.signum)  # type: ignore[assignment]

        def _handler(signum: int, frame: Optional[FrameType]) -> None:  # noqa: ARG001
            raise KeyboardInterrupt

        signal.signal(self.signum, _handler)  # type: ignore[arg-type]
        return self

    def __exit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        # Restore previous handler if available
        if self._prev is not None:
            signal.signal(self.signum, self._prev)  # type: ignore[arg-type]
        self._prev = None
        return False  # propagate exceptions


class AsyncSignalContext:
    """Async context manager that cancels the current task on SIGINT.

    On Unix, integrates with the event loop's add_signal_handler when available.
    On platforms without it (e.g., Windows), falls back to installing a
    synchronous handler that cancels the current task via call_soon_threadsafe.
    """

    def __init__(self, signum: int = signal.SIGINT) -> None:
        self.signum = signum
        self._prev: Optional[Callable[[int, Optional[FrameType]], None]] = None
        self._using_loop_handler = False

    async def __aenter__(self) -> "AsyncSignalContext":
        loop = asyncio.get_running_loop()
        current_task = asyncio.current_task()

        if current_task is None:
            # Fall back to sync handler if no current task
            self._install_sync_cancel(loop)
            self._using_loop_handler = False
            return self

        try:
            loop.add_signal_handler(self.signum, lambda: current_task.cancel())  # type: ignore[arg-type]
            self._using_loop_handler = True
        except (NotImplementedError, RuntimeError):
            # Not supported on platform or loop state; fallback
            self._install_sync_cancel(loop)
            self._using_loop_handler = False
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        loop = asyncio.get_running_loop()
        if self._using_loop_handler:
            try:
                loop.remove_signal_handler(self.signum)  # type: ignore[arg-type]
            except Exception:
                pass
        else:
            if self._prev is not None:
                signal.signal(self.signum, self._prev)  # type: ignore[arg-type]
                self._prev = None
        return False

    def _install_sync_cancel(self, loop: asyncio.AbstractEventLoop) -> None:
        self._prev = signal.getsignal(self.signum)  # type: ignore[assignment]

        def _handler(signum: int, frame: Optional[FrameType]) -> None:  # noqa: ARG001
            task = asyncio.current_task()
            if task is None:
                # Schedule a cancellation on the main thread/loop
                loop.call_soon_threadsafe(lambda: [t.cancel() for t in asyncio.all_tasks(loop)])
            else:
                loop.call_soon_threadsafe(task.cancel)

        signal.signal(self.signum, _handler)  # type: ignore[arg-type]

