from fastapi import FastAPI
from app.core.config import settings
from app.v1.price import router as price_router

v1_app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Version 1 of the  FastAPI Applicatoin",
    version="1.0.0",
)
v1_app.include_router(price_router)
v1_app
