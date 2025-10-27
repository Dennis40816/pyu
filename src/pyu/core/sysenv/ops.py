"""System environment utilities (core layer).

Provides context managers for working directory, environment variables,
and temporary sys.path modifications. All side effects are scoped and
properly restored on exit.
"""

from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import ContextManager, Iterator

PathLike = str | os.PathLike[str] | Path


def _to_path(p: PathLike) -> Path:
    return p if isinstance(p, Path) else Path(p)


@contextmanager
def working_directory(path: PathLike) -> ContextManager[None]:
    """Temporarily change the current working directory.

    The previous working directory is restored when the context exits.
    """

    target = _to_path(path)
    prev = Path.cwd()
    os.chdir(target)
    try:
        yield None
    finally:
        os.chdir(prev)


@contextmanager
def temporary_env(new_env: dict[str, str]) -> ContextManager[None]:
    """Temporarily set or override environment variables.

    Restores previous values (or unsets variables that did not exist)
    when the context exits.
    """

    prev: dict[str, str | None] = {k: os.environ.get(k) for k in new_env}
    os.environ.update(new_env)
    try:
        yield None
    finally:
        for k, v in prev.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@contextmanager
def sys_path_append(path: PathLike, prepend: bool = False) -> ContextManager[None]:
    """Temporarily add a path to sys.path (append or prepend)."""

    p = str(_to_path(path).resolve())
    if prepend:
        sys.path.insert(0, p)
        index = 0
    else:
        sys.path.append(p)
        index = len(sys.path) - 1
    try:
        yield None
    finally:
        # Remove the same entry if it still exists at any position
        try:
            sys.path.remove(p)
        except ValueError:
            pass

