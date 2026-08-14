from datetime import date
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.activity_log import ActivityLog


class ActivityLogRepository:
    """Data Access Layer for ActivityLog entity CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        action: str,
        user_id: Optional[int] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
    ) -> ActivityLog:
        """Create new ActivityLog audit record."""
        log_entry = ActivityLog(
            user_id=user_id,
            action=action.strip(),
            entity_type=entity_type.strip() if entity_type else None,
            entity_id=entity_id,
            details=details,
            ip_address=ip_address,
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry

    @staticmethod
    def list(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        user_id: Optional[int] = None,
        action: Optional[str] = None,
        entity_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Tuple[List[ActivityLog], int]:
        """List audit logs with pagination and multi-field filters."""
        query = db.query(ActivityLog)

        if user_id:
            query = query.filter(ActivityLog.user_id == user_id)
        if action:
            query = query.filter(ActivityLog.action == action)
        if entity_type:
            query = query.filter(ActivityLog.entity_type == entity_type)
        if start_date:
            query = query.filter(ActivityLog.created_at >= start_date)
        if end_date:
            query = query.filter(ActivityLog.created_at <= end_date)

        total = query.count()
        logs = query.order_by(ActivityLog.created_at.desc()).offset(skip).limit(limit).all()
        return logs, total
