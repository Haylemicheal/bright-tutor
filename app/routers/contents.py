# app/routers/contents.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
import os
import time

from app.core.config import UPLOAD_DIR
from app.schemas.content import Content, ContentCreate
from app.repositories.content_repo import create_content, list_contents

from app.services.question_generator import generate_math_questions_from_content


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

    # Simple unique filename: timestamp + original name
    safe_name = file.filename.replace(" ", "_")
    filename = f"{int(time.time() * 1000)}_{safe_name}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save PDF to disk
    with open(file_path, "wb") as f:
        f.write(await file.read())

    content_in = ContentCreate(topic=topic)

    content = create_content(
        data=content_in,
        file_path=file_path,
        original_filename=file.filename,
    )
    questions = generate_math_questions_from_content(content.file_path)
    print(questions)
    return content


@router.get("/", response_model=List[Content])
def get_contents():
    """
    List uploaded contents (for now, all of them).
    """
    return list_contents()
