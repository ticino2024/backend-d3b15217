"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.schemas.common import HealthResponse
from app.db.session import get_db
from app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API is running and healthy"
)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    """Health check endpoint."""
    # Check database connection
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        return HealthResponse(
            status="unhealthy",
            version=settings.APP_VERSION
        )
    
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION
    )
