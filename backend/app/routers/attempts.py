from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models, schemas

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/attempts")
def create_attempt(attempt: schemas.AttemptCreate, db: Session = Depends(get_db)):
    new_attempt = models.Attempt(
        user_id=attempt.user_id,
        problem_id=attempt.problem_id,
        time_taken_minutes=attempt.time_taken_minutes,
        attempts_count=attempt.attempts_count,
        hints_used=attempt.hints_used,
        solved_independently=attempt.solved_independently,
        confidence=attempt.confidence,
    )
    db.add(new_attempt)
    db.commit()
    db.refresh(new_attempt)
    return new_attempt