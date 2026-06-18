"""Word document generation and placeholder replacement."""

from __future__ import annotations

from collections.abc import Mapping
from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from src.info_extractor import FIELD_NAMES, humanize_field_name
from src.memo_generator import generate_cc_memo


PLACEHOLDERS = {field: "{{" + field + "}}" for field in FIELD_NAMES}


def _set_basic_styles(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    for heading_name, size in [("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12)]:
        heading = document.styles[heading_name]
        heading.font.name = "Calibri"
        heading.font.size = Pt(size)


def _replace_in_paragraph(paragraph, values: Mapping[str, str]) -> bool:
    original = paragraph.text
    updated = original
    for key, placeholder in PLACEHOLDERS.items():
        updated = updated.replace(placeholder, str(values.get(key, "Not found")))

    if updated == original:
        return False

    for run in paragraph.runs:
        run.text = ""
    if paragraph.runs:
        paragraph.runs[0].text = updated
    else:
        paragraph.add_run(updated)
    return True


def _replace_placeholders(document: Document, values: Mapping[str, str]) -> int:
    replacements = 0
    for paragraph in document.paragraphs:
        replacements += int(_replace_in_paragraph(paragraph, values))

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    replacements += int(_replace_in_paragraph(paragraph, values))

    return replacements


def _add_info_table(document: Document, values: Mapping[str, str]) -> None:
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = "Field"
    header[1].text = "Extracted Value"

    for field in FIELD_NAMES:
        row = table.add_row().cells
        row[0].text = humanize_field_name(field)
        row[1].text = str(values.get(field, "Not found"))


def _add_matches_table(document: Document, matches: pd.DataFrame | None) -> None:
    if matches is None or matches.empty:
        document.add_paragraph("No semantic section matches were generated.")
        return

    table = document.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = "Template Section"
    header[1].text = "Matched Prospectus Text"
    header[2].text = "Similarity"

    for _, match in matches.iterrows():
        row = table.add_row().cells
        row[0].text = str(match.get("template_section", ""))
        row[1].text = str(match.get("matched_prospectus_text", ""))[:700]
        row[2].text = str(match.get("similarity_score", ""))


def _fallback_due_diligence(values: Mapping[str, str], matches: pd.DataFrame | None) -> Document:
    document = Document()
    _set_basic_styles(document)
    document.add_heading("Draft Due Diligence Report", level=1)
    document.add_paragraph(
        "This draft was generated from public or synthetic source material and should be reviewed before use."
    )
    document.add_heading("Extracted Bond Information", level=2)
    _add_info_table(document, values)
    document.add_heading("Semantic Section Matches", level=2)
    _add_matches_table(document, matches)
    document.add_heading("Review Notes", level=2)
    document.add_paragraph(
        "Verify all extracted fields against the source prospectus, especially ratings, guarantee language, "
        "financial figures, and risk factor summaries."
    )
    return document


def _fallback_cc_memo(values: Mapping[str, str], memo_text: str | None) -> Document:
    document = Document()
    _set_basic_styles(document)
    title = document.add_heading("Draft CC Memo", level=1)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    memo = memo_text or generate_cc_memo(values)
    for block in memo.split("\n\n"):
        lines = block.strip().splitlines()
        if not lines:
            continue
        if len(lines) > 1:
            document.add_heading(lines[0].strip(), level=2)
            document.add_paragraph(" ".join(line.strip() for line in lines[1:]))
        else:
            document.add_paragraph(lines[0].strip())
    return document


def _document_to_bytes(document: Document) -> bytes:
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def generate_due_diligence_report(
    template_file: str | Path | BinaryIO | None,
    values: Mapping[str, str],
    matches: pd.DataFrame | None = None,
) -> bytes:
    """Generate a due diligence report from a template or fallback layout."""
    if template_file is None:
        return _document_to_bytes(_fallback_due_diligence(values, matches))

    document = Document(template_file)
    replacements = _replace_placeholders(document, values)
    if replacements == 0:
        return _document_to_bytes(_fallback_due_diligence(values, matches))

    if matches is not None and not matches.empty:
        document.add_page_break()
        document.add_heading("Semantic Section Matches", level=1)
        _add_matches_table(document, matches)

    return _document_to_bytes(document)


def generate_cc_memo_docx(
    template_file: str | Path | BinaryIO | None,
    values: Mapping[str, str],
    memo_text: str | None = None,
) -> bytes:
    """Generate a CC memo from a template or fallback layout."""
    memo_text = memo_text or generate_cc_memo(values)
    enriched_values = dict(values)
    enriched_values["cc_memo_text"] = memo_text

    if template_file is None:
        return _document_to_bytes(_fallback_cc_memo(values, memo_text))

    document = Document(template_file)
    replacements = _replace_placeholders(document, enriched_values)

    # Support a memo-body placeholder in addition to the requested field placeholders.
    for paragraph in document.paragraphs:
        if "{{cc_memo_text}}" in paragraph.text:
            for run in paragraph.runs:
                run.text = ""
            if paragraph.runs:
                paragraph.runs[0].text = memo_text
            else:
                paragraph.add_run(memo_text)
            replacements += 1

    if replacements == 0:
        return _document_to_bytes(_fallback_cc_memo(values, memo_text))

    return _document_to_bytes(document)


def save_docx_bytes(docx_bytes: bytes, output_path: str | Path) -> None:
    """Save generated docx bytes to disk."""
    Path(output_path).write_bytes(docx_bytes)
