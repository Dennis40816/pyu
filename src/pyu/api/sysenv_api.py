"""Public API surface for system environment utilities."""

from __future__ import annotations

from typing import ContextManager

from pyu.core.sysenv import working_directory as _working_directory
from pyu.core.sysenv import temporary_env as _temporary_env
from pyu.core.sysenv import sys_path_append as _sys_path_append

__all__ = [
    "working_directory",
    "temporary_env",
    "sys_path_append",
]


def working_directory(path) -> ContextManager[None]:  # type: ignore[override]
    return _working_directory(path)


def temporary_env(new_env: dict[str, str]) -> ContextManager[None]:
    return _temporary_env(new_env)


def sys_path_append(path, prepend: bool = False) -> ContextManager[None]:  # type: ignore[override]
    return _sys_path_append(path, prepend=prepend)

