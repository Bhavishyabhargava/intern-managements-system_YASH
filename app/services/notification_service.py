import math
from typing import Optional
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.user import User
from app.repositories.notification import NotificationRepository
from app.schemas.common import PaginatedData
from app.schemas.notification import NotificationResponse
from app.utils.constants import NotificationType
from app.utils.errors import NotFoundException


class NotificationService:
    """Business Logic Service for System Notifications."""

    @classmethod
    def create_notification(
        cls,
        db: Session,
        user_id: int,
        title: str,
        message: str,
        notification_type: str = NotificationType.INFO.value,
    ) -> Notification:
        """Helper to create persistent notification for a user."""
        return NotificationRepository.create(
            db=db,
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
        )

    @classmethod
    def list_user_notifications(
        cls,
        db: Session,
        current_user: User,
        page: int = 1,
        page_size: int = 10,
        is_read_filter: Optional[bool] = None,
    ) -> PaginatedData[NotificationResponse]:
        """Fetch notifications belonging to calling user with pagination and optional read filter."""
        skip = (page - 1) * page_size
        notifications, total = NotificationRepository.list_by_user(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=page_size,
            is_read_filter=is_read_filter,
        )

        items = [NotificationResponse.model_validate(n) for n in notifications]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def mark_notification_read(
        cls,
        db: Session,
        current_user: User,
        notification_id: int,
    ) -> NotificationResponse:
        """
        Mark a notification as read.
        Enforces user ownership check (notification.user_id == current_user.id).
        """
        notification = NotificationRepository.get_by_id(db, notification_id=notification_id)
        if not notification or notification.user_id != current_user.id:
            raise NotFoundException("Notification not found", error_code="NOTIFICATION_NOT_FOUND")

        updated_notification = NotificationRepository.mark_as_read(db=db, db_notification=notification)
        return NotificationResponse.model_validate(updated_notification)
