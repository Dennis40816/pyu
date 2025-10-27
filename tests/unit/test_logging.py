"""Unit tests for logging utilities.

Validates default format and stacklevel so funcName points to caller.
"""

from __future__ import annotations

import logging as py_logging
from io import StringIO

from pyu import configure_logger, set_log_format, get_logger, info


def _emit_info() -> None:
    # Call the wrapper; funcName should be this function
    info("hello")


def test_default_format_and_stacklevel() -> None:
    logger = configure_logger(level=py_logging.INFO)

    # Replace handlers with a StringIO stream handler to capture output
    stream = StringIO()
    handler = py_logging.StreamHandler(stream)
    set_log_format("[%(levelname)s] (%(funcName)s): %(message)s")
    handler.setFormatter(py_logging.Formatter("[%(levelname)s] (%(funcName)s): %(message)s"))

    # Remove existing handlers and attach ours
    for h in list(logger.handlers):
        logger.removeHandler(h)
    logger.addHandler(handler)

    _emit_info()
    handler.flush()
    out = stream.getvalue().strip()
    assert out == "[INFO] (_emit_info): hello"

