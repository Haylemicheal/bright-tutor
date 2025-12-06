# app/services/question_generator.py
import json
from typing import Any, Dict

from pypdf import PdfReader

from app.prompts.question_generation import MATH_QUESTION_PROMPT_TEMPLATE
from app.services.ai_client import generate_with_gemini


def build_math_question_prompt(extracted_content: str) -> str:
    """
    Inject the extracted math content into the math question prompt template.
    """
    return MATH_QUESTION_PROMPT_TEMPLATE.format(content=extracted_content)


def _extract_text_from_pdf_path(path: str) -> str:
    """
    Extracts text from a PDF on disk.
    """
    reader = PdfReader(path)
    pages: list[str] = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n\n".join(pages)


def generate_math_questions_from_content(extracted_content: str) -> Dict[str, Any]:
    """
    Uses Gemini to generate 6 math questions (2 easy, 2 medium, 2 hard)
    from **already extracted text**.
    """
    if not extracted_content:
        raise ValueError("extracted_content is required")

    prompt = build_math_question_prompt(extracted_content)
    raw_response = generate_with_gemini(prompt)

    # Try parsing JSON directly
    try:
        return json.loads(raw_response)
    except json.JSONDecodeError:
        # Fallback: try to extract the first JSON object from the text
        start = raw_response.find("{")
        end = raw_response.rfind("}")
        if start != -1 and end != -1 and start < end:
            cleaned = raw_response[start : end + 1]
            return json.loads(cleaned)

        raise ValueError(
            "Model response was not valid JSON. Raw response (truncated): "
            + raw_response[:500]
        )


def generate_math_questions_from_pdf_path(pdf_path: str) -> Dict[str, Any]:
    """
    Convenience helper: take a PDF file path, extract text, then generate questions.
    """
    text = _extract_text_from_pdf_path(pdf_path)
    if not text.strip():
        raise ValueError(f"No text could be extracted from PDF: {pdf_path}")
    return generate_math_questions_from_content(text)
