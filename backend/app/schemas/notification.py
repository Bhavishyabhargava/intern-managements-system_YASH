from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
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


class ScheduleMeetingRequest(BaseModel):
    """Request schema for scheduling a 1-on-1 Sync Meeting with an Intern."""
    intern_id: int = Field(..., description="ID of the intern to meet with")
    title: str = Field(..., description="Meeting Title / Topic")
    scheduled_time: str = Field(..., description="Scheduled Date & Time string")
    meeting_link: Optional[str] = Field(None, description="Google Meet or Video Call link")
    agenda: Optional[str] = Field(None, description="Discussion points / notes")


class ScheduleMeetingResponse(BaseModel):
    """Response schema after scheduling meeting."""
    intern_id: int
    intern_name: str
    title: str
    scheduled_time: str
    meeting_link: str
    agenda: Optional[str] = None
    notification_id: int

    model_config = ConfigDict(from_attributes=True)
