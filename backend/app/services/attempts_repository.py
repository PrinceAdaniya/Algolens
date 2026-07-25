from app import models


def get_attempts_for_topic(db, topic_id):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if topic is None:
        return []

    attempts = []
    for problem in topic.problems:
        for attempt in problem.attempts:
            attempts.append({
                "solved_independently": attempt.solved_independently,
                "time_taken_minutes": attempt.time_taken_minutes,
                "hints_used": attempt.hints_used,
                "confidence": attempt.confidence,
            })
    return attempts

def get_weakness_for_all_topics(db):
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
    results.sort(key=lambda r: r["weakness_score"], reverse=True)
    return results