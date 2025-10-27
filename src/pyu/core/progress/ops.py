"""Progress utilities (core layer, sync only for MVP).

Provides simple progress helpers built on top of `tqdm.auto` when
available; falls back to a minimal in-memory tracker when not.

APIs:
- progress(iterable, total=None, desc=None, **kwargs)
- track(total, desc=None, **kwargs) -> context manager yielding a bar with update(n)
- progress_wrap(desc=None, total=None) -> decorator for generator functions
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import ContextManager, Iterable, Callable, Iterator, TypeVar

T = TypeVar("T")

try:  # optional dependency
    from tqdm.auto import tqdm as _tqdm  # type: ignore
except Exception:  # pragma: no cover - fallback path
    _tqdm = None  # type: ignore


class _DummyBar:
    """Minimal progress bar stand-in when tqdm is unavailable.

    Tracks `.n` and `.total`, supports `update(n)` and `close()`.
    """

    def __init__(self, total: int | None = None, desc: str | None = None) -> None:
        self.total = total
        self.n = 0
        self.desc = desc

    def update(self, n: int = 1) -> None:
        self.n += n

    def close(self) -> None:  # pragma: no cover - no-op
        pass


def _make_bar(total: int | None, desc: str | None, **kwargs):
    if _tqdm is None:
        return _DummyBar(total=total, desc=desc)
    # Default to disabling in non-interactive contexts unless explicitly set
    if "disable" not in kwargs:
        kwargs["disable"] = False
    return _tqdm(total=total, desc=desc, **kwargs)


def progress(iterable: Iterable[T], total: int | None = None, desc: str | None = None, **kwargs) -> Iterable[T]:
    """Wrap an iterable with a progress indicator.

    Returns a generator that yields the original items while updating
    the progress bar. Closes the bar on completion.
    """

    if _tqdm is None:
        # Fallback: just yield items (no output), honor total via dummy bar
        bar = _DummyBar(total=total, desc=desc)

        def _gen() -> Iterator[T]:
            for item in iterable:
                bar.update(1)
                yield item
            bar.close()

        return _gen()

    bar = _tqdm(iterable, total=total, desc=desc, **({"disable": False} | kwargs))
    return bar  # tqdm itself is an iterator


@contextmanager
def track(total: int, desc: str | None = None, **kwargs) -> ContextManager[object]:
    """Context manager yielding a bar with `update(n)` for manual progress."""

    bar = _make_bar(total=total, desc=desc, **kwargs)
    try:
        yield bar
    finally:
        bar.close()


def progress_wrap(desc: str | None = None, total: int | None = None) -> Callable[[Callable[..., Iterable[T]]], Callable[..., Iterable[T]]]:
    """Decorator for generator functions: update progress on each yield.

    If `total` is None, the bar displays indeterminate progress when tqdm
    is available.
    """

    def _decorator(fn: Callable[..., Iterable[T]]) -> Callable[..., Iterable[T]]:
        def _wrapped(*args, **kwargs) -> Iterable[T]:
            bar = _make_bar(total=total, desc=desc)
            try:
                for item in fn(*args, **kwargs):
                    bar.update(1)
                    yield item
            finally:
                bar.close()

        return _wrapped

    return _decorator

