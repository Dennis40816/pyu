"""I/O utilities (core layer).

Provides atomic file text/JSON helpers and simple HTTP get/download
using the standard library. Async equivalents use asyncio.to_thread.
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any
from urllib.request import urlopen

from pyu.core.fs import atomic_write, atomic_replace, PathLike

JSONType = Any


def _to_path(p: PathLike) -> Path:
    return p if isinstance(p, Path) else Path(p)


# ---------- File I/O (sync)


def read_text(path: PathLike, encoding: str = "utf-8") -> str:
    return _to_path(path).read_text(encoding=encoding)


def write_text_atomic(path: PathLike, text: str, encoding: str = "utf-8") -> None:
    atomic_write(path, text, mode="w", encoding=encoding)


def read_json(path: PathLike, encoding: str = "utf-8") -> JSONType:
    return json.loads(read_text(path, encoding=encoding))


def write_json_atomic(path: PathLike, obj: JSONType, encoding: str = "utf-8", indent: int = 2) -> None:
    text = json.dumps(obj, ensure_ascii=False, indent=indent)
    write_text_atomic(path, text, encoding=encoding)


# ---------- HTTP (sync)


def http_get(url: str, timeout: float = 10.0) -> bytes:
    with urlopen(url, timeout=timeout) as resp:  # nosec - standard lib
        return resp.read()


def http_download(url: str, dst: PathLike, timeout: float = 30.0) -> Path:
    dest = _to_path(dst)
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = http_get(url, timeout=timeout)
    # Write to a temp then replace atomically
    atomic_write(dest, data, mode="wb")
    return dest


# ---------- Async equivalents via to_thread


async def aread_text(path: PathLike, encoding: str = "utf-8") -> str:
    return await asyncio.to_thread(read_text, path, encoding)


async def awrite_text_atomic(path: PathLike, text: str, encoding: str = "utf-8") -> None:
    await asyncio.to_thread(write_text_atomic, path, text, encoding)


async def aread_json(path: PathLike, encoding: str = "utf-8") -> JSONType:
    return await asyncio.to_thread(read_json, path, encoding)


async def awrite_json_atomic(path: PathLike, obj: JSONType, encoding: str = "utf-8", indent: int = 2) -> None:
    await asyncio.to_thread(write_json_atomic, path, obj, encoding, indent)


async def ahttp_get(url: str, timeout: float = 10.0) -> bytes:
    return await asyncio.to_thread(http_get, url, timeout)


async def ahttp_download(url: str, dst: PathLike, timeout: float = 30.0) -> Path:
    return await asyncio.to_thread(http_download, url, dst, timeout)

