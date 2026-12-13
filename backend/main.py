import logging

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from backend.database import engine
from backend.logging_config import setup_logging
from backend.rate_limiter import limiter
from backend.routes.chat import router as chat_router
from backend.routes.auth import router as auth_router
from backend.routes.approvals import router as approvals_router


setup_logging()

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Enterprise AI Operations Platform",
    description="AI-powered enterprise operations and customer support API",
    version="1.0.0",
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)


class HealthResponse(BaseModel):
    status: str
    service: str


class ReadinessResponse(BaseModel):
    status: str
    database: str


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Enterprise AI Operations Platform",
    }


@app.get("/ready", response_model=ReadinessResponse, tags=["Health"])
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected",
        }

    except SQLAlchemyError:
        logger.exception("Database readiness check failed")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        )


app.include_router(chat_router, prefix="/api")

app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"],
)

app.include_router(
    approvals_router,
    prefix="/api/approvals",
    tags=["Ticket Approvals"],
)
