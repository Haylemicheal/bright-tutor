# app/services/answer_reviewer.py
import json
from typing import Any, Dict, List, Optional

import google.generativeai as genai

from app.prompts.answer_review import ANSWER_REVIEW_PROMPT_TEMPLATE
from app.core.config import GEMINI_API_KEY  # ✅ use your existing constant


MODEL_NAME = "gemini-1.5-flash"

# Configure Gemini once at import time
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    # Optional: you can also just log/print and skip raising
    raise RuntimeError("GEMINI_API_KEY is not set in environment")


def _extract_json(text: str) -> Dict[str, Any]:
    """
    Try to parse JSON from the model output.
    Your prompt asks for pure JSON, but this is defensive.
    """
    text = text.strip()

    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and start < end:
        return json.loads(text[start : end + 1])

    raise ValueError("Could not extract JSON from model output")


def review_student_answer(
    *,
    question_type: str,
    question_text: str,
    options: Optional[List[str]],
    correct_answer_text: str,
    student_answer_text: str,
    student_explanation: str,
) -> Dict[str, Any]:
    """
    Call Gemini with ANSWER_REVIEW_PROMPT_TEMPLATE and return parsed JSON.
    """
    options_text = ""
    if question_type == "multiple_choice" and options:
        lines = []
        for idx, opt in enumerate(options):
            label = chr(ord("A") + idx)
            lines.append(f"{label}) {opt}")
        options_text = "\n".join(lines)

    filled_prompt = ANSWER_REVIEW_PROMPT_TEMPLATE.format(
        question_type=question_type,
        question_text=question_text,
        options_text=options_text,
        correct_answer_text=correct_answer_text,
        student_answer_text=student_answer_text,
        student_explanation=student_explanation or "(No text explanation provided.)",
    )

    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(filled_prompt)

    raw_text = response.text or ""
    data = _extract_json(raw_text)

    return {
        "reasoning_quality": data.get("reasoning_quality", "incorrect"),
        "short_judgment": data.get("short_judgment", ""),
        "feedback_to_student": data.get("feedback_to_student", ""),
        "model_explanation": data.get("model_explanation", ""),
    }
