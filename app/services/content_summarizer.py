# app/services/content_summarizer.py

from pypdf import PdfReader

from app.services.ai_client import generate_with_gemini
from app.prompts.summary import SUMMARY_PROMPT_TEMPLATE


def _extract_text_from_pdf_path(path: str) -> str:
    """
    Extract text from a PDF file on disk.
    """
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n\n".join(pages)


def build_summary_prompt(extracted_content: str) -> str:
    """
    Injects the extracted content into the summary prompt template.
    """
    return SUMMARY_PROMPT_TEMPLATE.format(content=extracted_content)


def summarize_content_from_pdf(pdf_path: str) -> str:
    """
    High-level helper:
    - extracts text from a PDF
    - asks Gemini for a student-friendly recap
    - returns the summary as a plain string
    """
    extracted = _extract_text_from_pdf_path(pdf_path)

    if not extracted.strip():
        raise ValueError(f"No text could be extracted from PDF: {pdf_path}")

    prompt = build_summary_prompt(extracted)
    summary = generate_with_gemini(prompt)

    return summary  # plain text
