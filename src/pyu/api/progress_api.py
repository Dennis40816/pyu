"""Public API surface for progress utilities (sync)."""

from __future__ import annotations

from typing import Iterable, TypeVar, ContextManager, Callable

from pyu.core.progress import progress as _progress, track as _track, progress_wrap as _progress_wrap

T = TypeVar("T")

__all__ = ["progress", "track", "progress_wrap"]


def progress(iterable: Iterable[T], total: int | None = None, desc: str | None = None, **kwargs) -> Iterable[T]:
    return _progress(iterable, total=total, desc=desc, **kwargs)


def track(total: int, desc: str | None = None, **kwargs) -> ContextManager[object]:
    return _track(total=total, desc=desc, **kwargs)


def progress_wrap(desc: str | None = None, total: int | None = None) -> Callable:
    return _progress_wrap(desc=desc, total=total)

