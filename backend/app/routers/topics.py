"""
routers/topics.py
-----------------
Read-only API endpoints for topic analytics and recommendations.

Exposes:
    GET /topics/weakness       -- all topics ranked by weakness score.
    GET /recommendations/today -- the top few topics to practise next.

These are GET endpoints because they only READ and return data; nothing is
created or modified (unlike POST /attempts).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.attempts_repository import get_weakness_for_all_topics
from app.services.recommendation_engine import recommend_topics

router = APIRouter()


def get_db():
    """Provide a database session and ensure it is closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/topics/weakness")
def topics_weakness(db: Session = Depends(get_db)):
    """Return every topic with its weakness score, ranked weakest-first."""
    return get_weakness_for_all_topics(db)


@router.get("/recommendations/today")
def recommendations_today(db: Session = Depends(get_db)):
    """Return the top few weakest topics as today's practice recommendations."""
    ranked = get_weakness_for_all_topics(db)
    return recommend_topics(ranked)