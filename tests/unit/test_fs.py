"""Unit tests for filesystem utilities exposed by pyu.

These tests cover basic behaviors for joining paths, ensuring/clearing
directories, atomic file operations, and file discovery.
"""

from __future__ import annotations

from pathlib import Path

from pyu import (
    atomic_copy,
    atomic_write,
    clear_dir,
    ensure_dir,
    find_files,
    join_path,
    temp_dir,
)


def test_join_path_basic() -> None:
    p = join_path("a", "b", "c.txt")
    assert isinstance(p, Path)
    assert p.name == "c.txt"
    assert p.parent.as_posix().endswith("a/b")


def test_ensure_and_clear_dir() -> None:
    with temp_dir() as d:
        base = ensure_dir(join_path(d, "sub"))
        (base / "f1.txt").write_text("x", encoding="utf-8")
        (base / "f2.txt").write_text("y", encoding="utf-8")
        ensure_dir(base / "nested")
        (base / "nested" / "f3.txt").write_text("z", encoding="utf-8")

        clear_dir(base)

        assert base.exists() and base.is_dir()
        assert list(base.iterdir()) == []


def test_atomic_write_and_copy() -> None:
    with temp_dir() as d:
        dst = Path(d) / "file.txt"
        atomic_write(dst, "hello", mode="w", encoding="utf-8")
        assert dst.read_text(encoding="utf-8") == "hello"

        dst2 = Path(d) / "copy.txt"
        atomic_copy(dst, dst2)
        assert dst2.read_text(encoding="utf-8") == "hello"


def test_find_files() -> None:
    with temp_dir() as d:
        root = ensure_dir(join_path(d, "root"))
        (root / "a.txt").write_text("a", encoding="utf-8")
        ensure_dir(root / "sub")
        (root / "sub" / "b.txt").write_text("b", encoding="utf-8")
        (root / "sub" / "c.md").write_text("c", encoding="utf-8")

        txts = {p.name for p in find_files(root, "*.txt", recursive=True)}
        assert txts == {"a.txt", "b.txt"}

