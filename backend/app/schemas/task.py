from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator
from app.utils.constants import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    """Base shared Task properties."""

    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: Optional[date] = None

    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Task title cannot be empty")
        return v.strip()


class TaskCreate(TaskBase):
    """Payload schema for Manager creating and assigning a new Task."""

    project_id: int
    intern_id: Optional[int] = None


class TaskUpdateManager(BaseModel):
    """Payload schema for Manager updating a Task."""

    title: Optional[str] = None
    description: Optional[str] = None
    intern_id: Optional[int] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    progress: Optional[int] = None
    deadline: Optional[date] = None

    @field_validator("progress")
    @classmethod
    def validate_progress_range(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 100):
            raise ValueError("Progress must be between 0 and 100")
        return v


class TaskUpdateIntern(BaseModel):
    """Payload schema for Intern updating an assigned Task."""

    progress: Optional[int] = None
    status: Optional[TaskStatus] = None

    @field_validator("progress")
    @classmethod
    def validate_progress_range(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 100):
            raise ValueError("Progress must be between 0 and 100")
        return v


class InternTaskUserSchema(BaseModel):
    """Minimal User schema for Task representation."""

    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class InternTaskInfoSchema(BaseModel):
    """Minimal Intern schema for Task representation."""

    id: int
    user: Optional[InternTaskUserSchema] = None

    model_config = ConfigDict(from_attributes=True)


class TaskResponse(TaskBase):
    """Response schema for Task representation."""

    id: int
    project_id: int
    intern_id: Optional[int] = None
    intern: Optional[InternTaskInfoSchema] = None
    status: TaskStatus
    progress: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
