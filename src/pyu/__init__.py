"""Top-level package exports for the project template.

By re-exporting selected API functions here, consumers can simply
import pyu and access the public surface directly.
"""

from __future__ import annotations

from pyu.api import get_greeting
from pyu.api.fs_api import (
    PathLike,
    atomic_copy,
    atomic_replace,
    atomic_write,
    clear_dir,
    ensure_dir,
    find_files,
    join_path,
    resolve,
    temp_dir,
    temp_file,
)
from pyu.api.logging_api import (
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
from pyu.api.progress_api import (
    progress,
    track,
    progress_wrap,
)
from pyu.api.signals_api import (
    SignalContext,
    AsyncSignalContext,
)
from pyu.api.sysenv_api import (
    working_directory,
    temporary_env,
    sys_path_append,
)
from pyu.api.io_api import (
    read_text,
    write_text_atomic,
    read_json,
    write_json_atomic,
    http_get,
    http_download,
    aread_text,
    awrite_text_atomic,
    aread_json,
    awrite_json_atomic,
    ahttp_get,
    ahttp_download,
)
from pyu.api.concurrency_api import (
    RetryPolicy,
    retry,
    retry_call,
    timeout,
    run_with_timeout,
    async_timeout,
    gather_limited,
    shielded,
)

__all__ = [
    "get_greeting",
    # FS utilities
    "PathLike",
    "join_path",
    "ensure_dir",
    "resolve",
    "find_files",
    "atomic_write",
    "atomic_replace",
    "atomic_copy",
    "clear_dir",
    "temp_dir",
    "temp_file",
    # logging utilities
    "configure_logger",
    "set_log_format",
    "add_file_handler",
    "get_logger",
    "debug",
    "info",
    "warning",
    "error",
    "critical",
    # progress utilities (sync)
    "progress",
    "track",
    "progress_wrap",
    # signals
    "SignalContext",
    "AsyncSignalContext",
    # sysenv
    "working_directory",
    "temporary_env",
    "sys_path_append",
    # io
    "read_text",
    "write_text_atomic",
    "read_json",
    "write_json_atomic",
    "http_get",
    "http_download",
    "aread_text",
    "awrite_text_atomic",
    "aread_json",
    "awrite_json_atomic",
    "ahttp_get",
    "ahttp_download",
    # concurrency
    "RetryPolicy",
    "retry",
    "retry_call",
    "timeout",
    "run_with_timeout",
    "async_timeout",
    "gather_limited",
    "shielded",
]

__version__ = "1.0.0"

# Initialize default logger on import with minimal format.
configure_logger()
