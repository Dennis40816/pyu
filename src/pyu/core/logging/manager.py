"""Centralized logging manager for pyu (core layer).

Provides a minimal, consistent logging setup with a singleton manager
that avoids duplicate handlers and supports quick format switching.
Default format: "[%(levelname)s] (%(funcName)s): %(message)s".
"""

from __future__ import annotations

from dataclasses import dataclass
import logging as py_logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


DEFAULT_FORMAT = "[%(levelname)s] (%(funcName)s): %(message)s"


class LoggerManager:
    """Singleton logger manager to configure and manage handlers."""

    _instance: "LoggerManager | None" = None

    def __init__(self) -> None:
        self._logger = py_logging.getLogger("pyu")
        self._configured = False
        # Do not propagate to root to avoid duplicate outputs
        self._logger.propagate = False

    @classmethod
    def instance(cls) -> "LoggerManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def configure(self, level: int = py_logging.INFO, fmt: Optional[str] = None) -> py_logging.Logger:
        if not self._configured:
            self._logger.setLevel(level)
            # attach a console handler if none present
            if not any(isinstance(h, py_logging.StreamHandler) for h in self._logger.handlers):
                handler = py_logging.StreamHandler()
                formatter = py_logging.Formatter(fmt or DEFAULT_FORMAT)
                handler.setFormatter(formatter)
                self._logger.addHandler(handler)
            self._configured = True
        else:
            self._logger.setLevel(level)
            if fmt is not None:
                self.set_format(fmt)
        return self._logger

    def set_format(self, fmt: str) -> None:
        for h in self._logger.handlers:
            h.setFormatter(py_logging.Formatter(fmt))

    def add_file_handler(
        self,
        path: Path,
        *,
        rotate: bool = False,
        max_bytes: int = 10_000_000,
        backup_count: int = 3,
    ) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Avoid duplicate handlers for same file
        for h in self._logger.handlers:
            filename = getattr(h, "baseFilename", None)
            if filename and Path(filename) == path:
                return
        if rotate:
            fh = RotatingFileHandler(path, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8")
        else:
            fh = py_logging.FileHandler(path, encoding="utf-8")
        fh.setFormatter(py_logging.Formatter(DEFAULT_FORMAT))
        self._logger.addHandler(fh)

    # Thin wrappers with stacklevel so funcName shows the actual caller
    def _log(self, level: int, msg: str, *args, stacklevel: int = 5, **kwargs) -> None:
        # stacklevel tuned so that funcName reflects the external caller
        self._logger.log(level, msg, *args, stacklevel=stacklevel, **kwargs)

    def debug(self, msg: str, *args, **kwargs) -> None:
        self._log(py_logging.DEBUG, msg, *args, **kwargs)

    def info(self, msg: str, *args, **kwargs) -> None:
        self._log(py_logging.INFO, msg, *args, **kwargs)

    def warning(self, msg: str, *args, **kwargs) -> None:
        self._log(py_logging.WARNING, msg, *args, **kwargs)

    def error(self, msg: str, *args, **kwargs) -> None:
        self._log(py_logging.ERROR, msg, *args, **kwargs)

    def critical(self, msg: str, *args, **kwargs) -> None:
        self._log(py_logging.CRITICAL, msg, *args, **kwargs)


def configure_logger(level: int = py_logging.INFO, fmt: str | None = None) -> py_logging.Logger:
    return LoggerManager.instance().configure(level=level, fmt=fmt)


def set_log_format(fmt: str) -> None:
    LoggerManager.instance().set_format(fmt)


def add_file_handler(
    path: Path,
    rotate: bool = False,
    max_bytes: int = 10_000_000,
    backup_count: int = 3,
) -> None:
    LoggerManager.instance().add_file_handler(path, rotate=rotate, max_bytes=max_bytes, backup_count=backup_count)


def get_logger() -> py_logging.Logger:
    return LoggerManager.instance().configure()


def debug(msg: str, *args, **kwargs) -> None:
    LoggerManager.instance().debug(msg, *args, **kwargs)


def info(msg: str, *args, **kwargs) -> None:
    LoggerManager.instance().info(msg, *args, **kwargs)


def warning(msg: str, *args, **kwargs) -> None:
    LoggerManager.instance().warning(msg, *args, **kwargs)


def error(msg: str, *args, **kwargs) -> None:
    LoggerManager.instance().error(msg, *args, **kwargs)


def critical(msg: str, *args, **kwargs) -> None:
    LoggerManager.instance().critical(msg, *args, **kwargs)
