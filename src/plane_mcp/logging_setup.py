"""Logging configuration. All logs go to STDERR — stdout is reserved for the
MCP stdio protocol, so writing logs there would corrupt the transport.

Control verbosity with PLANE_LOG_LEVEL (DEBUG, INFO, WARNING, ERROR).
Default INFO. Use DEBUG to see full request URLs and bodies.
"""

from __future__ import annotations

import logging
import os
import sys

_CONFIGURED = False

_COLORS = {
    "DEBUG": "\033[36m",    # cyan
    "INFO": "\033[32m",     # green
    "WARNING": "\033[33m",  # yellow
    "ERROR": "\033[31m",    # red
    "CRITICAL": "\033[41m",  # red background
}
_RESET = "\033[0m"
_DIM = "\033[90m"


class _ColorFormatter(logging.Formatter):
    def __init__(self, use_color: bool):
        super().__init__(datefmt="%H:%M:%S")
        self.use_color = use_color

    def format(self, record: logging.LogRecord) -> str:
        ts = self.formatTime(record, self.datefmt)
        level = record.levelname
        msg = record.getMessage()
        if record.exc_info:
            msg += "\n" + self.formatException(record.exc_info)
        if self.use_color:
            color = _COLORS.get(level, "")
            return f"{_DIM}{ts}{_RESET} {color}{level:<7}{_RESET} {msg}"
        return f"{ts} [plane-mcp] {level:<7} {msg}"


def _color_enabled() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("PLANE_LOG_COLOR", "").strip().lower() in ("0", "false", "no", "off"):
        return False
    return sys.stderr.isatty()


def setup_logging() -> logging.Logger:
    global _CONFIGURED
    logger = logging.getLogger("plane_mcp")
    if _CONFIGURED:
        return logger

    level_name = os.environ.get("PLANE_LOG_LEVEL", "INFO").strip().upper()
    level = getattr(logging, level_name, logging.INFO)

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_ColorFormatter(use_color=_color_enabled()))
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    _CONFIGURED = True
    return logger


def get_logger() -> logging.Logger:
    return setup_logging()
