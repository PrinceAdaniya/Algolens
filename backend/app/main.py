"""
main.py
-------
The FastAPI application entry point.

This file is intentionally small: it creates the app and wires in the routers.
All real logic lives in the routers/ and services/ modules. Think of this as
the switchboard that connects the pieces together.

Run the server with:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI

from app.routers import attempts, topics

# Create the application object. Uvicorn looks for this `app` variable
# (that's the "app" in "app.main:app").
app = FastAPI()

# Attach each router so its endpoints become reachable.
app.include_router(attempts.router)   # POST /attempts
app.include_router(topics.router)     # GET /topics/weakness, GET /recommendations/today