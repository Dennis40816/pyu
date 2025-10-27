"""Top-level package exports for the project template.

By re-exporting selected API functions here, consumers can simply
import pyu and access the public surface directly.
"""

from __future__ import annotations

from pyu.api import get_greeting
from pyu.api.fs_api import (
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
    "get_greeting",
    # FS utilities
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

__version__ = "1.0.0"
