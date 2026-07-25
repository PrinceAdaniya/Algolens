"""
attempts_repository.py
----------------------
The "bridge" between the database and the pure analytics engine.

The analytics engine works on plain dicts and knows nothing about the database.
These functions read real rows from the database and convert them into the dict
shape the engine expects, keeping the two layers cleanly separated.
"""

from app import models


def get_attempts_for_topic(db, topic_id):
    """
    Return all attempts for a topic as a list of plain dicts.

    Walks the path:  Topic -> Problems (tagged with it) -> Attempts.
    An attempt has no direct link to a topic; it reaches a topic through the
    problem it belongs to.
    """
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if topic is None:
        return []

    attempts = []
    for problem in topic.problems:          # hop 1: topic -> problems
        for attempt in problem.attempts:    # hop 2: problem -> attempts
            attempts.append({
                "solved_independently": attempt.solved_independently,
                "time_taken_minutes": attempt.time_taken_minutes,
                "hints_used": attempt.hints_used,
                "confidence": attempt.confidence,
            })
    return attempts


def get_weakness_for_all_topics(db):
    """
    Compute the weakness score for every topic and return them ranked
    weakest-first (highest score first).

    Each result dict carries enough context for the frontend to display:
        topic_id, topic_name, weakness_score, attempt_count.
    """
    # Imported here (not at top of file) to avoid a circular import between
    # this repository and the analytics engine.
    from app.services.analytics_engine import weakness_score

    topics = db.query(models.Topic).all()

    results = []
    for topic in topics:
        attempts = get_attempts_for_topic(db, topic.id)
        score = weakness_score(attempts)
        results.append({
            "topic_id": topic.id,
            "topic_name": topic.name,
            "weakness_score": round(score, 3),
            "attempt_count": len(attempts),
        })

    # Sort weakest-first so the topic most in need of practice comes first.
    results.sort(key=lambda r: r["weakness_score"], reverse=True)
    return results