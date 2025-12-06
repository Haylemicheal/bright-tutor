# app/repositories/content_repo.py
from datetime import datetime
from typing import List

from app.schemas.content import Content, ContentCreate

_contents: List[Content] = []
_next_id = 1


def create_content(
    data: ContentCreate, file_path: str, original_filename: str
) -> Content:
    global _next_id

    content = Content(
        id=_next_id,
        topic=data.topic,
        file_path=file_path,
        original_filename=original_filename,
        uploaded_at=datetime.utcnow(),
    )
    _contents.append(content)
    _next_id += 1
    return content


def list_contents() -> List[Content]:
    return _contents
