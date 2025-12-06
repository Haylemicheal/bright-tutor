from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.question_model import Question as QuestionModel
from app.schemas.question import Question as QuestionSchema, QuestionCreate


def bulk_create_questions(
    db: Session, question_creates: List[QuestionCreate]
) -> List[QuestionSchema]:
    db_objs: list[QuestionModel] = []
    for qc in question_creates:
        obj = QuestionModel(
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
        )
        db.add(obj)
        db_objs.append(obj)

    db.commit()
    for obj in db_objs:
        db.refresh(obj)

    return [QuestionSchema.model_validate(o) for o in db_objs]


def list_questions(
    db: Session, verified: Optional[bool] = None
) -> List[QuestionSchema]:
    q = db.query(QuestionModel)
    if verified is not None:
        q = q.filter(QuestionModel.is_verified == verified)
    rows = q.order_by(QuestionModel.created_at.desc()).all()
    return [QuestionSchema.model_validate(r) for r in rows]


def set_verified(
    db: Session, question_id: int, verified: bool
) -> Optional[QuestionSchema]:
    obj = db.query(QuestionModel).filter(QuestionModel.id == question_id).first()
    if obj is None:
        return None
    obj.is_verified = verified
    obj.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(obj)
    return QuestionSchema.model_validate(obj)
