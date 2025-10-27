"""Public API surface for logging utilities.

Thin re-exports of the core logging manager for a stable external API.
Default format is "[%(levelname)s] (%(funcName)s): %(message)s".
"""

from __future__ import annotations

import logging as py_logging
from pathlib import Path

from pyu.core.logging import (
    configure_logger as _configure_logger,
    set_log_format as _set_log_format,
    add_file_handler as _add_file_handler,
    get_logger as _get_logger,
    debug as _debug,
    info as _info,
    warning as _warning,
    error as _error,
    critical as _critical,
)

__all__ = [
    "configure_logger",
    "set_log_format",
    "add_file_handler",
    "get_logger",
    "debug",
    "info",
    "warning",
    "error",
    "critical",
]


def configure_logger(level: int = py_logging.INFO, fmt: str | None = None) -> py_logging.Logger:
    return _configure_logger(level=level, fmt=fmt)


def set_log_format(fmt: str) -> None:
    _set_log_format(fmt)


def add_file_handler(path: Path, rotate: bool = False, max_bytes: int = 10_000_000, backup_count: int = 3) -> None:
    _add_file_handler(path, rotate=rotate, max_bytes=max_bytes, backup_count=backup_count)


def get_logger() -> py_logging.Logger:
    return _get_logger()


def debug(msg: str, *args, **kwargs) -> None:
    _debug(msg, *args, **kwargs)


def info(msg: str, *args, **kwargs) -> None:
    _info(msg, *args, **kwargs)


def warning(msg: str, *args, **kwargs) -> None:
    _warning(msg, *args, **kwargs)


def error(msg: str, *args, **kwargs) -> None:
    _error(msg, *args, **kwargs)


def critical(msg: str, *args, **kwargs) -> None:
    _critical(msg, *args, **kwargs)

