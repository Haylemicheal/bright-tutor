from typing import List, Optional
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.question import Question
from app.repositories.questions_repo import list_questions, set_verified

router = APIRouter(prefix="/questions", tags=["questions"])


@router.get("/", response_model=List[Question])
def get_questions(
    verified: Optional[bool] = Query(
        default=None,
        description="true=verified, false=unverified, omit=all",
    ),
    db: Session = Depends(get_db),
):
    return list_questions(db=db, verified=verified)


@router.post("/{question_id}/verify", response_model=Question)
def verify_question(question_id: int, db: Session = Depends(get_db)):
    q = set_verified(db=db, question_id=question_id, verified=True)
    if q is None:
        raise HTTPException(status_code=404, detail="Question not found")
    return q
