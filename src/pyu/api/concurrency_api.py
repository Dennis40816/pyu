"""Public API surface for concurrency utilities."""

from __future__ import annotations

from typing import Any, Coroutine, Iterable, Callable, TypeVar

from pyu.core.concurrency import (
    RetryPolicy as _RetryPolicy,
    retry as _retry,
    retry_call as _retry_call,
    timeout as _timeout,
    run_with_timeout as _run_with_timeout,
    async_timeout as _async_timeout,
    gather_limited as _gather_limited,
    shielded as _shielded,
)

T = TypeVar("T")

RetryPolicy = _RetryPolicy

__all__ = [
    "RetryPolicy",
    "retry",
    "retry_call",
    "timeout",
    "run_with_timeout",
    "async_timeout",
    "gather_limited",
    "shielded",
]


def retry(policy: RetryPolicy | None = None):  # type: ignore[override]
    return _retry(policy)


def retry_call(fn: Callable[..., T], *args, policy: RetryPolicy | None = None, **kwargs) -> T:  # type: ignore[override]
    return _retry_call(fn, *args, policy=policy, **kwargs)


def timeout(seconds: float):  # type: ignore[override]
    return _timeout(seconds)


def run_with_timeout(fn: Callable[..., T], seconds: float, *args, **kwargs) -> T:  # type: ignore[override]
    return _run_with_timeout(fn, seconds, *args, **kwargs)


def async_timeout(seconds: float):  # type: ignore[override]
    return _async_timeout(seconds)


async def gather_limited(coros: Iterable[Coroutine[Any, Any, T]], limit: int = 10) -> list[T]:  # type: ignore[override]
    return await _gather_limited(coros, limit)


def shielded(coro: Coroutine[Any, Any, T]) -> Coroutine[Any, Any, T]:  # type: ignore[override]
    return _shielded(coro)

