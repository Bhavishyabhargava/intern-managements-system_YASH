import logging
from datetime import date, datetime
from typing import List, Optional, Tuple
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.daily_log import DailyTaskLog
from app.models.user import Intern, User

logger = logging.getLogger("ims_daily_log_repository")


class DailyLogRepository:
    """Data Access Layer for DailyTaskLog entity operations."""

    @staticmethod
    def create(
        db: Session,
        intern_id: int,
        log_date: date,
        title: str,
        tasks_completed: str,
        tasks_planned: Optional[str] = None,
        challenges_blockers: Optional[str] = None,
        hours_spent: float = 8.0,
        link_url: Optional[str] = None,
    ) -> DailyTaskLog:
        """Create a new daily task log record."""
        log = DailyTaskLog(
            intern_id=intern_id,
            log_date=log_date,
            title=title.strip(),
            tasks_completed=tasks_completed.strip(),
            tasks_planned=tasks_planned.strip() if tasks_planned else None,
            challenges_blockers=challenges_blockers.strip() if challenges_blockers else None,
            hours_spent=hours_spent,
            link_url=link_url.strip() if link_url else None,
            status="PENDING",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def get_by_id(db: Session, log_id: int) -> Optional[DailyTaskLog]:
        """Fetch daily log by ID with eager loading."""
        return (
            db.query(DailyTaskLog)
            .options(
                joinedload(DailyTaskLog.intern).joinedload(Intern.user),
                joinedload(DailyTaskLog.reviewed_by),
            )
            .filter(DailyTaskLog.id == log_id)
            .first()
        )

    @staticmethod
    def get_by_intern_and_date(
        db: Session,
        intern_id: int,
        log_date: date,
    ) -> Optional[DailyTaskLog]:
        """Fetch daily log for a specific intern and date."""
        return (
            db.query(DailyTaskLog)
            .options(
                joinedload(DailyTaskLog.intern).joinedload(Intern.user),
                joinedload(DailyTaskLog.reviewed_by),
            )
            .filter(DailyTaskLog.intern_id == intern_id, DailyTaskLog.log_date == log_date)
            .first()
        )

    @staticmethod
    def list_by_intern(
        db: Session,
        intern_id: int,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> Tuple[List[DailyTaskLog], int]:
        """List daily logs submitted by an intern with filters and pagination."""
        query = (
            db.query(DailyTaskLog)
            .options(
                joinedload(DailyTaskLog.intern).joinedload(Intern.user),
                joinedload(DailyTaskLog.reviewed_by),
            )
            .filter(DailyTaskLog.intern_id == intern_id)
        )

        if status and status.upper() != "ALL":
            query = query.filter(DailyTaskLog.status == status.upper())
        if start_date:
            query = query.filter(DailyTaskLog.log_date >= start_date)
        if end_date:
            query = query.filter(DailyTaskLog.log_date <= end_date)

        total = query.count()
        logs = query.order_by(DailyTaskLog.log_date.desc()).offset(skip).limit(limit).all()
        return logs, total

    @staticmethod
    def list_by_manager(
        db: Session,
        intern_ids: List[int],
        status: Optional[str] = None,
        intern_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> Tuple[List[DailyTaskLog], int]:
        """List daily logs submitted by interns supervised by a manager."""
        if not intern_ids:
            return [], 0

        query = (
            db.query(DailyTaskLog)
            .options(
                joinedload(DailyTaskLog.intern).joinedload(Intern.user),
                joinedload(DailyTaskLog.reviewed_by),
            )
            .filter(DailyTaskLog.intern_id.in_(intern_ids))
        )

        if intern_id and intern_id in intern_ids:
            query = query.filter(DailyTaskLog.intern_id == intern_id)
        if status and status.upper() != "ALL":
            query = query.filter(DailyTaskLog.status == status.upper())
        if start_date:
            query = query.filter(DailyTaskLog.log_date >= start_date)
        if end_date:
            query = query.filter(DailyTaskLog.log_date <= end_date)

        total = query.count()
        logs = query.order_by(DailyTaskLog.log_date.desc(), DailyTaskLog.created_at.desc()).offset(skip).limit(limit).all()
        return logs, total

    @staticmethod
    def get_intern_stats(db: Session, intern_id: int) -> dict:
        """Aggregate stats for an intern's daily task logs."""
        logs = db.query(DailyTaskLog).filter(DailyTaskLog.intern_id == intern_id).all()
        total_hours = sum(log.hours_spent for log in logs)
        pending = sum(1 for log in logs if log.status == "PENDING")
        accepted = sum(1 for log in logs if log.status == "ACCEPTED")
        declined = sum(1 for log in logs if log.status == "DECLINED")

        return {
            "total_submitted": len(logs),
            "pending_count": pending,
            "accepted_count": accepted,
            "declined_count": declined,
            "total_hours_logged": round(total_hours, 1),
        }

    @staticmethod
    def get_manager_stats(db: Session, intern_ids: List[int]) -> dict:
        """Aggregate stats for all logs under a manager's supervision."""
        if not intern_ids:
            return {
                "total_submitted": 0,
                "pending_count": 0,
                "accepted_count": 0,
                "declined_count": 0,
                "total_hours_logged": 0.0,
            }

        logs = db.query(DailyTaskLog).filter(DailyTaskLog.intern_id.in_(intern_ids)).all()
        total_hours = sum(log.hours_spent for log in logs)
        pending = sum(1 for log in logs if log.status == "PENDING")
        accepted = sum(1 for log in logs if log.status == "ACCEPTED")
        declined = sum(1 for log in logs if log.status == "DECLINED")

        return {
            "total_submitted": len(logs),
            "pending_count": pending,
            "accepted_count": accepted,
            "declined_count": declined,
            "total_hours_logged": round(total_hours, 1),
        }
