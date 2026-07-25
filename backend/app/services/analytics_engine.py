"""
analytics_engine.py
-------------------
Pure Python functions that compute a "weakness score" for a topic from its
attempt history. There is deliberately NO database or framework code here, so
these functions can be tested in isolation with plain dictionaries.

Each function takes `attempts`: a list of dicts, where each dict looks like:
    {
        "solved_independently": bool,
        "time_taken_minutes": int,
        "hints_used": int,
        "confidence": int,   # 1-5
    }

Every component score is normalised to the range 0.0 - 1.0 where
HIGHER MEANS WEAKER. They are then combined with fixed, explainable weights.

Weakness formula:
    W = 0.40*F + 0.25*T + 0.20*H + 0.15*R
where
    F = failure rate
    T = time penalty
    H = hint dependency
    R = revision urgency
"""


def failure_rate(attempts):
    """F: fraction of attempts NOT solved independently. Higher = weaker."""
    if not attempts:
        return 0.0
    failures = sum(1 for a in attempts if not a["solved_independently"])
    return failures / len(attempts)


def time_penalty(attempts):
    """T: average solve time vs a 30-minute target, capped at 1.0."""
    if not attempts:
        return 0.0
    total_time = sum(a["time_taken_minutes"] for a in attempts)
    average_time = total_time / len(attempts)
    # Cap at 1.0 so one very slow attempt can't dominate the whole score.
    return min(average_time / 30, 1.0)


def hint_dependency(attempts):
    """H: average hints used vs a ceiling of 3 hints, capped at 1.0."""
    if not attempts:
        return 0.0
    total_hints = sum(a["hints_used"] for a in attempts)
    average_hints = total_hints / len(attempts)
    return min(average_hints / 3, 1.0)


def revision_urgency(attempts):
    """
    R: how urgently this topic needs revision, based on confidence.

    Confidence is 1-5 where HIGH confidence means STRONG. Since our scale is
    "higher = weaker", we invert it with 1 - (avg_confidence / 5) so that low
    confidence produces high urgency.
    """
    if not attempts:
        return 0.0
    total_confidence = sum(a["confidence"] for a in attempts)
    average_confidence = total_confidence / len(attempts)
    return 1 - (average_confidence / 5)


def weakness_score(attempts):
    """
    Combine the four components into a single weakness score in [0, 1].
    Higher score = weaker topic = higher priority to practise.
    """
    if not attempts:
        return 0.0

    F = failure_rate(attempts)
    T = time_penalty(attempts)
    H = hint_dependency(attempts)
    R = revision_urgency(attempts)

    return 0.4 * F + 0.25 * T + 0.20 * H + 0.15 * R