def failure_rate(attempts):
    if not attempts:
        return 0.0
    failures = sum(1 for a in attempts if not a["solved_independently"])
    return failures / len(attempts)

def time_penalty(attempts):
    if not attempts:
        return 0.0
    total_time = sum(a["time_taken_minutes"] for a in attempts)
    average_time = total_time / len(attempts)
    return min(average_time / 30, 1.0)

def hint_dependency(attempts):
    if not attempts:
        return 0.0
    total_hints = sum(a["hints_used"] for a in attempts)
    average_hints = total_hints / len(attempts)
    return min(average_hints / 3, 1.0)

def revision_urgency(attempts):
    if not attempts:
        return 0.0
    total_confidence = sum(a["confidence"] for a in attempts)
    average_confidence = total_confidence / len(attempts)
    return 1 - (average_confidence / 5)

def weakness_score(attempts):
    if not attempts:
        return 0.0
    F = failure_rate(attempts)
    T = time_penalty(attempts)
    H = hint_dependency(attempts)
    R = revision_urgency(attempts)
    return 0.4 * F + 0.25 * T + 0.20 * H + 0.15 * R