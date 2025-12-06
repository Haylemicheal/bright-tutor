# app/repositories/question_repo.py
from datetime import datetime
from typing import List, Optional

from app.schemas.question import Question, QuestionCreate

_questions: List[Question] = []


def bulk_create_questions(question_creates: List[QuestionCreate]) -> List[Question]:
    """
    Save multiple questions at once.
    """
    saved: List[Question] = []

    for qc in question_creates:
        question_id = len(_questions) + 1
        now = datetime.utcnow()

        q = Question(
            id=question_id,
            content_id=qc.content_id,
            topic=qc.topic,
            difficulty=qc.difficulty,
            type=qc.type,
            question=qc.question,
            explanation=qc.explanation,
            options=qc.options,
            answer_index=qc.answer_index,
            answer_bool=qc.answer_bool,
            is_verified=qc.is_verified,
            created_at=now,
            updated_at=now,
        )
        _questions.append(q)
        saved.append(q)

    return saved


def list_all_questions() -> List[Question]:
    return _questions


def list_questions(verified: Optional[bool] = None) -> List[Question]:
    if verified is None:
        return _questions
    return [q for q in _questions if q.is_verified == verified]


def get_question(question_id: int) -> Optional[Question]:
    """
    Find a question by ID in the in-memory store.
    """
    for q in _questions:
        if q.id == question_id:
            return q
    return None


def set_verified(question_id: int, verified: bool = True) -> Optional[Question]:
    """
    Set is_verified flag for a question and update updated_at.
    Returns the updated Question or None if not found.
    """
    q = get_question(question_id)
    if q is None:
        return None

    q.is_verified = verified
    q.updated_at = datetime.utcnow()
    return q
