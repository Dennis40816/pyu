"""Concurrency utilities (core layer).

Includes retry policy/decorator, timeouts, and limited gather helpers.
"""

from __future__ import annotations

import asyncio
import math
import random
import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, AsyncContextManager, Callable, ContextManager, Coroutine, Iterable, Iterator, TypeVar

T = TypeVar("T")


@dataclass
class RetryPolicy:
    max_attempts: int = 3
    backoff: float = 0.5
    max_backoff: float = 8.0
    jitter: float = 0.1
    retry_on: tuple[type[Exception], ...] = (Exception,)


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


def retry(policy: RetryPolicy | None = None) -> Callable[[Callable[..., T]], Callable[..., T]]:
    pol = policy or RetryPolicy()

    def _decorator(fn: Callable[..., T]) -> Callable[..., T]:
        def _wrapped(*args, **kwargs) -> T:
            return retry_call(fn, *args, policy=pol, **kwargs)

        return _wrapped

    return _decorator


def retry_call(fn: Callable[..., T], *args, policy: RetryPolicy | None = None, **kwargs) -> T:
    pol = policy or RetryPolicy()
    attempt = 0
    while True:
        try:
            return fn(*args, **kwargs)
        except pol.retry_on as e:
            attempt += 1
            if attempt >= pol.max_attempts:
                raise
            # exponential backoff with jitter
            base = min(pol.max_backoff, pol.backoff * (2 ** (attempt - 1)))
            jitter = random.uniform(-pol.jitter, pol.jitter) * base
            _sleep(max(0.0, base + jitter))


@contextmanager
def timeout(seconds: float) -> ContextManager[None]:
    """Best-effort timeout context.

    Note: This context is non-preemptive on some platforms (e.g., Windows)
    and should not be relied upon to interrupt blocking system calls.
    Prefer `run_with_timeout` or `asyncio.timeout` for strong guarantees.
    """

    start = time.monotonic()
    try:
        yield None
    finally:
        elapsed = time.monotonic() - start
        if elapsed > seconds:
            raise TimeoutError(f"Operation exceeded timeout: {elapsed:.2f}s > {seconds:.2f}s")


def run_with_timeout(fn: Callable[..., T], seconds: float, *args, **kwargs) -> T:
    """Run a function and enforce a timeout using asyncio event loop threads."""

    async def _runner() -> T:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, lambda: fn(*args, **kwargs))

    return asyncio.run(asyncio.wait_for(_runner(), timeout=seconds))


def async_timeout(seconds: float) -> AsyncContextManager[None]:
    """Return asyncio.timeout context manager (Python 3.12)."""

    return asyncio.timeout(seconds)


async def gather_limited(coros: Iterable[Coroutine[Any, Any, T]], limit: int = 10) -> list[T]:
    sem = asyncio.Semaphore(limit)

    async def _wrap(coro: Coroutine[Any, Any, T]) -> T:
        async with sem:
            return await coro

    tasks = [asyncio.create_task(_wrap(c)) for c in coros]
    results: list[T] = []
    for t in tasks:
        results.append(await t)
    return results


def shielded(coro: Coroutine[Any, Any, T]) -> Coroutine[Any, Any, T]:
    return asyncio.shield(coro)

