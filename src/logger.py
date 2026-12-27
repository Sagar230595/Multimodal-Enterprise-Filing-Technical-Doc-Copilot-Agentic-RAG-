"""
Centralized Logging Module (src/logger.py)

Provides a consistent, modular logger factory used across ingestion, retrieval,
LangGraph orchestration, FastAPI backend, Streamlit UI, and evaluation scripts.

Features:
    - Creates a timestamped log file per run inside ``logs/``
    - Logs simultaneously to file (detailed DEBUG+) and console (INFO+)
    - Prevents duplicate handlers when modules are imported multiple times
    - Uses RotatingFileHandler to avoid unbounded disk usage
    - Wrapped in explicit error handling so logging setup failures degrade safely
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Project root resolved relative to this file: src/logger.py -> repo root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"

# Shared log filename per Python process session
SESSION_LOG_FILE = LOGS_DIR / f"copilot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

LOG_FORMAT = (
    "[%(asctime)s] | %(levelname)-8s | %(name)s | "
    "%(filename)s:%(lineno)d | %(funcName)s() | %(message)s"
)
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

MAX_LOG_BYTES = 10 * 1024 * 1024  # 10 MB per log file
BACKUP_COUNT = 5                  # Keep 5 rotated backup files


def _ensure_logs_dir(logs_dir: Path) -> Path:
    """Ensure the logs directory exists and return its path."""
    try:
        logs_dir.mkdir(parents=True, exist_ok=True)
        return logs_dir
    except OSError as exc:
        print(
            f"[LOGGER WARNING] Could not create log directory {logs_dir}: {exc}",
            file=sys.stderr,
        )
        raise


def _parse_log_level(level: int | str) -> int:
    """Convert a string or integer log level into a valid ``logging`` constant."""
    if isinstance(level, int):
        return level
    resolved = logging.getLevelName(level.upper())
    if isinstance(resolved, int):
        return resolved
    return logging.INFO

def get_logger(
    name: str = "copilot",
    log_level: int | str = logging.INFO,
    log_file: Path | None = None,
    enable_console: bool = True,
) -> logging.Logger:
    """Return a configured logger instance with rotating file and console handlers.

    Args:
        name: Logical logger name (typically ``__name__``).
        log_level: Console log level (e.g., ``logging.INFO`` or ``"DEBUG"``).
        log_file: Optional explicit path for the log file. Defaults to the
            process-wide ``SESSION_LOG_FILE`` inside ``logs/``.
        enable_console: Whether to also emit formatted logs to ``sys.stdout``.

    Returns:
        Configured ``logging.Logger`` instance without duplicate handlers.
    """
    logger = logging.getLogger(name)
    resolved_level = _parse_log_level(log_level)

    # Logger level stays DEBUG so the file handler captures full diagnostics
    # while the console handler respects the caller-requested threshold.
    logger.setLevel(min(logging.DEBUG, resolved_level))
    logger.propagate = False
 
    if logger.handlers:
        return logger

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)
    target_log_file = Path(log_file) if log_file is not None else SESSION_LOG_FILE

    # 1. Rotating file handler (degrades gracefully if disk is read-only)
    try:
        _ensure_logs_dir(target_log_file.parent)
        file_handler = RotatingFileHandler(
            filename=target_log_file,
            maxBytes=MAX_LOG_BYTES,
            backupCount=BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError as exc:
        print(
            f"[LOGGER WARNING] File logging disabled for '{name}': {exc}",
            file=sys.stderr,
        )

    # 2. Optional console stream handler
    if enable_console:
        try:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(resolved_level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        except Exception as exc:
            print(
                f"[LOGGER WARNING] Console logging disabled for '{name}': {exc}",
                file=sys.stderr,
            )

    return logger


# Convenience module-level default logger
logger = get_logger("copilot")

# if __name__== "__main__":
#     # Quick test of logger functionality
#     test_logger = get_logger("test_logger", log_level="DEBUG")
#     test_logger.debug("This is a DEBUG message.")
#     test_logger.info("This is an INFO message.")
#     test_logger.warning("This is a WARNING message.")
#     test_logger.error("This is an ERROR message.")
#     test_logger.critical("This is a CRITICAL message.")
