def recommend_topics(ranked_topics, limit=3, min_attempts=1):
    eligible = [t for t in ranked_topics if t["attempt_count"] >= min_attempts]
    return eligible[:limit]