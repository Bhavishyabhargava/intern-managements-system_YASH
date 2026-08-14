from datetime import date, datetime, time
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator
from app.utils.constants import AttendanceStatus


class AttendanceMarkRequest(BaseModel):
    """Request payload for marking check-in or check-out."""

    action: str  # "check_in" or "check_out"

    @field_validator("action")
    @classmethod
    def validate_action(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if cleaned not in ["check_in", "check_out"]:
            raise ValueError("Action must be 'check_in' or 'check_out'")
        return cleaned


class AttendanceResponse(BaseModel):
    """Response schema for Attendance record."""

    id: int
    intern_id: int
    date: date
    check_in_time: Optional[time] = None
    check_out_time: Optional[time] = None
    status: AttendanceStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
