# Changelog

## [1.0.0] - Unreleased

### Added
- Core FS utilities under `pyu.core.fs` (implementation in `core/fs/ops.py`, re-export via `core/fs/__init__.py`):
  - Path helpers: `join_path`, `ensure_dir`, `resolve`, `find_files`
  - Atomic ops: `atomic_write`, `atomic_replace`, `atomic_copy`
  - Directory ops: `clear_dir`
  - Temp contexts: `temp_dir`, `temp_file`
- Public API exposure of FS utilities via `pyu.api.fs_api` and top-level re-exports in `pyu.__init__`.
- Unit tests for FS utilities (`tests/unit/test_fs.py`).
- Logging module: `LoggerManager` with default minimal format, file/rotating handler support, and thin wrappers (`debug/info/warning/error/critical`) with correct stacklevel.
- Public logging API via `pyu.api.logging_api` and top-level re-exports; default logger auto-configured on `pyu` import.
- Unit tests for logging (`tests/unit/test_logging.py`).
- Progress (sync) utilities under `pyu.core.progress` with public API re-exports:
  - `progress(iterable, total=None, desc=None, **kwargs)`
  - `track(total, desc=None, **kwargs)` (context manager yielding bar with `update(n)`)
  - `progress_wrap(desc=None, total=None)` (decorator for generators)
  - Fallback to a minimal in-memory bar when `tqdm` is not available.
- Unit tests for progress (`tests/unit/test_progress.py`).
- Signals utilities under `pyu.core.signals`:
  - `SignalContext`: raises `KeyboardInterrupt` on SIGINT; nestable and restores previous handler
  - `AsyncSignalContext`: cancels current task on SIGINT; uses loop signal handlers when available and falls back on Windows
- Public signals API via `pyu.api.signals_api` and top-level re-exports.
- Unit tests for signals (`tests/unit/test_signals.py`).
- SysEnv utilities under `pyu.core.sysenv`:
  - `working_directory`, `temporary_env`, `sys_path_append`
  - Public API via `pyu.api.sysenv_api` and top-level re-exports
  - Unit tests (`tests/unit/test_sysenv.py`)
- IO utilities under `pyu.core.io`:
  - File: `read_text`, `write_text_atomic`, `read_json`, `write_json_atomic`
  - HTTP: `http_get`, `http_download`
  - Async equivalents via `asyncio.to_thread`
  - Public API via `pyu.api.io_api` and top-level re-exports
  - Unit tests (`tests/unit/test_io_file.py`, `tests/unit/test_io_http.py`)
- Concurrency utilities under `pyu.core.concurrency`:
  - `RetryPolicy`, `retry`, `retry_call`, `timeout`, `run_with_timeout`, `async_timeout`, `gather_limited`, `shielded`
  - Public API via `pyu.api.concurrency_api` and top-level re-exports
  - Unit tests (`tests/unit/test_concurrency.py`)

### Changed
- Test harness: ensure `src` is importable and fix `project_root` in `tests/conftest.py` so `pytest -q` works from the repository root and `python -m pyu` resolves during integration tests.
- README: major rewrite with comprehensive 0/1/2 chapters, usage examples for Logging/Progress/FS, quickstart and testing instructions, and up-to-date structure.
- Progress: require `tqdm` and apply prettier defaults (dynamic_ncols, smoothing, mininterval, custom bar format, leave=False) for improved CLI rendering.
- Dependencies: add `tqdm` as a required dependency; add `dev` extras (pytest/black/ruff) for local tooling.
- README: add usage snippets for SysEnv, IO (file+http), and Concurrency.
