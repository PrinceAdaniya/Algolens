from fastapi import FastAPI
from app.routers import attempts

app = FastAPI()

app.include_router(attempts.router)