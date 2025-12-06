# app/routers/questions.py
from fastapi import APIRouter, Query
from typing import List, Optional

from app.schemas.question import Question
from app.repositories.questions_repo import list_questions

router = APIRouter(
    prefix="/questions",
    tags=["questions"],
)


@router.get("/", response_model=List[Question])
def get_questions(
    verified: Optional[bool] = Query(
        default=None,
        description="Filter by verification status. true=verified, false=unverified, omit for all.",
    )
):
    """
    Fetch questions, optionally filtered by verification status.

    - GET /questions              -> all questions
    - GET /questions?verified=true   -> only verified
    - GET /questions?verified=false  -> only unverified
    """
    return list_questions(verified=verified)


@router.post("/{question_id}/verify", response_model=Question)
def verify_question(question_id: int):
    """
    Mark a question as verified.
    """
    q = set_verified(question_id, True)
    if q is None:
        raise HTTPException(status_code=404, detail="Question not found")
    return q
