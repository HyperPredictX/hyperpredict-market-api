from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.v1.app import v1_app

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="A FastAPI server for the project.",
    version="1.0.0",
)

ALLOWED_ORIGINS = [
    "http://127.0.0.1:5173",
    "https://127.0.0.1:5173",
    "https://stg.app.hyperpredict.app",
    settings.FRONTEND_URL,
    settings.DEV_FRONTEND_URL,
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Welcome to the FastAPI Applicatoin!"}


@app.get("/up")
def health_check():
    """
    Health check endpoint.
    """
    return {"message": "up"}


app.mount("/app/v1", v1_app)
