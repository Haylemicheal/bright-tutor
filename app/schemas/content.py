from pydantic import BaseModel
from datetime import datetime


class ContentCreate(BaseModel):
    topic: str


class Content(BaseModel):
    id: int
    topic: str
    file_path: str
    original_filename: str
    uploaded_at: datetime

    class Config:
        orm_mode = True
