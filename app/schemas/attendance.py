from datetime import date, datetime, time
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator
from app.utils.constants import AttendanceStatus


class AttendanceMarkRequest(BaseModel):
    """Request payload for marking check-in or check-out."""

    action: str  # "check_in" or "check_out"
    network_token: Optional[str] = None
    network_name: Optional[str] = None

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
    network_name: Optional[str] = None
    client_ip: Optional[str] = None
    total_working_minutes: Optional[int] = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NetworkStatusResponse(BaseModel):
    """Response schema for live Office WiFi detection and timer telemetry."""

    is_office_network: bool
    client_ip: str
    network_name: str
    network_ssid: str
    is_checked_in: bool = False
    is_checked_out: bool = False
    is_timer_running: bool = False
    active_session_seconds: int = 0
    today_status: Optional[str] = None
    check_in_time: Optional[str] = None
    check_out_time: Optional[str] = None
    total_logged_minutes: int = 0
