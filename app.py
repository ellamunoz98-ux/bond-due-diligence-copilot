"""Streamlit app for the Bond Due Diligence Copilot."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from src.docx_generator import generate_cc_memo_docx, generate_due_diligence_report
from src.info_extractor import extract_bond_info, humanize_field_name
from src.memo_generator import generate_cc_memo
from src.pdf_parser import parse_pdf
from src.section_matcher import extract_template_sections, match_sections


PROJECT_ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"
DEFAULT_DD_TEMPLATE = TEMPLATE_DIR / "due_diligence_template.docx"
DEFAULT_CC_TEMPLATE = TEMPLATE_DIR / "cc_memo_template.docx"


st.set_page_config(page_title="Bond Due Diligence Copilot", layout="wide")
st.title("Bond Due Diligence Copilot")
st.caption("AI-powered document automation prototype for public bond prospectus review.")


def _template_source(uploaded_file, fallback_path: Path):
    if uploaded_file is not None:
        return uploaded_file.getvalue()
    if fallback_path.exists():
        return str(fallback_path)
    return None


def _docx_input(source):
    if isinstance(source, bytes):
        return BytesIO(source)
    return source


with st.sidebar:
    st.header("Input Documents")
    prospectus_pdf = st.file_uploader("Upload prospectus PDF", type=["pdf"])
    dd_template = st.file_uploader("Upload due diligence Word template", type=["docx"])
    cc_template = st.file_uploader("Upload CC memo Word template", type=["docx"])
    st.caption("If no Word templates are uploaded, the sample templates in this repository are used.")
    run_button = st.button("Run Analysis", type="primary")

if not run_button:
    st.info("Upload a public bond prospectus PDF and click Run Analysis.")
    st.stop()

if prospectus_pdf is None:
    st.error("Please upload a prospectus PDF.")
    st.stop()

try:
    with st.spinner("Parsing PDF and extracting bond information..."):
        parsed_pdf = parse_pdf(prospectus_pdf.getvalue())
        extracted_info = extract_bond_info(parsed_pdf.full_text)
except Exception as exc:
    st.error(f"PDF analysis failed: {exc}")
    st.stop()

dd_template_source = _template_source(dd_template, DEFAULT_DD_TEMPLATE)
cc_template_source = _template_source(cc_template, DEFAULT_CC_TEMPLATE)

try:
    template_sections = extract_template_sections(_docx_input(dd_template_source))
except Exception:
    template_sections = []

try:
    with st.spinner("Running semantic section matching..."):
        matches = match_sections(template_sections, parsed_pdf.sections, parsed_pdf.full_text)
except Exception as exc:
    st.warning(
        "Semantic matching could not be completed. This usually means the sentence-transformers "
        f"model is unavailable or still downloading. Details: {exc}"
    )
    matches = pd.DataFrame(columns=["template_section", "matched_prospectus_text", "similarity_score"])

memo_text = generate_cc_memo(extracted_info)

try:
    dd_docx = generate_due_diligence_report(_docx_input(dd_template_source), extracted_info, matches)
    cc_docx = generate_cc_memo_docx(_docx_input(cc_template_source), extracted_info, memo_text)
except Exception as exc:
    st.error(f"Word document generation failed: {exc}")
    st.stop()

st.subheader("Extracted Bond Information")
info_table = pd.DataFrame(
    [{"Field": humanize_field_name(key), "Value": value} for key, value in extracted_info.items()]
)
st.dataframe(info_table, use_container_width=True, hide_index=True)

st.subheader("Matched Sections")
if matches.empty:
    st.info("No semantic section matches are available.")
else:
    st.dataframe(matches, use_container_width=True, hide_index=True)

download_col1, download_col2 = st.columns(2)
with download_col1:
    st.download_button(
        "Download Generated Due Diligence Report",
        data=dd_docx,
        file_name="generated_due_diligence_report.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

with download_col2:
    st.download_button(
        "Download Generated CC Memo",
        data=cc_docx,
        file_name="generated_cc_memo.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

with st.expander("Draft CC Memo Preview"):
    st.text(memo_text)
