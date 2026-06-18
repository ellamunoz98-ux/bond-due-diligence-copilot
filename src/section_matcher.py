"""Semantic matching between template sections and prospectus sections."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import BinaryIO

import numpy as np
import pandas as pd
from docx import Document
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_TEMPLATE_SECTIONS = [
    "Issuer Overview",
    "Bond Overview",
    "Use of Proceeds",
    "Credit Rating",
    "Guarantee and Credit Enhancement",
    "Financial Overview",
    "Risk Factors",
]


@lru_cache(maxsize=1)
def load_embedding_model(model_name: str = "all-MiniLM-L6-v2"):
    """Load a compact sentence-transformers model once per process."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def extract_template_sections(template_file: str | Path | BinaryIO | None) -> list[str]:
    """Extract likely section headings from a Word template."""
    if template_file is None:
        return DEFAULT_TEMPLATE_SECTIONS

    try:
        document = Document(template_file)
    except Exception:
        return DEFAULT_TEMPLATE_SECTIONS

    sections: list[str] = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style_name = paragraph.style.name.lower() if paragraph.style else ""
        is_heading = style_name.startswith("heading")
        is_short_plain_heading = len(text) <= 80 and "{{" not in text and len(text.split()) <= 8
        if is_heading or is_short_plain_heading:
            sections.append(text)

    deduped = list(dict.fromkeys(sections))
    return deduped or DEFAULT_TEMPLATE_SECTIONS


def _chunk_text(text: str, max_chars: int = 1200, overlap: int = 150) -> list[str]:
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def build_prospectus_chunks(sections: list[dict[str, str]], full_text: str) -> list[dict[str, str]]:
    """Convert rough sections into reasonably sized semantic matching chunks."""
    chunks: list[dict[str, str]] = []
    for section in sections:
        title = section.get("title", "Prospectus Section")
        text = section.get("text", "")
        if not text:
            continue
        if len(text) <= 1400:
            chunks.append({"title": title, "text": text})
        else:
            for index, chunk in enumerate(_chunk_text(text), start=1):
                chunks.append({"title": f"{title} Part {index}", "text": chunk})

    if chunks:
        return chunks

    return [
        {"title": f"Prospectus Chunk {index}", "text": chunk}
        for index, chunk in enumerate(_chunk_text(full_text), start=1)
    ]


def match_sections(
    template_sections: list[str],
    prospectus_sections: list[dict[str, str]],
    full_text: str,
    model_name: str = "all-MiniLM-L6-v2",
) -> pd.DataFrame:
    """Match template section titles to prospectus text chunks via cosine similarity."""
    if not template_sections:
        template_sections = DEFAULT_TEMPLATE_SECTIONS

    chunks = build_prospectus_chunks(prospectus_sections, full_text)
    if not chunks:
        return pd.DataFrame(columns=["template_section", "matched_prospectus_text", "similarity_score"])

    chunk_texts = [f"{chunk['title']}. {chunk['text']}" for chunk in chunks]
    model = load_embedding_model(model_name)
    template_embeddings = model.encode(template_sections, convert_to_numpy=True, normalize_embeddings=True)
    chunk_embeddings = model.encode(chunk_texts, convert_to_numpy=True, normalize_embeddings=True)
    similarity_matrix = cosine_similarity(template_embeddings, chunk_embeddings)

    rows: list[dict[str, object]] = []
    for section_index, template_section in enumerate(template_sections):
        best_index = int(np.argmax(similarity_matrix[section_index]))
        best_chunk = chunks[best_index]
        rows.append(
            {
                "template_section": template_section,
                "matched_prospectus_text": best_chunk["text"][:1200],
                "similarity_score": round(float(similarity_matrix[section_index, best_index]), 4),
            }
        )

    return pd.DataFrame(rows)
