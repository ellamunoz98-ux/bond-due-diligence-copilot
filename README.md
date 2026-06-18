# Bond Due Diligence Copilot

Bond Due Diligence Copilot is a simple AI-powered document automation prototype for debt capital markets and bond underwriting workflows. It takes a public bond prospectus PDF, reads simplified due diligence and CC memo Word templates, extracts key bond information, semantically matches relevant prospectus sections, and generates draft Word documents.

The project is designed for an MSc AI application portfolio and is inspired by repetitive document processing tasks in debt capital markets internships. It uses only public or synthetic data and does not require any paid API or OpenAI API.

## Motivation

Bond underwriting and due diligence workflows involve a large amount of repetitive document review. Analysts often need to read prospectuses, identify terms such as issuer name, issue amount, coupon rate, ratings, guarantees, use of proceeds, risk factors, and financial figures, then update internal diligence reports or committee memos.

This prototype shows how a lightweight AI workflow can reduce manual copying, improve review consistency, and create first-pass drafts for human review.

## Why AI Document Automation Matters

In debt capital markets, document automation can help teams:

- extract recurring bond terms from long prospectuses
- map source language to diligence report sections
- reduce manual template updating work
- create consistent first drafts for review
- focus analyst time on judgment, verification, and risk assessment

The system is not intended to replace legal, credit, or investment review. It is a workflow automation demonstration.

## Technical Workflow

1. **PDF parsing**
   - Uses PyMuPDF to extract text from uploaded public bond prospectus PDFs.
   - Cleans excessive whitespace and broken lines.
   - Builds rough sections from likely headings.

2. **Information extraction**
   - Uses rule-based and regex-based patterns to extract:
     - issuer name
     - bond name
     - issue amount
     - bond term
     - coupon rate
     - use of proceeds
     - credit rating
     - bond rating
     - guarantor or guarantee
     - lead underwriter
     - risk factors
     - operating revenue
     - net profit
     - debt ratio
   - Missing fields return `Not found` rather than crashing.

3. **Semantic section matching**
   - Uses `sentence-transformers` to embed template section titles and prospectus text chunks.
   - Applies cosine similarity to match diligence sections to relevant prospectus passages.
   - Outputs a table with template section, matched prospectus text, and similarity score.

4. **Word document generation**
   - Uses `python-docx` to fill placeholders in Word templates.
   - Generates:
     - `generated_due_diligence_report.docx`
     - `generated_cc_memo.docx`
   - If uploaded templates contain no placeholders, the app creates fallback documents with clear headings and extracted information.

5. **Streamlit dashboard**
   - Upload prospectus PDF.
   - Upload due diligence and CC memo templates, or use included sample templates.
   - Run analysis.
   - View extracted fields and semantic matches.
   - Download generated Word documents.

## Project Structure

```text
bond-due-diligence-copilot/
├── app.py
├── requirements.txt
├── README.md
├── src/
│   ├── pdf_parser.py
│   ├── info_extractor.py
│   ├── section_matcher.py
│   ├── docx_generator.py
│   └── memo_generator.py
├── templates/
│   ├── due_diligence_template.docx
│   └── cc_memo_template.docx
└── scripts/
    └── create_sample_templates.py
```

## How To Run Locally

From the project folder:

```bash
pip install -r requirements.txt
streamlit run app.py
```

If the `streamlit` command is not available on your Windows PATH, use:

```bash
python -m streamlit run app.py
```

The first semantic matching run may take longer because `sentence-transformers` downloads the compact embedding model.

## Expected Output

After uploading a public bond prospectus PDF and clicking **Run Analysis**, the app displays:

- extracted bond information table
- semantic matching table between template sections and prospectus text
- download button for a generated due diligence report
- download button for a generated CC memo
- preview of the memo draft

Example generated memo sections:

- Issuer Overview
- Bond Overview
- Use of Proceeds
- Credit Highlights
- Key Risk Factors
- Notes for Further Review

## Template Placeholders

The sample Word templates support these placeholders:

```text
{{issuer_name}}
{{bond_name}}
{{issue_amount}}
{{bond_term}}
{{coupon_rate}}
{{use_of_proceeds}}
{{credit_rating}}
{{bond_rating}}
{{guarantor_or_guarantee}}
{{lead_underwriter}}
{{risk_factors}}
{{operating_revenue}}
{{net_profit}}
{{debt_ratio}}
```

## Limitations

- Regex extraction is intentionally simple and may miss fields in complex or unusual prospectus formats.
- Public PDFs can have scanned pages, tables, or layout artifacts that reduce extraction quality.
- Semantic matching uses text similarity, not legal interpretation.
- The generated documents are first drafts and require human verification.
- The project does not include confidential company data, internal underwriting policies, or private deal documents.

## Future Improvements

- Add OCR support for scanned prospectus pages.
- Improve extraction with layout-aware table parsing.
- Add citation links back to source page numbers.
- Add confidence scores for extracted fields.
- Support more template placeholders and custom section mappings.
- Add unit tests and CI.
- Add optional local LLM summarization while keeping the system free of paid APIs.

## Compliance Disclaimer

This project uses only public or synthetic data and is for educational purposes. It is not investment advice, legal advice, credit advice, or a recommendation to buy or sell any security. All generated outputs should be reviewed by qualified professionals before use.
