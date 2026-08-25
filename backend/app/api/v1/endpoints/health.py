from datetime import datetime
from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.dependencies import get_db
from app.schemas.common import ResponseModel

router = APIRouter()


@router.get(
    "/health",
    response_model=ResponseModel[dict],
    status_code=status.HTTP_200_OK,
    summary="Backend Health Check",
    description="Returns backend server health status, database connectivity verification, and timestamp.",
)
def check_health(db: Session = Depends(get_db)):
    """Health check endpoint validating server and database state."""
    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return ResponseModel(
        success=True,
        message="Service is healthy",
        data={
            "status": "online",
            "environment": settings.ENVIRONMENT,
            "project_name": settings.PROJECT_NAME,
            "database_status": db_status,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )
