# app/models/question_model.py
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.db.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)

    content_id = Column(
        Integer,
        ForeignKey("contents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    topic = Column(String, nullable=True)

    # "easy" | "medium" | "hard"
    difficulty = Column(String, nullable=False)

    # "multiple_choice" | "true_false"
    type = Column(String, nullable=False)

    question = Column(Text, nullable=False)
    explanation = Column(Text, nullable=True)

    # For multiple choice
    options = Column(JSONB, nullable=True)  # stores List[str]
    answer_index = Column(Integer, nullable=True)

    # For true/false
    answer_bool = Column(Boolean, nullable=True)

    is_verified = Column(Boolean, nullable=False, server_default="false")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationship back to Content
    content = relationship("Content", back_populates="questions")
