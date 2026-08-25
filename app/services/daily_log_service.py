import logging
from datetime import date, datetime
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.daily_log import DailyTaskLog
from app.models.user import Intern, Manager, User
from app.repositories.daily_log_repository import DailyLogRepository
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.daily_log import (
    DailyLogCreateRequest,
    DailyLogListResponse,
    DailyLogResponse,
    DailyLogStatsResponse,
    InternBriefInfo,
    ManagerBriefInfo,
)
from app.services.notification_service import NotificationService
from app.utils.constants import NotificationType
from app.utils.errors import BadRequestException, ForbiddenException, NotFoundException

logger = logging.getLogger("ims_daily_log_service")


class DailyLogService:
    """Business Logic Service for Intern Daily Task Logging and Manager Review."""

    @classmethod
    def submit_or_update_daily_log(
        cls,
        db: Session,
        intern_user: User,
        payload: DailyLogCreateRequest,
    ) -> DailyLogResponse:
        """
        Intern submits a new daily task log or updates a pending/declined log for a given date.
        """
        intern = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern:
            raise NotFoundException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        existing_log = DailyLogRepository.get_by_intern_and_date(
            db=db,
            intern_id=intern.id,
            log_date=payload.log_date,
        )

        if existing_log:
            if existing_log.status == "ACCEPTED":
                raise BadRequestException(
                    "Your daily log for this date has already been accepted and locked.",
                    error_code="LOG_ALREADY_ACCEPTED",
                )

            # Update existing log and reset status to PENDING
            existing_log.title = payload.title.strip()
            existing_log.tasks_completed = payload.tasks_completed.strip()
            existing_log.tasks_planned = payload.tasks_planned.strip() if payload.tasks_planned else None
            existing_log.challenges_blockers = (
                payload.challenges_blockers.strip() if payload.challenges_blockers else None
            )
            existing_log.hours_spent = payload.hours_spent
            existing_log.link_url = payload.link_url.strip() if payload.link_url else None
            existing_log.status = "PENDING"
            existing_log.manager_feedback = None
            existing_log.reviewed_at = None
            existing_log.updated_at = datetime.utcnow()

            db.commit()
            db.refresh(existing_log)
            log = existing_log
        else:
            log = DailyLogRepository.create(
                db=db,
                intern_id=intern.id,
                log_date=payload.log_date,
                title=payload.title,
                tasks_completed=payload.tasks_completed,
                tasks_planned=payload.tasks_planned,
                challenges_blockers=payload.challenges_blockers,
                hours_spent=payload.hours_spent,
                link_url=payload.link_url,
            )

        # Notify manager if assigned
        if intern.manager and intern.manager.user:
            try:
                NotificationService.create_notification(
                    db=db,
                    user_id=intern.manager.user.id,
                    title=f"Daily Log Submitted: {intern_user.full_name}",
                    message=f"{intern_user.full_name} submitted daily task log for {payload.log_date.strftime('%b %d, %Y')}.",
                    notification_type=NotificationType.SYSTEM,
                    link="/manager/daily-tasks",
                )
            except Exception as e:
                logger.warning(f"Failed to send manager notification for daily log: {e}")

        return cls._to_response_dto(log)

    @classmethod
    def get_intern_logs(
        cls,
        db: Session,
        intern_user: User,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> DailyLogListResponse:
        """Fetch all daily task logs for the logged-in intern."""
        intern = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern:
            raise NotFoundException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        logs, total = DailyLogRepository.list_by_intern(
            db=db,
            intern_id=intern.id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            skip=skip,
            limit=page_size,
        )

        return DailyLogListResponse(
            items=[cls._to_response_dto(l) for l in logs],
            total=total,
            page=page,
            page_size=page_size,
        )

    @classmethod
    def get_intern_log_by_date(
        cls,
        db: Session,
        intern_user: User,
        log_date: date,
    ) -> Optional[DailyLogResponse]:
        """Fetch daily log for a specific date."""
        intern = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern:
            raise NotFoundException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        log = DailyLogRepository.get_by_intern_and_date(db=db, intern_id=intern.id, log_date=log_date)
        if not log:
            return None
        return cls._to_response_dto(log)

    @classmethod
    def get_intern_stats(cls, db: Session, intern_user: User) -> DailyLogStatsResponse:
        """Get aggregate stats for the intern's daily task logs."""
        intern = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern:
            raise NotFoundException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        stats = DailyLogRepository.get_intern_stats(db=db, intern_id=intern.id)
        return DailyLogStatsResponse(**stats)

    @classmethod
    def list_manager_logs(
        cls,
        db: Session,
        manager_user: User,
        status: Optional[str] = None,
        intern_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> DailyLogListResponse:
        """List daily task logs submitted by interns supervised by the manager."""
        manager = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager:
            raise NotFoundException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        # Get all intern IDs supervised by this manager
        supervised_interns = db.query(Intern).filter(Intern.manager_id == manager.id).all()
        intern_ids = [i.id for i in supervised_interns]

        # If manager has no direct assignments yet, fallback to all interns
        if not intern_ids:
            intern_ids = [i.id for i in db.query(Intern).all()]

        skip = (page - 1) * page_size
        logs, total = DailyLogRepository.list_by_manager(
            db=db,
            intern_ids=intern_ids,
            status=status,
            intern_id=intern_id,
            start_date=start_date,
            end_date=end_date,
            skip=skip,
            limit=page_size,
        )

        return DailyLogListResponse(
            items=[cls._to_response_dto(l) for l in logs],
            total=total,
            page=page,
            page_size=page_size,
        )

    @classmethod
    def get_manager_stats(cls, db: Session, manager_user: User) -> DailyLogStatsResponse:
        """Get aggregate stats for supervised daily task logs."""
        manager = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager:
            raise NotFoundException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        supervised_interns = db.query(Intern).filter(Intern.manager_id == manager.id).all()
        intern_ids = [i.id for i in supervised_interns]
        if not intern_ids:
            intern_ids = [i.id for i in db.query(Intern).all()]

        stats = DailyLogRepository.get_manager_stats(db=db, intern_ids=intern_ids)
        return DailyLogStatsResponse(**stats)

    @classmethod
    def review_daily_log(
        cls,
        db: Session,
        manager_user: User,
        log_id: int,
        status: str,
        feedback: Optional[str] = None,
    ) -> DailyLogResponse:
        """Manager accepts or declines a daily task log with optional feedback."""
        manager = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager:
            raise NotFoundException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        norm_status = status.upper().strip()
        if norm_status not in ["ACCEPTED", "DECLINED"]:
            raise BadRequestException(
                "Invalid status. Must be 'ACCEPTED' or 'DECLINED'.",
                error_code="INVALID_STATUS",
            )

        log = DailyLogRepository.get_by_id(db, log_id=log_id)
        if not log:
            raise NotFoundException("Daily task log not found", error_code="LOG_NOT_FOUND")

        log.status = norm_status
        log.manager_feedback = feedback.strip() if feedback else None
        log.reviewed_by_id = manager.id
        log.reviewed_at = datetime.utcnow()
        log.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(log)

        # Notify intern of status update
        if log.intern and log.intern.user:
            try:
                status_emoji = "✅ Accepted" if norm_status == "ACCEPTED" else "❌ Needs Revision"
                msg = f"Your daily task log for {log.log_date.strftime('%b %d, %Y')} was {norm_status.lower()}."
                if feedback:
                    msg += f" Feedback: {feedback}"

                NotificationService.create_notification(
                    db=db,
                    user_id=log.intern.user.id,
                    title=f"Daily Log {status_emoji}",
                    message=msg,
                    notification_type=NotificationType.SYSTEM,
                    link="/intern/daily-tasks",
                )
            except Exception as e:
                logger.warning(f"Failed to send intern notification for daily log review: {e}")

        return cls._to_response_dto(log)

    @staticmethod
    def _to_response_dto(log: DailyTaskLog) -> DailyLogResponse:
        """
        Anti-recursion safe mapper: transforms DailyTaskLog model
        to flat DailyLogResponse schema without traversing circular relations.
        """
        intern_brief = None
        if log.intern and log.intern.user:
            intern_brief = InternBriefInfo(
                id=log.intern.id,
                user_id=log.intern.user.id,
                full_name=log.intern.user.full_name,
                email=log.intern.user.email,
                college=log.intern.college,
                major=log.intern.major,
                avatar_url=log.intern.avatar_url,
            )

        manager_brief = None
        if log.reviewed_by and log.reviewed_by.user:
            manager_brief = ManagerBriefInfo(
                id=log.reviewed_by.id,
                user_id=log.reviewed_by.user.id,
                full_name=log.reviewed_by.user.full_name,
                email=log.reviewed_by.user.email,
                department=log.reviewed_by.department,
            )

        return DailyLogResponse(
            id=log.id,
            intern_id=log.intern_id,
            log_date=log.log_date,
            title=log.title,
            tasks_completed=log.tasks_completed,
            tasks_planned=log.tasks_planned,
            challenges_blockers=log.challenges_blockers,
            hours_spent=log.hours_spent,
            link_url=log.link_url,
            status=log.status,
            manager_feedback=log.manager_feedback,
            reviewed_by_id=log.reviewed_by_id,
            reviewed_at=log.reviewed_at,
            created_at=log.created_at,
            updated_at=log.updated_at,
            intern=intern_brief,
            reviewed_by=manager_brief,
        )
