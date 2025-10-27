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

### Changed
- Test harness: ensure `src` is importable and fix `project_root` in `tests/conftest.py` so `pytest -q` works from the repository root and `python -m pyu` resolves during integration tests.
