"""
recommendation_engine.py
------------------------
Pure Python functions that decide WHICH topics to recommend practising next.

This layer is intentionally thin: the heavy lifting (scoring and ranking)
already happened in the analytics engine and the attempts repository. Here we
just apply a selection policy on top of the already-ranked list.
"""


def recommend_topics(ranked_topics, limit=3, min_attempts=1):
    """
    Pick the topics to recommend from an already-ranked (weakest-first) list.

    Args:
        ranked_topics: list of dicts, each with at least "attempt_count",
                       already sorted weakest-first.
        limit:         max number of topics to recommend (default 3).
        min_attempts:  ignore topics with fewer attempts than this (default 1).

    Why min_attempts matters:
        A topic with 0 attempts scores 0.0, which on our "higher = weaker"
        scale looks like a STRONG topic. But 0.0 there really means "no data",
        not "mastered". Filtering these out stops empty topics from being
        mistaken for strengths.
    """
    eligible = [t for t in ranked_topics if t["attempt_count"] >= min_attempts]
    return eligible[:limit]