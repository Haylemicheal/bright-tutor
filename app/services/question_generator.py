# math_question_generator.py
import json
from typing import Any, Dict
from app.prompts.question_generation import MATH_QUESTION_PROMPT_TEMPLATE
from app.services.ai_client import generate_with_gemini

def build_math_question_prompt(extracted_content: str) -> str:
    """
    Inject the extracted math content into the math question prompt template.
    """
    return MATH_QUESTION_PROMPT_TEMPLATE.format(content=extracted_content)


def generate_math_questions_from_content(extracted_content: str) -> Dict[str, Any]:
    """
    Uses Gemini to generate 6 math questions (2 easy, 2 medium, 2 hard)
    from the extracted content.

    Returns a Python dict parsed from the JSON response:
    {
      "questions": [ ... ]
    }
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