"""Health check endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.session import get_db


router = APIRouter()


@router.get(
    "/",
    summary="Health check",
    description="Check if the API is running",
)
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "Recipe Sharing Platform API is running"}


@router.get(
    "/db",
    summary="Database health check",
    description="Check if the database connection is working",
)
async def database_health_check(db: AsyncSession = Depends(get_db)):
    """Database health check endpoint."""
    try:
        # Try to execute a simple query
        await db.execute(text("SELECT 1"))
        return {"status": "healthy", "message": "Database connection is working"}
    except Exception as e:
        return {"status": "unhealthy", "message": f"Database connection failed: {str(e)}"}
