"""Filesystem utilities (core layer).

This module provides cross-platform path helpers, safe atomic file
operations, and temporary resource context managers. All public
functions accept and return `pathlib.Path` values for consistency.

Design notes:
- Path-only: inputs are normalized to `Path` and outputs are `Path`.
- Atomic writes: write to a temp file in the same directory, then
  replace. This provides all-or-nothing semantics on most platforms.
- Side effects are scoped via context managers where relevant.
"""

from __future__ import annotations

from contextlib import contextmanager, suppress as contextlib_suppress
import os
from pathlib import Path
import shutil
import tempfile
from typing import ContextManager


PathLike = str | os.PathLike[str] | Path


def _to_path(p: PathLike) -> Path:
    """Normalize input into a `Path` without resolving."""

    return p if isinstance(p, Path) else Path(p)


def join_path(base: PathLike, *others: PathLike) -> Path:
    """Join path components in a cross-platform way.

    This function does not resolve to an absolute path; callers can
    call `.resolve()` explicitly when needed.
    """

    b = _to_path(base)
    parts: list[PathLike] = list(others)
    return b.joinpath(*parts)


def ensure_dir(path: PathLike) -> Path:
    """Create a directory if it does not exist and return it as `Path`."""

    p = _to_path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def resolve(path: PathLike) -> Path:
    """Return an absolute, normalized `Path` without requiring existence."""

    return _to_path(path).resolve(strict=False)


def find_files(root: PathLike, pattern: str, recursive: bool = True) -> list[Path]:
    """Find files under `root` matching a glob `pattern`.

    - When `recursive=True`, the pattern is applied via `Path.rglob`.
    - Otherwise, `Path.glob` is used.
    - Directories are excluded from the result; only files are returned.
    """

    r = _to_path(root)
    iterator = r.rglob(pattern) if recursive else r.glob(pattern)
    return [p for p in iterator if p.is_file()]


def atomic_replace(src: PathLike, dst: PathLike) -> None:
    """Atomically replace `dst` with `src`.

    Both paths should point to the same filesystem for best atomicity.
    """

    s = _to_path(src)
    d = _to_path(dst)
    s.replace(d)


def atomic_write(
    path: PathLike,
    data: str | bytes,
    mode: str = "w",
    encoding: str = "utf-8",
) -> None:
    """Write text/bytes to `path` atomically using a temporary file.

    - Creates a temporary file in the same directory as the destination.
    - Writes the payload and fsyncs the temp file before replacing.
    - Replaces the destination using `Path.replace`.
    """

    dest = _to_path(path)
    parent = dest.parent
    parent.mkdir(parents=True, exist_ok=True)

    # Suffix mirrors destination to improve tooling hints.
    fd, tmp_name = tempfile.mkstemp(prefix=".pyu_tmp_", suffix=dest.suffix, dir=parent)
    tmp_path = Path(tmp_name)
    try:
        if "b" in mode:
            if isinstance(data, str):
                raise TypeError("binary mode requires bytes data")
            with os.fdopen(fd, "wb", closefd=True) as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        else:
            if isinstance(data, bytes):
                raise TypeError("text mode requires str data")
            with os.fdopen(fd, "w", encoding=encoding, closefd=True) as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        tmp_path.replace(dest)
    except Exception:
        # Best-effort cleanup if something fails before replace.
        with contextlib_suppress(Exception):
            tmp_path.unlink(missing_ok=True)
        raise


def atomic_copy(src: PathLike, dst: PathLike) -> None:
    """Copy `src` to `dst` in an atomic, all-or-nothing fashion.

    The copy is first written to a temporary file in the destination
    directory, then replaced into place.
    """

    source = _to_path(src)
    dest = _to_path(dst)
    dest.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp_name = tempfile.mkstemp(prefix=".pyu_tmp_cp_", suffix=dest.suffix, dir=dest.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb", closefd=True) as f:
            with source.open("rb") as rf:
                shutil.copyfileobj(rf, f)
            f.flush()
            os.fsync(f.fileno())
        tmp_path.replace(dest)
    except Exception:
        with contextlib_suppress(Exception):
            tmp_path.unlink(missing_ok=True)
        raise


def clear_dir(path: PathLike, missing_ok: bool = True) -> None:
    """Remove all contents of a directory but keep the directory itself.

    - When `missing_ok=True` and the directory does not exist, do nothing.
    - Symlinks within the directory are removed as links (not followed).
    """

    p = _to_path(path)
    if not p.exists():
        if missing_ok:
            return
        raise FileNotFoundError(p)
    if not p.is_dir():
        raise NotADirectoryError(p)

    for entry in p.iterdir():
        try:
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry)
            else:
                entry.unlink(missing_ok=True)
        except PermissionError:
            # Retry on Windows when files may be temporarily locked.
            # Last-chance: change permissions and attempt again.
            try:
                os.chmod(entry, 0o700)
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(entry)
                else:
                    entry.unlink(missing_ok=True)
            except Exception:
                raise


@contextmanager
def temp_dir(prefix: str = "pyu_") -> ContextManager[Path]:
    """Create and yield a temporary directory as `Path`, auto-cleanup on exit."""

    td = tempfile.TemporaryDirectory(prefix=prefix)
    try:
        yield Path(td.name)
    finally:
        td.cleanup()


@contextmanager
def temp_file(suffix: str = "", prefix: str = "pyu_") -> ContextManager[Path]:
    """Create a temporary file and yield its `Path`, remove on exit if it exists."""

    fd, name = tempfile.mkstemp(prefix=prefix, suffix=suffix)
    os.close(fd)
    p = Path(name)
    try:
        yield p
    finally:
        with contextlib_suppress(Exception):
            p.unlink(missing_ok=True)

