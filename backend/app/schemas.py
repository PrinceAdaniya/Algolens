from pydantic import BaseModel

class AttemptCreate(BaseModel):
    user_id: int
    problem_id: int
    time_taken_minutes: int
    attempts_count: int
    hints_used: int
    solved_independently: bool
    confidence: int