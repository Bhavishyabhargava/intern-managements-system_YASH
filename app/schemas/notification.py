from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.utils.constants import NotificationType


class NotificationResponse(BaseModel):
    """Response schema for Notification representation."""

    id: int
    user_id: int
    title: str
    message: str
    type: NotificationType
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
