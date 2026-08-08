from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time
import logging

app = FastAPI(
    title="MoneyMate AI API",
    description="API for MoneyMate AI Financial Advisor",
    version="0.1.0"
)

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.exceptions import RequestValidationError
from app.core.exceptions import MoneyMateException
from app.core.handlers import finpilot_exception_handler, validation_exception_handler

# Set up Rate Limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(MoneyMateException, finpilot_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

from app.api.router import api_router
from app.core.config import settings

# Set up CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from starlette.middleware.sessions import SessionMiddleware
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

from fastapi import Request

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")
    return response

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "MoneyMate AI API is running"}

logger = logging.getLogger("api")
START_TIME = time.time()

from app.db.base import Base, engine
from app.db import models  # Import models to register them with SQLAlchemy
from sqlalchemy import text

@app.on_event("startup")
async def startup_event():
    if settings.OPENAI_API_KEY:
        logger.info("OPENAI_API_KEY is configured correctly.")
    else:
        logger.warning("OPENAI_API_KEY is MISSING!")
    
    # Initialize database tables and extensions
    try:
        with engine.connect() as conn:
            if not settings.DATABASE_URI.startswith("sqlite"):
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing database schema: {e}")

import redis as redis_client

@app.get("/health")
async def health_check():
    ai_status = "configured" if settings.OPENAI_API_KEY else "missing_key"
    uptime_seconds = time.time() - START_TIME
    
    # Check Database
    db_status = "unhealthy"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        
    # Check Redis
    redis_status = "unhealthy"
    try:
        r = redis_client.from_url(settings.REDIS_URL, socket_timeout=1)
        r.ping()
        redis_status = "healthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        
    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "unhealthy"

    return {
        "status": overall_status,
        "uptime_seconds": round(uptime_seconds, 2),
        "version": settings.VERSION,
        "ai_provider_status": ai_status,
        "database": db_status,
        "redis": redis_status
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
