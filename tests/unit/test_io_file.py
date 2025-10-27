"""Unit tests for file I/O utilities (text/json, atomic)."""

from __future__ import annotations

from pathlib import Path

from pyu import (
    read_text,
    write_text_atomic,
    read_json,
    write_json_atomic,
    temp_dir,
)


def test_text_io_atomic() -> None:
    with temp_dir() as d:
        p = Path(d) / "a.txt"
        write_text_atomic(p, "hello", encoding="utf-8")
        assert read_text(p, encoding="utf-8") == "hello"


def test_json_io_atomic() -> None:
    with temp_dir() as d:
        p = Path(d) / "a.json"
        obj = {"a": 1, "b": [1, 2, 3]}
        write_json_atomic(p, obj)
        assert read_json(p) == obj

