from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DailyLogCreateRequest(BaseModel):
    """Payload schema for an intern submitting/updating their daily task log."""

    log_date: date = Field(default_factory=date.today, description="Date for which tasks are logged")
    title: str = Field(..., min_length=2, max_length=255, description="Summary title of the day's tasks")
    tasks_completed: str = Field(..., min_length=5, description="Detailed list of completed tasks")
    tasks_planned: Optional[str] = Field(None, description="Tasks planned for the next day")
    challenges_blockers: Optional[str] = Field(None, description="Any blockers or difficulties faced")
    hours_spent: float = Field(default=8.0, ge=0.5, le=24.0, description="Hours logged for the day")
    link_url: Optional[str] = Field(None, max_length=500, description="Optional link to PR, demo, Figma, or document")


class DailyLogUpdateRequest(BaseModel):
    """Payload schema for updating a pending/declined daily log."""

    title: Optional[str] = Field(None, min_length=2, max_length=255)
    tasks_completed: Optional[str] = Field(None, min_length=5)
    tasks_planned: Optional[str] = None
    challenges_blockers: Optional[str] = None
    hours_spent: Optional[float] = Field(None, ge=0.5, le=24.0)
    link_url: Optional[str] = Field(None, max_length=500)


class DailyLogReviewRequest(BaseModel):
    """Payload schema for a manager accepting or declining a daily log."""

    status: str = Field(..., description="ACCEPTED or DECLINED")
    feedback: Optional[str] = Field(None, description="Optional manager feedback or revision note")


class InternBriefInfo(BaseModel):
    """Flat, recursion-safe intern information DTO."""

    id: int
    user_id: int
    full_name: str
    email: str
    college: Optional[str] = None
    major: Optional[str] = None
    domain: Optional[str] = None
    avatar_url: Optional[str] = None


class ManagerBriefInfo(BaseModel):
    """Flat manager info DTO."""

    id: int
    user_id: int
    full_name: str
    email: str
    department: Optional[str] = None


class DailyLogResponse(BaseModel):
    """Full schema for daily task log responses."""

    id: int
    intern_id: int
    log_date: date
    title: str
    tasks_completed: str
    tasks_planned: Optional[str] = None
    challenges_blockers: Optional[str] = None
    hours_spent: float
    link_url: Optional[str] = None
    status: str
    manager_feedback: Optional[str] = None
    reviewed_by_id: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    intern: Optional[InternBriefInfo] = None
    reviewed_by: Optional[ManagerBriefInfo] = None

    class Config:
        from_attributes = True


class DailyLogListResponse(BaseModel):
    """Paginated list of daily task logs."""

    items: List[DailyLogResponse]
    total: int
    page: int = 1
    page_size: int = 20


class DailyLogStatsResponse(BaseModel):
    """Summary statistics for daily task logs."""

    total_submitted: int = 0
    pending_count: int = 0
    accepted_count: int = 0
    declined_count: int = 0
    total_hours_logged: float = 0.0
