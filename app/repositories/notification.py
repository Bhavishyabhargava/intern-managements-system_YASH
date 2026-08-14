from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.utils.constants import NotificationType


class NotificationRepository:
    """Data Access Layer for Notification entity CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        user_id: int,
        title: str,
        message: str,
        notification_type: str = NotificationType.INFO.value,
    ) -> Notification:
        """Create new Notification record."""
        notification = Notification(
            user_id=user_id,
            title=title.strip(),
            message=message.strip(),
            type=notification_type,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def get_by_id(db: Session, notification_id: int) -> Optional[Notification]:
        """Fetch Notification record by primary key ID."""
        return db.query(Notification).filter(Notification.id == notification_id).first()

    @staticmethod
    def list_by_user(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 10,
        is_read_filter: Optional[bool] = None,
    ) -> Tuple[List[Notification], int]:
        """List notifications for a specific user with pagination and optional is_read filter."""
        query = db.query(Notification).filter(Notification.user_id == user_id)

        if is_read_filter is not None:
            query = query.filter(Notification.is_read == is_read_filter)

        total = query.count()
        notifications = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
        return notifications, total

    @staticmethod
    def mark_as_read(db: Session, db_notification: Notification) -> Notification:
        """Mark notification as read."""
        db_notification.is_read = True
        db.add(db_notification)
        db.commit()
        db.refresh(db_notification)
        return db_notification
