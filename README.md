# Bright Tutor

Bright Tutor is an AI-powered math tutoring backend built with **FastAPI**.

Teachers can upload math PDFs, automatically generate practice questions, verify and curate them, and students can answer questions while an LLM (e.g. Gemini) reviews their reasoning and gives targeted feedback.

---

## Features

### 👩‍🏫 Teacher Flow

- **Upload content**

  - `POST /contents/upload`
  - Upload a **PDF** and a short **topic** description.
  - The file is saved under `UPLOAD_DIR` with a safe, timestamped filename.
- **Automatic question generation**

  - After upload, Bright Tutor:
    - Calls `generate_math_questions_from_content(content.file_path)` to generate math questions from the PDF.
    - Maps raw JSON → `QuestionCreate` objects.
    - Persists them via `bulk_create_questions(question_creates)`.
- **Content summarization**

  - Calls `summarize_content_from_pdf(content.file_path)` to produce a textual summary of the uploaded PDF (currently logged to console).
- **List uploaded contents**

  - `GET /contents`
  - Returns a list of all uploaded `Content` items.

### ✅ Question Management (Teacher / Admin)

- **List questions**

  - `GET /questions`
  - Optional query param:
    - `verified=true` → only verified questions
    - `verified=false` → only unverified questions
    - omit → all questions
- **Verify a question**

  - `POST /questions/{question_id}/verify`
  - Marks a question as verified so students can safely use it.
  - Returns `404` if the question does not exist.

### 🧑‍🎓 Student Flow

- **Answer a verified question**

  - `POST /student/questions/{question_id}/answer`
  - Request body: `StudentAnswerRequest` (e.g. `answer_index` or `answer_bool` plus explanation).
- **Validation rules**

  - Question must exist, otherwise `404`.
  - Question must be **verified**, otherwise `400`.
  - Student must provide either:
    - `explanation_text` **or**
    - `explanation_audio_url`
      Otherwise `400`.
- **Supported question types**

  - `multiple_choice`
    - Requires `answer_index` in the payload.
    - Backend compares `payload.answer_index` with `question.answer_index`.
  - `true_false`
    - Requires `answer_bool` in the payload.
    - Backend compares `payload.answer_bool` with `question.answer_bool`.
- **LLM-based reasoning review**

  - Bright Tutor calls `review_student_answer(...)` with:
    - `question_type`
    - `question_text`
    - `options`
    - `correct_answer_text`
    - `student_answer_text`
    - `student_explanation` (text or a note pointing to audio)
  - The LLM responds with:
    - `reasoning_quality`
    - `short_judgment`
    - `feedback_to_student`
    - `model_explanation`
  - If the review fails (e.g. LLM error), the app **fails soft**:
    - Still returns correctness
    - Leaves reasoning fields empty / `None`.
- **Student response**

  - `StudentAnswerResponse` includes:
    - `is_correct`
    - `correct_answer_index` / `correct_answer_bool`
    - `teacher_explanation` (from `question.explanation`)
    - `student_explanation_text`
    - `student_explanation_audio_url`
    - `feedback_message` (simple “Correct!” / “Not quite…”)
    - `reasoning_quality`
    - `reasoning_short_judgment`
    - `reasoning_feedback_to_student`
    - `reasoning_model_explanation`

---

## Tech Stack

- **Language**: Python 3.10+ (recommended)
- **Framework**: FastAPI
- **API Server**: Uvicorn
- **Persistence**: `app.repositories.*` (can be in-memory, SQLite, or another DB depending on your implementation)
- **AI Services**:
  - `app.services.question_generator.generate_math_questions_from_content`
  - `app.services.content_summarizer.summarize_content_from_pdf`
  - `app.services.answer_reviewer.review_student_answer` (LLM-based reasoning review)

---

## Project Structure (simplified)

```text
app/
  core/
    config.py           # contains UPLOAD_DIR and other settings
  routers/
    contents.py         # Upload and list content
    questions.py        # List / verify questions
    student_questions.py# Student answers & LLM review
  schemas/
    content.py          # Content, ContentCreate
    question.py         # Question, QuestionCreate
    student_answer.py   # StudentAnswerRequest, StudentAnswerResponse
  repositories/
    content_repo.py     # create_content, list_contents
    questions_repo.py   # bulk_create_questions, list_questions, set_verified, get_question
  services/
    question_generator.py# generate_math_questions_from_content
    content_summarizer.py# summarize_content_from_pdf
    answer_reviewer.py   # review_student_answer
main.py                  # FastAPI app, includes routers
```
