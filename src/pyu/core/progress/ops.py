"""Progress utilities (core layer, sync only for MVP).

Provides progress helpers built on top of `tqdm.auto` with sensible
defaults for a pleasant CLI display.

APIs:
- progress(iterable, total=None, desc=None, **kwargs)
- track(total, desc=None, **kwargs) -> context manager yielding a bar with update(n)
- progress_wrap(desc=None, total=None) -> decorator for generator functions
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import ContextManager, Iterable, Callable, Iterator, TypeVar

T = TypeVar("T")

from tqdm.auto import tqdm as _tqdm  # type: ignore


def _merge_defaults(kwargs: dict) -> dict:
    defaults = {
        "dynamic_ncols": True,
        "smoothing": 0.05,
        "mininterval": 0.1,
        "leave": False,
        # tqdm default bar_format is often fine; keep explicit modern template
        "bar_format": "{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}{postfix}]",
        # Never force-disable by default; let tqdm.auto detect environment
    }
    merged = defaults | kwargs
    return merged


def _make_bar(total: int | None, desc: str | None, **kwargs):
    return _tqdm(total=total, desc=desc, **_merge_defaults(kwargs))


def progress(iterable: Iterable[T], total: int | None = None, desc: str | None = None, **kwargs) -> Iterable[T]:
    """Wrap an iterable with a progress indicator.

    Returns a generator that yields the original items while updating
    the progress bar. Closes the bar on completion.
    """

    bar = _tqdm(iterable, total=total, desc=desc, **_merge_defaults(kwargs))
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
