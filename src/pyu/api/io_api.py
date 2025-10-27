"""Public API surface for I/O utilities (file + http)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pyu.core.io import (
    read_text as _read_text,
    write_text_atomic as _write_text_atomic,
    read_json as _read_json,
    write_json_atomic as _write_json_atomic,
    http_get as _http_get,
    http_download as _http_download,
    aread_text as _aread_text,
    awrite_text_atomic as _awrite_text_atomic,
    aread_json as _aread_json,
    awrite_json_atomic as _awrite_json_atomic,
    ahttp_get as _ahttp_get,
    ahttp_download as _ahttp_download,
)

JSONType = Any

__all__ = [
    "read_text",
    "write_text_atomic",
    "read_json",
    "write_json_atomic",
    "http_get",
    "http_download",
    "aread_text",
    "awrite_text_atomic",
    "aread_json",
    "awrite_json_atomic",
    "ahttp_get",
    "ahttp_download",
]


def read_text(path, encoding: str = "utf-8") -> str:  # type: ignore[override]
    return _read_text(path, encoding)


def write_text_atomic(path, text: str, encoding: str = "utf-8") -> None:  # type: ignore[override]
    return _write_text_atomic(path, text, encoding)


def read_json(path, encoding: str = "utf-8") -> JSONType:  # type: ignore[override]
    return _read_json(path, encoding)


def write_json_atomic(path, obj: JSONType, encoding: str = "utf-8", indent: int = 2) -> None:  # type: ignore[override]
    return _write_json_atomic(path, obj, encoding, indent)


def http_get(url: str, timeout: float = 10.0) -> bytes:
    return _http_get(url, timeout)


def http_download(url: str, dst, timeout: float = 30.0):  # type: ignore[override]
    return _http_download(url, dst, timeout)


async def aread_text(path, encoding: str = "utf-8") -> str:  # type: ignore[override]
    return await _aread_text(path, encoding)


async def awrite_text_atomic(path, text: str, encoding: str = "utf-8") -> None:  # type: ignore[override]
    await _awrite_text_atomic(path, text, encoding)


async def aread_json(path, encoding: str = "utf-8") -> JSONType:  # type: ignore[override]
    return await _aread_json(path, encoding)


async def awrite_json_atomic(path, obj: JSONType, encoding: str = "utf-8", indent: int = 2) -> None:  # type: ignore[override]
    await _awrite_json_atomic(path, obj, encoding, indent)


async def ahttp_get(url: str, timeout: float = 10.0) -> bytes:
    return await _ahttp_get(url, timeout)


async def ahttp_download(url: str, dst, timeout: float = 30.0):  # type: ignore[override]
    return await _ahttp_download(url, dst, timeout)

