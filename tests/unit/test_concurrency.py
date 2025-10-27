"""Unit tests for concurrency utilities.

Tests cover retry behavior, run_with_timeout, async timeout, and gather.
"""

from __future__ import annotations

import asyncio
import time
from typing import Callable
from unittest.mock import patch

import pytest

from pyu import RetryPolicy, retry, retry_call, run_with_timeout, async_timeout, gather_limited


def test_retry_call_eventually_succeeds() -> None:
    calls = {"n": 0}

    def fn() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("fail")
        return "ok"

    policy = RetryPolicy(max_attempts=5, backoff=0.0, jitter=0.0, retry_on=(ValueError,))
    with patch("pyu.core.concurrency.ops._sleep", return_value=None) as _:
        assert retry_call(fn, policy=policy) == "ok"
    assert calls["n"] == 3


def test_run_with_timeout_raises() -> None:
    def slow() -> None:
        time.sleep(0.5)

    with pytest.raises(TimeoutError):
        run_with_timeout(slow, 0.1)


def test_async_timeout_expires() -> None:
    async def _coro():
        with pytest.raises(TimeoutError):
            async with async_timeout(0.05):
                await asyncio.sleep(0.5)

    asyncio.run(_coro())


def test_gather_limited_order() -> None:
    async def _coro():
        async def work(x: int) -> int:
            await asyncio.sleep(0.01)
            return x

        out = await gather_limited((work(i) for i in range(5)), limit=2)
        assert out == [0, 1, 2, 3, 4]

    asyncio.run(_coro())
