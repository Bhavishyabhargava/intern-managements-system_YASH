from typing import Dict, Optional
from pydantic import BaseModel, ConfigDict


class AdminDashboardResponse(BaseModel):
    """Schema for Admin Dashboard summary metrics."""

    total_users: int
    total_managers: int
    active_managers: int
    inactive_managers: int
    total_interns: int
    total_projects: int
    total_tasks: int

    model_config = ConfigDict(from_attributes=True)


class ManagerDashboardResponse(BaseModel):
    """Schema for Manager Dashboard summary metrics."""

    interns_count: int
    projects_count: int
    active_projects_count: int
    completed_projects_count: int
    tasks_summary: Dict[str, int]
    attendance_today_summary: Dict[str, int]
    pending_leaves_count: int

    model_config = ConfigDict(from_attributes=True)


class ManagerInfoResponse(BaseModel):
    """Schema for reporting manager details on intern dashboard."""

    id: int
    full_name: str
    email: str
    department: Optional[str] = None
    phone: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class InternDashboardResponse(BaseModel):
    """Schema for Intern Dashboard summary metrics."""

    assigned_tasks_count: int
    completed_tasks_count: int
    in_progress_tasks_count: int
    pending_tasks_count: int
    overall_task_progress_percentage: float
    attendance_summary: Dict[str, int]
    today_attendance_status: str
    manager: Optional[ManagerInfoResponse] = None

    model_config = ConfigDict(from_attributes=True)
