"""Create sample Word templates for the Bond Due Diligence Copilot."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "templates"


def set_styles(document: Document) -> None:
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    for style_name, size in [("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12)]:
        style = document.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)


def add_placeholder_table(document: Document) -> None:
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Item"
    table.rows[0].cells[1].text = "Extracted Information"
    rows = [
        ("Issuer Name", "{{issuer_name}}"),
        ("Bond Name", "{{bond_name}}"),
        ("Issue Amount", "{{issue_amount}}"),
        ("Bond Term", "{{bond_term}}"),
        ("Coupon Rate", "{{coupon_rate}}"),
        ("Credit Rating", "{{credit_rating}}"),
        ("Bond Rating", "{{bond_rating}}"),
        ("Guarantee", "{{guarantor_or_guarantee}}"),
        ("Lead Underwriter", "{{lead_underwriter}}"),
        ("Operating Revenue", "{{operating_revenue}}"),
        ("Net Profit", "{{net_profit}}"),
        ("Debt Ratio", "{{debt_ratio}}"),
    ]
    for label, placeholder in rows:
        cells = table.add_row().cells
        cells[0].text = label
        cells[1].text = placeholder


def create_due_diligence_template() -> None:
    document = Document()
    set_styles(document)
    document.add_heading("Due Diligence Report Template", level=1)
    document.add_paragraph("Issuer: {{issuer_name}}")
    document.add_paragraph("Bond: {{bond_name}}")

    document.add_heading("Issuer Overview", level=2)
    document.add_paragraph("Summarize issuer background and business profile for {{issuer_name}}.")

    document.add_heading("Bond Overview", level=2)
    add_placeholder_table(document)

    document.add_heading("Use of Proceeds", level=2)
    document.add_paragraph("{{use_of_proceeds}}")

    document.add_heading("Credit Rating", level=2)
    document.add_paragraph("Issuer credit rating: {{credit_rating}}")
    document.add_paragraph("Bond rating: {{bond_rating}}")

    document.add_heading("Guarantee and Credit Enhancement", level=2)
    document.add_paragraph("{{guarantor_or_guarantee}}")

    document.add_heading("Financial Overview", level=2)
    document.add_paragraph(
        "Operating revenue: {{operating_revenue}}; net profit: {{net_profit}}; debt ratio: {{debt_ratio}}."
    )

    document.add_heading("Risk Factors", level=2)
    document.add_paragraph("{{risk_factors}}")

    document.add_heading("Review Notes", level=2)
    document.add_paragraph("This draft should be checked against the prospectus and internal review standards.")

    document.save(TEMPLATE_DIR / "due_diligence_template.docx")


def create_cc_memo_template() -> None:
    document = Document()
    set_styles(document)
    document.add_heading("CC Memo Template", level=1)
    document.add_paragraph("Issuer: {{issuer_name}}")
    document.add_paragraph("Bond: {{bond_name}}")

    sections = [
        (
            "Issuer Overview",
            "{{issuer_name}} generated revenue of {{operating_revenue}}, net profit of {{net_profit}}, "
            "and reported a debt ratio of {{debt_ratio}}.",
        ),
        (
            "Bond Overview",
            "{{bond_name}} with issue amount {{issue_amount}}, term {{bond_term}}, coupon {{coupon_rate}}, "
            "and lead underwriter {{lead_underwriter}}.",
        ),
        ("Use of Proceeds", "{{use_of_proceeds}}"),
        ("Credit Highlights", "Credit rating: {{credit_rating}}. Bond rating: {{bond_rating}}. Guarantee: {{guarantor_or_guarantee}}."),
        ("Key Risk Factors", "{{risk_factors}}"),
        ("Notes for Further Review", "Verify all fields, ratings, guarantee language, and financial figures before committee use."),
    ]

    for heading, body in sections:
        document.add_heading(heading, level=2)
        document.add_paragraph(body)

    document.add_paragraph("This memo draft is for educational workflow automation only and is not investment advice.")
    document.save(TEMPLATE_DIR / "cc_memo_template.docx")


def main() -> None:
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
    create_due_diligence_template()
    create_cc_memo_template()


if __name__ == "__main__":
    main()
