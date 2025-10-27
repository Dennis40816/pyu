"""Unit tests for HTTP utilities using urllib mocking."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Iterator
from unittest.mock import patch

from pyu import http_get, http_download, temp_dir


class _Resp:
    def __init__(self, data: bytes) -> None:
        self._bio = BytesIO(data)

    def read(self) -> bytes:
        return self._bio.read()

    def __enter__(self) -> "_Resp":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        return False


@patch("pyu.core.io.ops.urlopen")
def test_http_get_returns_bytes(mock_urlopen) -> None:  # type: ignore[no-untyped-def]
    mock_urlopen.return_value = _Resp(b"DATA")
    assert http_get("http://example.com") == b"DATA"


@patch("pyu.core.io.ops.urlopen")
def test_http_download_writes_file(mock_urlopen) -> None:  # type: ignore[no-untyped-def]
    mock_urlopen.return_value = _Resp(b"DATA")
    with temp_dir() as d:
        p = Path(d) / "x.bin"
        out = http_download("http://example.com", p)
        assert out == p
        assert out.read_bytes() == b"DATA"

