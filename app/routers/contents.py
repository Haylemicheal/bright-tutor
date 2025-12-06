from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import os, time

from app.db.database import get_db
from app.core.config import UPLOAD_DIR
from app.schemas.content import Content, ContentCreate
from app.repositories.content_repo import create_content, list_contents
from app.repositories.question_repo import bulk_create_questions
from app.services.question_generator import generate_math_questions_from_content

router = APIRouter(prefix="/contents", tags=["contents"])


@router.post("/upload", response_model=Content)
async def upload_content(
    topic: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    safe_name = file.filename.replace(" ", "_")
    filename = f"{int(time.time() * 1000)}_{safe_name}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    content_in = ContentCreate(topic=topic)
    content = create_content(
        db=db, data=content_in, file_path=file_path, original_filename=file.filename
    )

    # your existing generation call (just example, keep what works)
    raw_questions = generate_math_questions_from_content(file_path)
    # map raw_questions -> List[QuestionCreate] (you already had this)
    # bulk_create_questions(db=db, question_creates=question_creates)

    return content


@router.get("/", response_model=List[Content])
def get_contents(db: Session = Depends(get_db)):
    return list_contents(db)
