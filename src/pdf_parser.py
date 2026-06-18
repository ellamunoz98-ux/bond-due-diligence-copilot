"""PDF parsing utilities for public bond prospectuses."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import fitz


@dataclass
class ParsedPDF:
    """Structured PDF parsing result."""

    full_text: str
    sections: list[dict[str, str]]


SECTION_HEADING_PATTERN = re.compile(
    r"^(?:[A-Z][A-Z0-9 ,/&()\-]{4,}|(?:\d+\.?\s+)?[A-Z][A-Za-z0-9 ,/&()\-]{4,})$"
)


def clean_text(text: str) -> str:
    """Clean extracted PDF text while keeping useful paragraph boundaries."""
    text = text.replace("\x00", " ")
    text = re.sub(r"-\s*\n\s*", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"(?<![.:;!?])\n(?!\n)", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def _read_pdf_bytes(pdf_file: str | Path | bytes | BinaryIO) -> bytes:
    if isinstance(pdf_file, bytes):
        return pdf_file
    if isinstance(pdf_file, (str, Path)):
        return Path(pdf_file).read_bytes()
    return pdf_file.read()


def extract_text_from_pdf(pdf_file: str | Path | bytes | BinaryIO) -> str:
    """Extract clean full text from a PDF file, bytes object, or upload stream."""
    pdf_bytes = _read_pdf_bytes(pdf_file)
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open PDF: {exc}") from exc

    page_texts: list[str] = []
    for page in document:
        page_text = page.get_text("text") or ""
        if page_text.strip():
            page_texts.append(page_text)

    document.close()
    full_text = clean_text("\n\n".join(page_texts))
    if not full_text:
        raise ValueError("No readable text was found in the PDF.")
    return full_text


def split_into_sections(full_text: str, max_sections: int = 80) -> list[dict[str, str]]:
    """Build rough prospectus sections from likely headings and nearby text."""
    raw_lines = [line.strip() for line in re.split(r"[\n\r]+", full_text) if line.strip()]
    sections: list[dict[str, str]] = []
    current_title = "Prospectus Overview"
    current_lines: list[str] = []

    for line in raw_lines:
        is_heading = (
            len(line) <= 90
            and len(line.split()) <= 12
            and SECTION_HEADING_PATTERN.match(line) is not None
        )
        if is_heading and current_lines:
            sections.append({"title": current_title, "text": clean_text(" ".join(current_lines))})
            current_title = line.title()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append({"title": current_title, "text": clean_text(" ".join(current_lines))})

    sections = [section for section in sections if section["text"]]
    if sections:
        return sections[:max_sections]

    return [{"title": "Prospectus Text", "text": full_text[:4000]}]


def parse_pdf(pdf_file: str | Path | bytes | BinaryIO) -> ParsedPDF:
    """Extract full text and rough sections from an uploaded prospectus PDF."""
    full_text = extract_text_from_pdf(pdf_file)
    sections = split_into_sections(full_text)
    return ParsedPDF(full_text=full_text, sections=sections)
