from fastapi import FastAPI
from app.routers import attempts, topics

app = FastAPI()

app.include_router(attempts.router)
app.include_router(topics.router)