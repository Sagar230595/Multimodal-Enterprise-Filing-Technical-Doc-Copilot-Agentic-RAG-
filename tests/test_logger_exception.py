"""
Smoke tests for Stage 0 foundation modules: src/logger.py and src/exception.py.
"""

from __future__ import annotations

import logging
from pathlib import Path

from src.exception import (
    AccessDeniedError,
    CopilotBaseException,
    IngestionError,
    RetrievalError,
)
from src.logger import get_logger


def test_logger_writes_to_file(tmp_path: Path) -> None:
    log_file = tmp_path / "test_copilot.log"
    logger = get_logger(
        name="test_logger_unique",
        log_level=logging.INFO,
        log_file=log_file,
    )
    logger.info("Stage 0 logger verification message")
    for handler in logger.handlers:
        handler.flush()

    assert log_file.exists()
    content = log_file.read_text(encoding="utf-8")
    assert "Stage 0 logger verification message" in content
    assert "INFO" in content


def test_logger_avoids_duplicate_handlers(tmp_path: Path) -> None:
    log_file = tmp_path / "dedup.log"
    logger_a = get_logger(name="test_dedup_logger", log_file=log_file)
    handler_count = len(logger_a.handlers)
    logger_b = get_logger(name="test_dedup_logger", log_file=log_file)

    assert logger_a is logger_b
    assert len(logger_b.handlers) == handler_count


def test_custom_exception_captures_location_and_context() -> None:
    try:
        1 / 0
    except ZeroDivisionError as exc:
        custom_exc = IngestionError(
            exc,
            context={"doc_id": "AAPL_10K_2025", "page_number": 42},
        )

    assert isinstance(custom_exc, CopilotBaseException)
    detail = str(custom_exc)
    assert "test_logger_exception.py" in detail
    assert "AAPL_10K_2025" in detail
    assert "ZeroDivisionError" in detail

    payload = custom_exc.to_dict()
    assert payload["error_type"] == "IngestionError"
    assert payload["cause_type"] == "ZeroDivisionError"
    assert payload["status_code"] == 500
    assert payload["context"]["page_number"] == 42


def test_domain_exception_status_codes() -> None:
    denied = AccessDeniedError("Role 'analyst_jr' cannot read restricted filing.")
    assert denied.status_code == 403

    ret_err = RetrievalError("Qdrant connection timeout")
    assert ret_err.status_code == 502
