"""Public API surface for filesystem utilities.

This module re-exports stable functions from the core FS package so
consumers can import them via `pyu.api.fs_api` (or top-level re-exports
if provided).
"""

from __future__ import annotations

from pathlib import Path
from typing import ContextManager

from pyu.core.fs import (
    PathLike,
    atomic_copy,
    atomic_replace,
    atomic_write,
    clear_dir,
    ensure_dir,
    find_files,
    join_path,
    resolve,
    temp_dir,
    temp_file,
)

__all__ = [
    "PathLike",
    "join_path",
    "ensure_dir",
    "resolve",
    "find_files",
    "atomic_write",
    "atomic_replace",
    "atomic_copy",
    "clear_dir",
    "temp_dir",
    "temp_file",
]

