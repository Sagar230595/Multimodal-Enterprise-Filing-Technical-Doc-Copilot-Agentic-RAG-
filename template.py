"""
Project Scaffolding Script (template.py)

Automatically creates the complete modular folder structure and empty
placeholder files for the Multimodal Enterprise Filing & Technical Doc Copilot
(Agentic RAG) project.

Safety guarantee:
    Existing non-empty files are NEVER overwritten, so it is safe to re-run
    this script at any stage of development.

Usage:
    python template.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Complete project file blueprint (paths relative to repository root)
PROJECT_FILES: list[str] = [
    # --- CI/CD Workflow (Stage 8) ---
    ".github/workflows/eval_ci.yml",
    # --- Streamlit Frontend (Stage 6) ---
    "app/__init__.py",
    "app/streamlit_app.py",
    "app/components/__init__.py",
    "app/components/sidebar.py",
    "app/components/trace_viewer.py",
    "app/components/citation_panel.py",
    # --- Core Application Package (Stages 0 - 1) ---
    "src/__init__.py",
    "src/logger.py",
    "src/exception.py",
    "src/config.py",
    "src/schemas.py",
    # --- Data Acquisition & Incremental Multimodal Ingestion (Stage 2) ---
    "src/ingestion/__init__.py",
    "src/ingestion/download_filings.py",
    "src/ingestion/pdf_parser.py",
    "src/ingestion/image_capture.py",
    "src/ingestion/storage.py",
    "src/ingestion/record_manager.py",
    "src/ingestion/pipeline.py",
    # --- Hybrid Embeddings, Qdrant & Reranking (Stage 3) ---
    "src/retrieval/__init__.py",
    "src/retrieval/embeddings.py",
    "src/retrieval/qdrant_store.py",
    "src/retrieval/reranker.py",
    "src/retrieval/hybrid_retriever.py",
    # --- LangGraph Agentic RAG & Postgres Memory (Stage 4) ---
    "src/graph/__init__.py",
    "src/graph/state.py",
    "src/graph/prompts.py",
    "src/graph/graders.py",
    "src/graph/nodes.py",
    "src/graph/workflow.py",
    "src/graph/memory.py",
    # --- FastAPI Backend: SSE Streaming + RBAC (Stage 5) ---
    "src/api/__init__.py",
    "src/api/main.py",
    "src/api/rbac.py",
    "src/api/schemas.py",
    "src/api/routes/__init__.py",
    "src/api/routes/chat.py",
    "src/api/routes/documents.py",
    "src/api/routes/health.py",
    # --- LangSmith Evaluation Suite (Stage 7) ---
    "evals/__init__.py",
    "evals/dataset_builder.py",
    "evals/metrics.py",
    "evals/run_evals.py",
    "evals/questions_60.json",
    # --- Runtime Data, Logs & Living Docs ---
    "data/raw_pdfs/.gitkeep",
    "data/page_images/.gitkeep",
    "data/manifests/.gitkeep",
    "data/records/.gitkeep",
    "logs/.gitkeep",
    "docs/build_project_pdf.py",
    # --- Automated Tests ---
    "tests/__init__.py",
    "tests/test_logger_exception.py",
    "tests/test_ingestion.py",
    "tests/test_retrieval.py",
    "tests/test_graph.py",
    "tests/test_api.py",
    # --- CLI Entry Point & Deployment Manifests (Stage 2 & Stage 8) ---
    "ingest.py",
    "Dockerfile.api",
    "Dockerfile.ui",
    "docker-compose.yml",
    ".env.example",
    "requirements.txt",
]


def scaffold_project(root_dir: Path | None = None) -> tuple[int, int, int]:
    """Create directories and placeholder files defined in ``PROJECT_FILES``.

    Args:
        root_dir: Repository root directory. Defaults to the folder
            containing this script.

    Returns:
        Tuple of ``(dirs_created, files_created, files_skipped)``.
    """
    base_path = (root_dir or Path(__file__).resolve().parent).resolve()
    dirs_created = 0
    files_created = 0
    files_skipped = 0

    logger.info("Scaffolding project structure under: %s", base_path)

    for rel_path in PROJECT_FILES:
        file_path = base_path / rel_path
        parent_dir = file_path.parent

        try:
            if not parent_dir.exists():
                parent_dir.mkdir(parents=True, exist_ok=True)
                dirs_created += 1
                logger.info("Created directory: %s", parent_dir.relative_to(base_path))

            if (not file_path.exists()) or (file_path.stat().st_size == 0):
                file_path.touch(exist_ok=True)
                files_created += 1
                logger.info("Created file: %s", rel_path)
            else:
                files_skipped += 1
                logger.info("Skipped existing non-empty file: %s", rel_path)
        except OSError as exc:
            logger.error("Failed to create '%s': %s", rel_path, exc)
            raise

    logger.info(
        "Scaffolding complete | dirs_created=%d | files_created=%d | files_skipped=%d",
        dirs_created,
        files_created,
        files_skipped,
    )
    return dirs_created, files_created, files_skipped


if __name__ == "__main__":
    try:
        scaffold_project()
    except Exception as err:
        logger.exception("Project scaffolding failed: %s", err)
        sys.exit(1)
