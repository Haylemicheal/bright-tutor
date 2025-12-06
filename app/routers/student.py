# app/routers/student_questions.py (your last snippet)
from typing import List

from fastapi import APIRouter, HTTPException

from app.schemas.question import Question
from app.schemas.student_answer import StudentAnswerRequest, StudentAnswerResponse
from app.repositories import question_repo
from app.services.answer_reviewer import review_student_answer  # <-- NEW

router = APIRouter(
    prefix="/student/questions",
    tags=["student-questions"],
)


@router.post("/{question_id}/answer", response_model=StudentAnswerResponse)
def answer_question(question_id: int, payload: StudentAnswerRequest):
    question = question_repo.get_question(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if not question.is_verified:
        raise HTTPException(status_code=400, detail="Question is not verified")

    # Require some explanation from student
    if not payload.explanation_text and not payload.explanation_audio_url:
        raise HTTPException(
            status_code=400,
            detail="Student must provide explanation_text or explanation_audio_url",
        )

    is_correct = False
    correct_answer_index = None
    correct_answer_bool = None

    # Compute correctness
    if question.type == "multiple_choice":
        if payload.answer_index is None:
            raise HTTPException(
                status_code=400,
                detail="answer_index is required for multiple_choice questions",
            )
        correct_answer_index = question.answer_index
        is_correct = (payload.answer_index == question.answer_index)

    elif question.type == "true_false":
        if payload.answer_bool is None:
            raise HTTPException(
                status_code=400,
                detail="answer_bool is required for true_false questions",
            )
        correct_answer_bool = question.answer_bool
        is_correct = (payload.answer_bool == question.answer_bool)

    else:
        raise HTTPException(status_code=500, detail="Unknown question type")

    # Basic feedback
    feedback = (
        "Correct! Great job 🎉"
        if is_correct
        else "Not quite. Read the explanation to understand the right answer."
    )

    # --- GEMINI REVIEW PART ---

    # Prepare text versions for the prompt
    if question.type == "multiple_choice":
        options = question.options or []
        correct_answer_text = (
            options[question.answer_index]
            if options and question.answer_index is not None
            else ""
        )
        student_answer_text = (
            options[payload.answer_index]
            if options and payload.answer_index is not None
            else ""
        )
    else:  # true_false
        correct_answer_text = "True" if question.answer_bool else "False"
        student_answer_text = (
            "True" if payload.answer_bool is True else "False"
        )

        # In your MATH_QUESTION_PROMPT_TEMPLATE, options are ["True","False"]
        options = ["True", "False"]

    student_explanation = payload.explanation_text or (
        f"(audio explanation at {payload.explanation_audio_url})"
        if payload.explanation_audio_url
        else ""
    )

    try:
        review = review_student_answer(
            question_type=question.type,
            question_text=question.question,
            options=options,
            correct_answer_text=correct_answer_text,
            student_answer_text=student_answer_text,
            student_explanation=student_explanation,
        )
    except Exception as e:
        # Fail soft: still return correctness, just skip review if Gemini breaks
        review = {
            "reasoning_quality": None,
            "short_judgment": "",
            "feedback_to_student": "",
            "model_explanation": "",
        }

    return StudentAnswerResponse(
        is_correct=is_correct,
        correct_answer_index=correct_answer_index,
        correct_answer_bool=correct_answer_bool,
        teacher_explanation=question.explanation,
        student_explanation_text=payload.explanation_text,
        student_explanation_audio_url=payload.explanation_audio_url,
        feedback_message=feedback,
        reasoning_quality=review["reasoning_quality"],
        reasoning_short_judgment=review["short_judgment"],
        reasoning_feedback_to_student=review["feedback_to_student"],
        reasoning_model_explanation=review["model_explanation"],
    )
