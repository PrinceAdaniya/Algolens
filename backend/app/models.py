"""
models.py
---------
Defines the database tables as Python classes (SQLAlchemy ORM models).

Schema overview:
  User     -- a person using AlgoLens
  Topic    -- a DSA topic (e.g. "Binary Search", "Arrays")
  Problem  -- a specific problem (e.g. "Two Sum")
  Attempt  -- one recorded attempt at a problem by a user

Relationships:
  - A Problem can belong to MANY Topics, and a Topic can have MANY Problems.
    This many-to-many link is stored in the `problem_topics` junction table.
  - An Attempt belongs to exactly one User and one Problem.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


# ---------------------------------------------------------------------------
# Junction table for the many-to-many relationship between Problems and Topics.
# This is a plain table (not a model class) because it only stores two foreign
# keys linking a problem to a topic. SQLAlchemy manages it automatically via
# the `secondary=` argument on the relationships below.
# ---------------------------------------------------------------------------
problem_topics = Table(
    "problem_topics",
    Base.metadata,
    Column("problem_id", Integer, ForeignKey("problems.id"), primary_key=True),
    Column("topic_id", Integer, ForeignKey("topics.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)

    # One user has many attempts. back_populates keeps both sides in sync.
    attempts = relationship("Attempt", back_populates="user")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

    # Many-to-many: a topic is linked to many problems via problem_topics.
    problems = relationship(
        "Problem",
        secondary=problem_topics,
        back_populates="topics",
    )


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    # Difficulty is a plain string ("Easy"/"Medium"/"Hard") kept simple for the MVP.
    difficulty = Column(String)

    # Many-to-many: a problem can be tagged with several topics.
    topics = relationship(
        "Topic",
        secondary=problem_topics,
        back_populates="problems",
    )

    # One problem has many attempts.
    attempts = relationship("Attempt", back_populates="problem")


class Attempt(Base):
    __tablename__ = "attempts"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys linking this attempt to its user and problem.
    user_id = Column(Integer, ForeignKey("users.id"))
    problem_id = Column(Integer, ForeignKey("problems.id"))

    # Raw signals recorded for each attempt. These feed the analytics engine.
    time_taken_minutes = Column(Integer)
    attempts_count = Column(Integer)
    hints_used = Column(Integer)
    solved_independently = Column(Boolean)
    confidence = Column(Integer)  # self-rated 1-5

    # Automatically set to the current time when the row is created.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship shortcuts back to the parent User and Problem objects.
    user = relationship("User", back_populates="attempts")
    problem = relationship("Problem", back_populates="attempts")