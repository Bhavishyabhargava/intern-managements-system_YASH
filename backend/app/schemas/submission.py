from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class SubmissionResponse(BaseModel):
    """Pydantic response schema for project submissions."""

    id: int
    intern_id: int
    intern_name: Optional[str] = None
    intern_email: Optional[str] = None
    project_id: Optional[int] = None
    project_name: Optional[str] = None
    title: str
    description: Optional[str] = None
    github_url: Optional[str] = None
    live_demo_url: Optional[str] = None
    file_name: str
    file_size_bytes: Optional[int] = 0
    status: str
    manager_feedback: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)


class SubmissionReviewRequest(BaseModel):
    """Schema for manager review of project submission."""

    status: str  # APPROVED, CHANGES_REQUESTED, UNDER_REVIEW
    manager_feedback: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
