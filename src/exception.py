"""
Custom Exception Hierarchy (src/exception.py)

Provides structured, traceable exceptions that automatically capture:
    - Exact script filename
    - Exact line number where the error occurred
    - Function name and original exception type/message
    - Optional context dictionary (e.g., doc_id, page_number, query)

Also defines domain-specific subclasses so API routes, ingestion pipelines,
retrievers, and LangGraph nodes can handle errors precisely instead of catching
opaque generic exceptions.
"""

from __future__ import annotations

import sys
import traceback
from types import TracebackType
from typing import Any


def format_error_detail(
    error_message: str | BaseException,
    error_detail: type[sys] | Any = sys,
    context: dict[str, Any] | None = None,
) -> str:
    """Build a detailed diagnostic error string including file name and line number.

    Args:
        error_message: The original error message or exception instance.
        error_detail: Typically the ``sys`` module (used to call ``exc_info()``).
        context: Optional key-value metadata to aid debugging (e.g., ``doc_id``).

    Returns:
        Formatted error message string suitable for logs and API error payloads.
    """
    try:
        exc_type, exc_value, exc_tb = error_detail.exc_info()
    except Exception:
        exc_type, exc_value, exc_tb = None, None, None

    file_name = "<unknown>"
    line_no = -1
    func_name = "<unknown>"

    if isinstance(exc_tb, TracebackType):
        # Walk to the deepest traceback frame where the failure originated
        tb = exc_tb
        while tb.tb_next is not None:
            tb = tb.tb_next
        file_name = tb.tb_frame.f_code.co_filename
        line_no = tb.tb_lineno
        func_name = tb.tb_frame.f_code.co_name

    cause_type = (
        type(error_message).__name__
        if isinstance(error_message, BaseException)
        else (exc_type.__name__ if exc_type is not None else "Error")
    )
    base_msg = str(error_message)

    parts = [
        f"Error in [{file_name}]",
        f"line [{line_no}]",
        f"in [{func_name}()]",
        f"| type: [{cause_type}]",
        f"| message: {base_msg}",
    ]
    if context:
        ctx_str = ", ".join(f"{k}={v!r}" for k, v in context.items())
        parts.append(f"| context: {{{ctx_str}}}")

    return " ".join(parts)


class CopilotBaseException(Exception):
    """Base exception class for all project-specific errors."""

    status_code: int = 500

    def __init__(
        self,
        error_message: str | BaseException,
        error_detail: type[sys] | Any = sys,
        context: dict[str, Any] | None = None,
        status_code: int | None = None,
    ) -> None:
        self.raw_message: str = str(error_message)
        self.context: dict[str, Any] = dict(context) if context else {}
        self.cause_type: str = (
            type(error_message).__name__
            if isinstance(error_message, BaseException)
            else type(self).__name__
        )
        if status_code is not None:
            self.status_code = status_code

        self.detailed_message: str = format_error_detail(
            error_message=error_message,
            error_detail=error_detail,
            context=self.context,
        )
        try:
            self.traceback_str: str = traceback.format_exc()
        except Exception:
            self.traceback_str = ""

        super().__init__(self.detailed_message)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the exception into a JSON-safe payload for FastAPI responses."""
        return {
            "error_type": type(self).__name__,
            "cause_type": self.cause_type,
            "status_code": self.status_code,
            "message": self.raw_message,
            "detail": self.detailed_message,
            "context": self.context,
        }


# --- Domain-Specific Exception Subclasses ---


class ConfigurationError(CopilotBaseException):
    """Raised when required environment variables or config settings are invalid."""

    status_code: int = 500


class IngestionError(CopilotBaseException):
    """Raised during PDF download, Docling parsing, snapshot capture, or sync."""

    status_code: int = 500


class StorageError(CopilotBaseException):
    """Raised when local disk or MinIO/S3 snapshot persistence fails."""

    status_code: int = 502


class RetrievalError(CopilotBaseException):
    """Raised during embedding generation, Qdrant search, or reranking."""

    status_code: int = 502


class GraphExecutionError(CopilotBaseException):
    """Raised when a LangGraph agent node, grader, or checkpointer fails."""

    status_code: int = 500


class EvaluationError(CopilotBaseException):
    """Raised during LangSmith dataset construction or openevals scoring."""

    status_code: int = 500


class AccessDeniedError(CopilotBaseException):
    """Raised when a user role attempts to access unauthorized document chunks."""

    status_code: int = 403

# if __name__ == "__main__":
#     # Quick test of exception formatting
#     try:
#         raise ValueError("Simulated failure for testing.")
#     except Exception as e:
#         exc = CopilotBaseException(
#             error_message=e,
#             context={"doc_id": "12345", "page_number": 7},
#         )
#         print(exc.detailed_message)
#         print(exc.to_dict())