"""Core logging public surface (re-exports)."""

from __future__ import annotations

from .manager import (
    configure_logger,
    set_log_format,
    add_file_handler,
    get_logger,
    debug,
    info,
    warning,
    error,
    critical,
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

