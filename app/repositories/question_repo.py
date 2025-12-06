from datetime import datetime
from typing import Dict, List, Optional

from app.schemas.question import Question, QuestionCreate


_QUESTIONS: Dict[int, Question] = {}
_NEXT_ID: int = 1


def _now() -> datetime:
    return datetime.utcnow()


def save_questions_for_content(content_id: int, payload: dict) -> List[Question]:
    """
    content_id is explicitly an int here.
    payload is the Gemini JSON: {"questions": [ ... ]}
    """
    global _NEXT_ID

    gemini_questions = payload.get("questions", [])
    created_questions: List[Question] = []

    for q in gemini_questions:
        q_type = q["type"]

        qc = QuestionCreate(
            content_id=int(content_id),             # 👈 force int just in case
            difficulty=q["difficulty"],
            type=q_type,
            question=q["question"],
            explanation=q.get("explanation"),
            is_verified=False,
            options=q["options"] if q_type == "multiple_choice" else None,
            answer_index=q["answer_index"] if q_type == "multiple_choice" else None,
            answer_bool=q["answer"] if q_type == "true_false" else None,
        )

        q_id = _NEXT_ID
        _NEXT_ID += 1

        question = Question(
            id=q_id,
            created_at=_now(),
            updated_at=_now(),
            **qc.dict(),
        )

        _QUESTIONS[q_id] = question
        created_questions.append(question)

    return created_questions


def get_question(question_id: int) -> Optional[Question]:
    return _QUESTIONS.get(question_id)


def list_questions_for_content(content_id: int) -> List[Question]:
    return [q for q in _QUESTIONS.values() if q.content_id == content_id]


def list_verified_questions_for_content(content_id: int) -> List[Question]:
    return [
        q
        for q in _QUESTIONS.values()
        if q.content_id == content_id and q.is_verified
    ]


def mark_question_verified(question_id: int, is_verified: bool) -> Optional[Question]:
    q = _QUESTIONS.get(question_id)
    if not q:
        return None

    updated = q.copy(update={"is_verified": is_verified, "updated_at": _now()})
    _QUESTIONS[question_id] = updated
    return updated