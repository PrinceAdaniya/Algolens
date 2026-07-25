"""
routers/attempts.py
-------------------
API endpoints for creating attempts.

Currently exposes:
    POST /attempts  -- record a new problem-solving attempt.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import models, schemas

router = APIRouter()


def get_db():
    """
    Provide a database session to an endpoint and guarantee it is closed
    afterwards, even if an error occurs. FastAPI calls this via Depends().
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/attempts")
def create_attempt(attempt: schemas.AttemptCreate, db: Session = Depends(get_db)):
    """
    Create and save a new attempt.

    FastAPI validates the incoming JSON against schemas.AttemptCreate before
    this function runs, so `attempt` is guaranteed to have the right fields.
    """
    new_attempt = models.Attempt(
        user_id=attempt.user_id,
        problem_id=attempt.problem_id,
        time_taken_minutes=attempt.time_taken_minutes,
        attempts_count=attempt.attempts_count,
        hints_used=attempt.hints_used,
        solved_independently=attempt.solved_independently,
        confidence=attempt.confidence,
    )
    db.add(new_attempt)       # stage the new row
    db.commit()               # write it to the database
    db.refresh(new_attempt)   # reload it so we get the auto-generated id/created_at
    return new_attempt