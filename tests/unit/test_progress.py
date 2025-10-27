"""Unit tests for sync progress utilities.

Covers iterator wrapping, manual tracking, decorator, and nesting.
"""

from __future__ import annotations

from typing import Iterable

from pyu import progress, track, progress_wrap


def test_progress_wraps_iterable_and_yields() -> None:
    data = list(range(5))
    out = list(progress(data, desc="wrap"))
    assert out == data


def test_track_manual_update_reaches_total_and_keeps_state() -> None:
    with track(total=3, desc="steps") as bar:
        bar.update(1)
        bar.update(2)
        # bar may be a tqdm or a dummy; both expose `.n`
        assert getattr(bar, "n", 0) == 3


def test_progress_wrap_decorator_on_generator() -> None:
    @progress_wrap(desc="gen", total=3)
    def gen(n: int) -> Iterable[int]:
        for i in range(n):
            yield i

    out = list(gen(3))
    assert out == [0, 1, 2]


def test_nested_track_and_progress() -> None:
    with track(total=2, desc="outer") as outer:
        for _ in progress(range(2), desc="inner"):
            outer.update(1)
    # Ensure the outer reached its total
    assert getattr(outer, "n", 0) == 2

