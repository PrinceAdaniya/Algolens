"""
schemas.py
----------
Pydantic models that define the SHAPE of data coming into (and going out of)
the API. FastAPI uses these to validate requests automatically.

Note: these are separate from the SQLAlchemy models in models.py.
  - models.py  = how data is stored in the database
  - schemas.py = how data looks when sent over the API
Keeping them separate is a deliberate design choice (separation of concerns).
"""

from pydantic import BaseModel


class AttemptCreate(BaseModel):
    """Shape of the JSON body required to create a new attempt via POST /attempts."""

    user_id: int
    problem_id: int
    time_taken_minutes: int
    attempts_count: int
    hints_used: int
    solved_independently: bool
    confidence: int