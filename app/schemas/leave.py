from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator
from app.utils.constants import LeaveStatus


class LeaveRequestBase(BaseModel):
    """Base shared LeaveRequest properties."""

    start_date: date
    end_date: date
    reason: str

    @field_validator("reason")
    @classmethod
    def validate_reason_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Reason for leave cannot be empty")
        return v.strip()


class LeaveRequestCreate(LeaveRequestBase):
    """Payload schema for Intern submitting a leave request."""

    pass


class LeaveActionRequest(BaseModel):
    """Payload schema for Manager approving or rejecting a leave request."""

    status: LeaveStatus

    @field_validator("status")
    @classmethod
    def validate_action_status(cls, v: LeaveStatus) -> LeaveStatus:
        if v not in [LeaveStatus.APPROVED, LeaveStatus.REJECTED]:
            raise ValueError("Leave action status must be APPROVED or REJECTED")
        return v


class LeaveResponse(LeaveRequestBase):
    """Response schema for LeaveRequest representation."""

    id: int
    intern_id: int
    status: LeaveStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
