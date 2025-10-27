"""Shared fixtures for pyu tests."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
import os
from typing import Callable

import pytest

# Ensure local `src` is importable when running tests from repo root
_SRC_PATH = (Path(__file__).resolve().parents[1] / "src").resolve()
if str(_SRC_PATH) not in sys.path:
    sys.path.insert(0, str(_SRC_PATH))


@pytest.fixture
def sample_name() -> str:
    """Provide a reusable name for greeting-related tests."""

    return "World"


@pytest.fixture
def project_root() -> Path:
    """Return the absolute path to the project root (repo root)."""

    # tests/ is directly under the repository root.
    return Path(__file__).resolve().parents[1]


@pytest.fixture
def cli_runner(
    project_root: Path,
) -> Callable[..., subprocess.CompletedProcess[str]]:
    """Run the CLI via python -m pyu and capture its output."""

    def _run(*args: str) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, "-m", "pyu", *args]
        env = os.environ.copy()
        src_path = str(project_root / "src")
        env["PYTHONPATH"] = (
            src_path
            if not env.get("PYTHONPATH")
            else f"{src_path}{os.pathsep}{env['PYTHONPATH']}"
        )
        return subprocess.run(
            command,
            cwd=project_root,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )

    return _run

