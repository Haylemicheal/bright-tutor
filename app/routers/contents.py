# app/routers/contents.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
import os
import time

from app.core.config import UPLOAD_DIR
from app.schemas.content import Content, ContentCreate
from app.schemas.question import QuestionCreate
from app.repositories.content_repo import create_content, list_contents
from app.repositories.questions_repo import bulk_create_questions
from app.services.question_generator import generate_math_questions_from_content
from app.services.content_summarizer import summarize_content_from_pdf


router = APIRouter(
    prefix="/contents",
    tags=["contents"],
)


@router.post("/upload", response_model=Content)
async def upload_content(topic: str = Form(...), file: UploadFile = File(...)):
    """
    Teacher uploads a document for a given topic.
    - topic: short text describing what this document covers
    - file: PDF attachment
    """
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    safe_name = file.filename.replace(" ", "_")
    filename = f"{int(time.time() * 1000)}_{safe_name}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save PDF to disk
    with open(file_path, "wb") as f:
        f.write(await file.read())

    content_in = ContentCreate(topic=topic)

    # 1) Save content in our content "DB"
    content = create_content(
        data=content_in,
        file_path=file_path,
        original_filename=file.filename,
    )

    # 2) Generate questions (KEEPING YOUR EXISTING CALL)
    raw_questions = generate_math_questions_from_content(content.file_path)
    # print(raw_questions)  # you already tested this

    # 3) Map raw_questions -> List[QuestionCreate]
    #    Adjust the keys in this loop if your JSON structure is different.
    items = raw_questions.get("questions", [])

    question_creates: List[QuestionCreate] = []
    for item in items:
        qc = QuestionCreate(
            content_id=content.id,
            topic=content.topic,
            difficulty=item["difficulty"],
            type=item["type"],
            question=item["question"],
            explanation=item.get("explanation"),
            options=item.get("options"),
            answer_index=item.get("answer_index"),
            answer_bool=item.get("answer_bool"),
            is_verified=False,
        )
        question_creates.append(qc)

    # 4) Save generated questions to our question "DB"
    bulk_create_questions(question_creates)

    summary = summarize_content_from_pdf(content.file_path)
    print("Summary recap for content", content.id)
    print(summary)

    # 5) Response still just returns the content for now
    return content


@router.get("/", response_model=List[Content])
def get_contents():
    """
    List uploaded contents (for now, all of them).
    """
    return list_contents()
