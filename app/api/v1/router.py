from fastapi import APIRouter
from app.api.v1.endpoints import admin, ai, auth, chat, daily_log, health, intern, manager, notification, submission

api_router = APIRouter()

# Include Daily Task Logs endpoints (/api/v1/daily-logs)
api_router.include_router(daily_log.router, prefix="/daily-logs", tags=["Daily Task Logs"])

# Include 1-on-1 Chat endpoints (/api/v1/chat)
api_router.include_router(chat.router, prefix="/chat", tags=["1-on-1 Direct Chat"])

# Include AI & Intelligent Features endpoints (/api/v1/ai)
api_router.include_router(ai.router, tags=["AI & Intelligent Features"])

# Include Admin endpoints (/api/v1/admin)
api_router.include_router(admin.router, prefix="/admin", tags=["Admin Management"])

# Include Manager endpoints (/api/v1/manager)
api_router.include_router(manager.router, prefix="/manager", tags=["Manager Management"])

# Include Intern endpoints (/api/v1/intern)
api_router.include_router(intern.router, prefix="/intern", tags=["Intern Management"])

# Include Project Submission endpoints (/api/v1/submissions)
api_router.include_router(submission.router, prefix="/submissions", tags=["Project Submissions"])

# Include Notification endpoints (/api/v1/notifications)
api_router.include_router(notification.router, prefix="/notifications", tags=["Notification System"])

# Include Authentication endpoints (/api/v1/auth)
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

# Include Health endpoints
api_router.include_router(health.router, tags=["Health"])
