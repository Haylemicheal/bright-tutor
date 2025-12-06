# app/schemas/student_answer.py
from pydantic import BaseModel
from typing import Optional

class StudentAnswerRequest(BaseModel):
    answer_index: Optional[int] = None
    answer_bool: Optional[bool] = None
    explanation_text: Optional[str] = None
    explanation_audio_url: Optional[str] = None


class StudentAnswerResponse(BaseModel):
    is_correct: bool
    correct_answer_index: Optional[int] = None
    correct_answer_bool: Optional[bool] = None
    teacher_explanation: Optional[str] = None
    student_explanation_text: Optional[str] = None
    student_explanation_audio_url: Optional[str] = None
    feedback_message: str

    # NEW: Gemini review
    reasoning_quality: Optional[str] = None
    reasoning_short_judgment: Optional[str] = None
    reasoning_feedback_to_student: Optional[str] = None
    reasoning_model_explanation: Optional[str] = None
