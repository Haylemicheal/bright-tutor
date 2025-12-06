# app/db/database.py
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Prefer DATABASE_URL from env (works inside Docker)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://bright_tutor:bright_tutor_password@localhost:5898/bright_tutor",
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


# FastAPI dependency: get a DB session per-request
from sqlalchemy.orm import Session
from fastapi import Depends


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
