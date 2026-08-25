import math
from datetime import date
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog
from app.repositories.activity_log import ActivityLogRepository
from app.schemas.activity_log import ActivityLogResponse
from app.schemas.common import PaginatedData


class ActivityLogService:
    """Business Logic Service for Audit Logging & System Event Tracking."""

    @classmethod
    def log_activity(
        cls,
        db: Session,
        action: str,
        user_id: Optional[int] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
    ) -> ActivityLog:
        """Record an audit trail activity entry in database."""
        try:
            return ActivityLogRepository.create(
                db=db,
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                details=details,
                ip_address=ip_address,
            )
        except Exception:
            # Audit logging failure should not crash core application workflow
            db.rollback()
            return None

    @classmethod
    def get_audit_logs(
        cls,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        user_id: Optional[int] = None,
        action: Optional[str] = None,
        entity_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> PaginatedData[ActivityLogResponse]:
        """Admin workflow to retrieve audit trail logs with filtering and pagination."""
        skip = (page - 1) * page_size
        logs, total = ActivityLogRepository.list(
            db=db,
            skip=skip,
            limit=page_size,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            start_date=start_date,
            end_date=end_date,
        )

        items = [ActivityLogResponse.model_validate(l) for l in logs]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
