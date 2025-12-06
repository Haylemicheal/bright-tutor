from datetime import datetime
from typing import List, Optional, Literal

from pydantic import BaseModel


# Shared fields
class QuestionBase(BaseModel):
    content_id: int  # FK to Content.id
    topic: Optional[str] = None  # optional, if you want to denormalize topic from Content

    difficulty: Literal["easy", "medium", "hard"]
    type: Literal["multiple_choice", "true_false"]

    question: str
    explanation: Optional[str] = None

    # Multiple-choice fields (for type == "multiple_choice")
    options: Optional[List[str]] = None  # e.g. ["2", "3", "4", "5"]
    answer_index: Optional[int] = None   # index in options (0–3)

    # True/false field (for type == "true_false")
    answer_bool: Optional[bool] = None   # True or False

    # Teacher verification flag
    is_verified: bool = False


class QuestionCreate(QuestionBase):
    """
    Used when creating questions (e.g. after Gemini generation).
    `created_at`/`updated_at` are set by DB layer.
    """
    pass


class Question(QuestionBase):
    """
    Response model (what you return from API).
    """
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
