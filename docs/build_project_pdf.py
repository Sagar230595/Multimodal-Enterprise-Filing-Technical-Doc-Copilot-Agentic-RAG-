"""
Living Project Documentation PDF Builder (docs/build_project_pdf.py)

Generates a clean, structured engineering handbook PDF covering:
    1. Project Title, Problem Statement & Objectives
    2. End-to-End Architecture & Framework Mapping
    3. Staged Implementation Roadmap (Stages 0 - 8)
    4. Detailed Stage-by-Stage Chapters (What, Why, Design Decisions, Code Explanations)

Each time a new sub-stage or stage is completed, this script is updated and
re-run to regenerate ``docs/Multimodal_Enterprise_Doc_Copilot_Guide.pdf`` so the
PDF always stays synchronized with the codebase.

Usage:
    python docs/build_project_pdf.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Ensure repository root is importable when executed directly
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.exception import CopilotBaseException
from src.logger import get_logger

logger = get_logger(__name__)

OUTPUT_PDF_PATH = PROJECT_ROOT / "docs" / "Multimodal_Enterprise_Doc_Copilot_Guide.pdf"

# --- Brand Color Palette ---
NAVY = colors.HexColor("#0F2942")
TEAL = colors.HexColor("#0D7377")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
LIGHT_BG = colors.HexColor("#F1F5F9")
CODE_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
ACCENT_BG = colors.HexColor("#E6F4F4")


def _build_styles() -> dict[str, ParagraphStyle]:
    """Create a cohesive typographic style sheet for the engineering guide."""
    base = getSampleStyleSheet()
    return {
        "cover_tag": ParagraphStyle(
            "CoverTag",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=14,
            textColor=TEAL,
            spaceAfter=10,
        ),
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=30,
            textColor=NAVY,
            alignment=0,
            spaceAfter=12,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=12,
            leading=18,
            textColor=SLATE,
            spaceAfter=22,
        ),
        "h1": ParagraphStyle(
            "SectionH1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=20,
            textColor=NAVY,
            spaceBefore=16,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "SectionH2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=16,
            textColor=TEAL,
            spaceBefore=12,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "BodyTextCustom",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=SLATE,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "BulletCustom",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.5,
            leftIndent=14,
            firstLineIndent=-8,
            textColor=SLATE,
            spaceAfter=3.5,
        ),
        "callout": ParagraphStyle(
            "CalloutText",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.5,
            textColor=NAVY,
        ),
        "code": ParagraphStyle(
            "CodeBlock",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.4,
            leading=9.6,
            textColor=colors.HexColor("#0F172A"),
        ),
        "tbl_header": ParagraphStyle(
            "TableHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11,
            textColor=colors.white,
        ),
        "tbl_cell": ParagraphStyle(
            "TableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11,
            textColor=SLATE,
        ),
    }


def _callout_box(text: str, styles: dict[str, ParagraphStyle]) -> Table:
    """Render a subtle teal-accented callout box."""
    tbl = Table([[Paragraph(text, styles["callout"])]], colWidths=[6.5 * inch])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ACCENT_BG),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return tbl


def _code_box(title: str, code_text: str, styles: dict[str, ParagraphStyle]) -> list[Any]:
    """Render a titled monospace code block that stays intact on one page."""
    header = Paragraph(f"<b>{escape(title)}</b>", styles["tbl_cell"])
    body = Preformatted(code_text.strip(), styles["code"])
    tbl = Table([[header], [body]], colWidths=[6.5 * inch], splitByRow=0)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BG),
                ("BACKGROUND", (0, 1), (-1, 1), CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                ("LINEBELOW", (0, 0), (-1, 0), 0.5, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return [KeepTogether([tbl, Spacer(1, 6)])]


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    styles: dict[str, ParagraphStyle],
) -> Table:
    """Render a clean executive data table with alternating row striping."""
    data = [[Paragraph(escape(h), styles["tbl_header"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(escape(cell), styles["tbl_cell"]) for cell in row])

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def _read_snippet(rel_path: str, start_line: int, end_line: int) -> str:
    """Read an exact line slice from a repository file for documentation accuracy."""
    file_path = PROJECT_ROOT / rel_path
    try:
        lines = file_path.read_text(encoding="utf-8").splitlines()
        return "\n".join(lines[max(0, start_line - 1) : end_line])
    except OSError as exc:
        logger.warning("Could not read snippet from %s: %s", rel_path, exc)
        return f"# [Unable to read snippet from {rel_path}: {exc}]"


def _add_page_chrome(canvas: Any, doc: Any) -> None:
    """Draw subtle header and footer on every page except the cover page."""
    page_num = canvas.getPageNumber()
    if page_num == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(0.85 * inch, 10.35 * inch, 7.65 * inch, 10.35 * inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        0.85 * inch,
        10.42 * inch,
        "Multimodal Enterprise Filing & Technical Doc Copilot  |  Living Engineering Guide",
    )
    canvas.line(0.85 * inch, 0.65 * inch, 7.65 * inch, 0.65 * inch)
    canvas.drawString(
        0.85 * inch,
        0.48 * inch,
        "Google AI Studio (Gemini) + Docling + Qdrant + LangGraph + FastAPI + Streamlit",
    )
    canvas.drawRightString(7.65 * inch, 0.48 * inch, f"Page {page_num}")
    canvas.restoreState()


def _build_cover(story: list[Any], styles: dict[str, ParagraphStyle]) -> None:
    """Append cover page content."""
    story.append(Spacer(1, 1.3 * inch))
    story.append(Paragraph("LIVING ENGINEERING DOCUMENTATION", styles["cover_tag"]))
    story.append(
        Paragraph(
            "Multimodal Enterprise Filing &amp;<br/>Technical Doc Copilot (Agentic RAG)",
            styles["cover_title"],
        )
    )
    story.append(
        Paragraph(
            "A step-by-step build handbook documenting the problem statement, "
            "system architecture, design rationale, and modular code behind every "
            "stage and sub-stage of the project.",
            styles["cover_subtitle"],
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=20))

    meta_rows = [
        ["Python Runtime", "Python 3.13.9 (isolated .venv, requirement > 3.12)"],
        ["LLM & Vision API", "Google AI Studio (GOOGLE_API_KEY stored locally in .env — no hardcoded keys)"],
        ["Document Parsing", "Docling (DoclingLoader + HybridChunker) + PyMuPDF snapshots"],
        ["Vector & Hybrid Index", "BGE-M3 dense + FastEmbed BM25 sparse + Qdrant + Cross-Encoder Reranker"],
        ["Agent Orchestration", "LangChain + LangGraph StateGraph + Tavily Fallback + PostgresSaver"],
        ["Serving & UI", "Async FastAPI (SSE streaming + metadata RBAC) + Streamlit App"],
        ["Evaluation & CI/CD", "LangSmith 60-Q Dataset + openevals + Docker Compose + GitHub Actions"],
        ["Current Progress", "Stage 0 Complete (Sub-stages 0.1 through 0.8)"],
        ["Last Updated", datetime.now().strftime("%Y-%m-%d %H:%M")],
    ]
    story.append(_styled_table(["Component", "Specification"], meta_rows, [2.0 * inch, 4.5 * inch], styles))
    story.append(Spacer(1, 0.4 * inch))
    story.append(
        _callout_box(
            "<b>How This Guide Works:</b> Each stage is built <i>one file per sub-stage</i>. "
            "Every chapter explains <i>what</i> each file does, <i>why</i> it is needed, and "
            "walks through the actual code snippets pulled directly from the repository.",
            styles,
        )
    )
    story.append(PageBreak())


def _build_problem_and_architecture(story: list[Any], styles: dict[str, ParagraphStyle]) -> None:
    """Append Problem Statement, Architecture Mapping, and Stage Roadmap."""
    story.append(Paragraph("1. Problem Statement &amp; Project Goal", styles["h1"]))
    story.append(HRFlowable(width="100%", thickness=0.8, color=BORDER, spaceAfter=8))
    story.append(
        Paragraph(
            "Enterprise financial filings (SEC 10-K / 10-Q) and industrial technical manuals "
            "contain multi-column layouts, dense financial tables, footnotes, and embedded charts "
            "or diagrams. Naive text-only RAG pipelines fail in four predictable ways: "
            "(1) flattened tables lose row/column meaning, (2) chart-only pages become invisible, "
            "(3) repeated re-ingestion duplicates stale chunks, and (4) weak retrievals trigger "
            "confident hallucinations without verifiable page citations.",
            styles["body"],
        )
    )
    story.append(
        _callout_box(
            "<b>Project Goal:</b> Build an end-to-end multimodal document intelligence system "
            "that ingests complex PDFs, stays incrementally synchronized, self-corrects weak "
            "retrievals, enforces role-based access control, cites exact PDF pages with chart "
            "thumbnails, and explicitly abstains when evidence is missing.",
            styles,
        )
    )

    story.append(Paragraph("2. End-to-End Architecture &amp; Technology Stack", styles["h1"]))
    arch_rows = [
        [
            "1. Data & Ingestion",
            "SEC EDGAR / PDFs, Docling (DoclingLoader + HybridChunker), PyMuPDF, local/MinIO S3, SQLRecordManager",
            "Downloads 15–20 dense PDFs, converts tables into Markdown, captures chart page PNGs, and syncs incrementally via SHA-256 hashes.",
        ],
        [
            "2. Hybrid Indexing",
            "BGE-M3 / Qwen3-Embedding-8B, FastEmbed (BM25), Qdrant",
            "Combines semantic dense vectors with exact lexical sparse vectors plus rich metadata (doc_id, page_number, access_role, page_image_uri).",
        ],
        [
            "3. Agentic RAG",
            "LangChain, LangGraph StateGraph, Google Gemini (AI Studio), Tavily, PostgresSaver",
            "Routes queries, runs hybrid retrieval + cross-encoder reranking, grades relevance, rewrites up to 2x, falls back to Tavily, attaches chart images via .content_blocks, and runs hallucination/abstention checks.",
        ],
        [
            "4. API & Streamlit UI",
            "Async FastAPI (SSE), metadata RBAC, Streamlit",
            "Streams graph node transitions and answer tokens live, restricts chunks by user role, and displays cited page numbers alongside chart thumbnails.",
        ],
        [
            "5. Evals & CI/CD",
            "LangSmith (60-Q dataset), openevals, Docker Compose, GitHub Actions",
            "Scores 45 multi-hop/table + 15 unanswerable trap questions for recall@k, citation faithfulness, and abstention accuracy on retrieval/prompt changes.",
        ],
    ]
    story.append(
        _styled_table(
            ["Layer", "Key Frameworks", "Responsibility"],
            arch_rows,
            [1.35 * inch, 2.35 * inch, 2.8 * inch],
            styles,
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("3. Staged Implementation Roadmap", styles["h1"]))
    roadmap_rows = [
        ["Stage 0", "COMPLETED", "Sub-stages 0.1–0.8: requirements.txt, .env.example, .gitignore, template.py, src/logger.py, src/exception.py, tests/test_logger_exception.py, docs/build_project_pdf.py."],
        ["Stage 1", "Pending", "Core config (src/config.py loading GOOGLE_API_KEY from .env), shared Pydantic schemas (src/schemas.py), and SEC EDGAR / PDF downloader."],
        ["Stage 2", "Pending", "Docling parsing + HybridChunker, chart snapshot capture, local/S3 storage, SHA-256 SQLRecordManager incremental sync, and ingest.py CLI."],
        ["Stage 3", "Pending", "Dense (BGE-M3) + Sparse (FastEmbed BM25) embeddings, Qdrant hybrid collection with RBAC payload indexes, and cross-encoder reranker."],
        ["Stage 4", "Pending", "LangGraph StateGraph (router, hybrid retrieve, Pydantic grader, rewrite loop <=2, Tavily fallback, multimodal Gemini generation, hallucination/abstention check) + PostgresSaver."],
        ["Stage 5", "Pending", "Async FastAPI service with SSE streaming for node transitions & tokens, metadata-level RBAC filtering, and document/health endpoints."],
        ["Stage 6", "Pending", "Streamlit copilot UI with role switcher, live graph trace viewer, cited answers, exact PDF page badges, and rendered chart thumbnails."],
        ["Stage 7", "Pending", "60-question LangSmith evaluation dataset (45 multi-hop/table + 15 trap) and openevals scoring script for recall@k, faithfulness, and abstention."],
        ["Stage 8", "Pending", "Dockerfiles (API + UI), docker-compose.yml (FastAPI + Qdrant + Postgres), and GitHub Actions offline eval CI workflow."],
    ]
    story.append(
        _styled_table(
            ["Stage", "Status", "Deliverables"],
            roadmap_rows,
            [0.8 * inch, 0.9 * inch, 4.8 * inch],
            styles,
        )
    )
    story.append(PageBreak())


def _build_stage_0(story: list[Any], styles: dict[str, ParagraphStyle]) -> None:
    """Append detailed sub-stage documentation for Stage 0."""
    story.append(Paragraph("Stage 0: Foundation — One File per Sub-Stage", styles["h1"]))
    story.append(HRFlowable(width="100%", thickness=0.8, color=TEAL, spaceAfter=8))

    story.append(Paragraph("Sub-Stage Summary (0.1 – 0.8)", styles["h2"]))
    substage_rows = [
        ["0.1", "requirements.txt", "Master dependency list covering Docling, Google AI Studio (langchain-google-genai / google-genai), Qdrant, FastEmbed, LangGraph, Postgres, FastAPI, Streamlit, LangSmith, openevals, ReportLab, and pytest."],
        ["0.2", ".env.example", "Safe tracked template with placeholder variables (GOOGLE_API_KEY, LLM_MODEL, Qdrant, Postgres, Tavily, S3/MinIO, SEC EDGAR, LangSmith). Real secrets live in untracked .env."],
        ["0.3", ".gitignore", "Fixed .env* to .env + !.env.example so placeholders remain shareable while real keys stay blocked; added ignores for runtime logs, PDFs, rendered PNGs, SQLite DBs, and manifests."],
        ["0.4", "template.py", "Idempotent scaffolding script creating 17 directories and 60 empty modular files while safely skipping existing non-empty files."],
        ["0.5", "src/logger.py", "Dual-handler logger writing DEBUG+ to rotating files in logs/ (10 MB x 5 backups) and INFO+ to terminal, with duplicate-handler guards and safe try/except fallback."],
        ["0.6", "src/exception.py", "CopilotBaseException capturing filename, line, function, cause type, context dict, and to_dict() JSON export, plus 7 domain subclasses (e.g., AccessDeniedError = HTTP 403)."],
        ["0.7", "tests/test_logger_exception.py", "4 automated pytest smoke tests verifying file logging, handler deduplication, traceback/context capture, and HTTP status codes (4 passed)."],
        ["0.8", "docs/build_project_pdf.py", "This living ReportLab PDF generator pulling real code snippets from the repo to stay in sync after each stage."],
    ]
    story.append(
        _styled_table(
            ["Sub", "File", "What It Does & Why It Matters"],
            substage_rows,
            [0.45 * inch, 2.05 * inch, 4.0 * inch],
            styles,
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("Key Code Explanations", styles["h2"]),
                Paragraph("A. Safe, Idempotent Scaffolding — template.py (Stage 0.4)", styles["body"]),
                *_code_box(
                    "template.py (scaffold_project core loop)",
                    _read_snippet("template.py", 124, 152),
                    styles,
                ),
            ]
        )
    )
    story.append(
        Paragraph(
            "Creates missing folders via <b>mkdir(parents=True, exist_ok=True)</b> and touches files "
            "only when missing or empty (<b>st_size == 0</b>). Re-running it never overwrites completed code.",
            styles["body"],
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("B. Dual-Handler Rotating Logger — src/logger.py (Stage 0.5)", styles["body"]),
                *_code_box(
                    "src/logger.py (get_logger handler guard & rotating file setup)",
                    _read_snippet("src/logger.py", 62, 110),
                    styles,
                ),
            ]
        )
    )
    story.append(
        Paragraph(
            "Sets <b>propagate = False</b> and checks <b>if logger.handlers</b> to stop duplicate "
            "lines across Streamlit reruns. Captures DEBUG+ in rotating log files while keeping "
            "terminal output concise at INFO+.",
            styles["body"],
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("C. Traceback-Aware Domain Exceptions — src/exception.py (Stage 0.6)", styles["body"]),
                *_code_box(
                    "src/exception.py (CopilotBaseException & to_dict serialization)",
                    _read_snippet("src/exception.py", 77, 121),
                    styles,
                ),
            ]
        )
    )
    story.append(
        Paragraph(
            "Preserves the exact failing file, line number, and function name while attaching "
            "context metadata and HTTP status codes. <b>to_dict()</b> makes errors directly "
            "JSON-serializable for FastAPI responses.",
            styles["body"],
        )
    )

    story.append(
        KeepTogether(
            [
                Paragraph("D. Google AI Studio Placeholder — .env.example (Stage 0.2)", styles["body"]),
                *_code_box(
                    ".env.example (Google AI Studio section)",
                    _read_snippet(".env.example", 1, 15),
                    styles,
                ),
            ]
        )
    )
    story.append(
        Paragraph(
            "Copy <b>.env.example</b> to <b>.env</b> (git-ignored) and put your real Google AI "
            "Studio key inside <b>GOOGLE_API_KEY</b>. Zero secrets are ever hardcoded in Python code.",
            styles["body"],
        )
    )

    story.append(Spacer(1, 8))
    story.append(
        _callout_box(
            "<b>Stage 0 Complete (0.1–0.8).</b> "
            "Next up (upon your approval): <b>Stage 1.1</b> creates <b>src/config.py</b> "
            "to load and validate settings (including GOOGLE_API_KEY) directly from <b>.env</b>.",
            styles,
        )
    )


def build_pdf(output_path: Path = OUTPUT_PDF_PATH) -> Path:
    """Build the living project documentation PDF and return its output path."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        styles = _build_styles()
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=LETTER,
            leftMargin=0.85 * inch,
            rightMargin=0.85 * inch,
            topMargin=0.85 * inch,
            bottomMargin=0.85 * inch,
            title="Multimodal Enterprise Filing & Technical Doc Copilot — Engineering Guide",
            author="Agentic RAG Project Documentation Builder",
        )

        story: list[Any] = []
        _build_cover(story, styles)
        _build_problem_and_architecture(story, styles)
        _build_stage_0(story, styles)

        doc.build(story, onFirstPage=_add_page_chrome, onLaterPages=_add_page_chrome)
        logger.info("Successfully generated project guide PDF: %s", output_path)
        return output_path
    except Exception as exc:
        logger.error("Failed to build project documentation PDF: %s", exc)
        raise CopilotBaseException(
            exc,
            context={"output_path": str(output_path)},
        ) from exc


if __name__ == "__main__":
    try:
        pdf_path = build_pdf()
        print(f"PDF generated: {pdf_path}")
    except CopilotBaseException as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)
