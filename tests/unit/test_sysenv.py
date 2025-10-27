"""Unit tests for system environment utilities.

Covers working_directory, temporary_env, and sys_path_append.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from pyu import working_directory, temporary_env, sys_path_append
from pyu import temp_dir


def test_working_directory_switch_and_restore() -> None:
    here = Path.cwd()
    with temp_dir() as d:
        with working_directory(d):
            assert Path.cwd() == Path(d)
    assert Path.cwd() == here


def test_temporary_env_sets_and_restores() -> None:
    key = "PYU_TEST_ENV"
    assert key not in os.environ
    with temporary_env({key: "VALUE"}):
        assert os.environ.get(key) == "VALUE"
    assert key not in os.environ


def test_sys_path_append_and_restore() -> None:
    with temp_dir() as d:
        p = str(Path(d))
        assert p not in sys.path
        with sys_path_append(p):
            assert p in sys.path
        assert p not in sys.path

