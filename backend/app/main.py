from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.api.v1.endpoints import health
from app.api.v1.router import api_router
from app.core.config import settings
from app.database.base import Base
from app.database.session import engine
import app.models  # Ensures all ORM models are registered
from app.utils.errors import AppException

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise-grade Intern Management System (IMS) API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS Middleware to allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """Ensure database tables and all required columns exist on server startup."""
    Base.metadata.create_all(bind=engine)
    try:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE interns ADD COLUMN IF NOT EXISTS phone VARCHAR(50);"))
            conn.execute(text("ALTER TABLE interns ADD COLUMN IF NOT EXISTS start_date DATE;"))
            conn.execute(text("ALTER TABLE interns ADD COLUMN IF NOT EXISTS end_date DATE;"))
            conn.execute(text("ALTER TABLE interns ADD COLUMN IF NOT EXISTS avatar_url VARCHAR(500);"))
            conn.execute(text("ALTER TABLE attendance ADD COLUMN IF NOT EXISTS network_name VARCHAR(100);"))
            conn.execute(text("ALTER TABLE attendance ADD COLUMN IF NOT EXISTS client_ip VARCHAR(50);"))
            conn.execute(text("ALTER TABLE attendance ADD COLUMN IF NOT EXISTS total_working_minutes INTEGER DEFAULT 0;"))
    except Exception as e:
        print(f"Schema migration warning: {e}")


# Include API v1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Top-level direct health check endpoint (/health)
app.include_router(health.router, tags=["Health Check"])


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """Global exception handler for custom AppException classes."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message,
            "error_code": exc.error_code,
            "data": exc.data,
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Global fallback exception handler for unexpected server errors."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An unexpected server error occurred",
            "error_code": "INTERNAL_SERVER_ERROR",
            "data": None if not settings.DEBUG else {"details": str(exc)},
        },
    )


@app.get("/", include_in_schema=False)
def root():
    """Root endpoint redirecting to docs summary."""
    return {
        "project": settings.PROJECT_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health",
    }
