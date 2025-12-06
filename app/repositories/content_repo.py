from typing import List
from sqlalchemy.orm import Session

from app.models.content_model import Content as ContentModel
from app.schemas.content import Content as ContentSchema, ContentCreate


def create_content(
    db: Session, data: ContentCreate, file_path: str, original_filename: str
) -> ContentSchema:
    db_obj = ContentModel(
        topic=data.topic,
        file_path=file_path,
        original_filename=original_filename,
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return ContentSchema.model_validate(db_obj)


def list_contents(db: Session) -> List[ContentSchema]:
    rows = db.query(ContentModel).order_by(ContentModel.uploaded_at.desc()).all()
    return [ContentSchema.model_validate(r) for r in rows]
