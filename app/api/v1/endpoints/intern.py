from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_intern, get_db
from app.models.user import User
from app.repositories.user import InternRepository
from app.schemas.attendance import AttendanceMarkRequest, AttendanceResponse, NetworkStatusResponse
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.dashboard import InternDashboardResponse
from app.schemas.leave import LeaveRequestCreate, LeaveResponse
from app.schemas.task import TaskResponse, TaskUpdateIntern
from app.schemas.user import InternResponse
from app.services.attendance_service import AttendanceService
from app.services.dashboard_service import DashboardService
from app.services.leave_service import LeaveService
from app.services.task_service import TaskService

router = APIRouter()


class AvatarUploadPayload(BaseModel):
    avatar_url: str


# --- Intern Profile & Avatar Routes ---

@router.get(
    "/profile",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern View Own Profile API",
)
def get_intern_profile(
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Retrieve logged-in intern profile."""
    intern = InternRepository.get_by_user_id(db, user_id=current_intern.id)
    if not intern:
        intern = InternRepository.create(db, user_id=current_intern.id)
    return ResponseModel(
        success=True,
        message="Intern profile retrieved successfully",
        data=InternResponse.model_validate(intern),
    )


@router.post(
    "/avatar",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern Upload / Update Avatar API",
    description="Uploads profile picture / avatar URL for intern.",
)
def update_intern_avatar(
    payload: AvatarUploadPayload,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Update profile avatar image for logged-in intern."""
    intern = InternRepository.get_by_user_id(db, user_id=current_intern.id)
    if not intern:
        intern = InternRepository.create(db, user_id=current_intern.id)
    intern.avatar_url = payload.avatar_url
    db.add(intern)
    db.commit()
    db.refresh(intern)
    return ResponseModel(
        success=True,
        message="Profile photo updated successfully!",
        data=InternResponse.model_validate(intern),
    )


# --- Intern Dashboard Route (Phase 17) ---

@router.get(
    "/dashboard",
    response_model=ResponseModel[InternDashboardResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern Personal Dashboard API",
    description="Fetch personal aggregate statistics for intern's assigned tasks, task progress %, attendance summary, and today's status.",
)
def get_intern_dashboard(
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for personal dashboard metrics."""
    dashboard_data = DashboardService.get_intern_dashboard(db=db, intern_user=current_intern)

    return ResponseModel(
        success=True,
        message="Intern dashboard statistics retrieved successfully",
        data=dashboard_data,
    )


# --- Intern Task Routes (Phase 14) ---

@router.get(
    "/tasks",
    response_model=PaginatedResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern View Assigned Tasks API",
    description="List all tasks assigned to the logged-in Intern with pagination and status filter.",
)
def list_tasks_intern(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by task status"),
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for listing assigned tasks."""
    paginated_tasks = TaskService.list_tasks_intern(
        db=db,
        intern_user=current_intern,
        page=page,
        page_size=page_size,
        status_filter=status,
    )

    return PaginatedResponseModel(
        success=True,
        message="Assigned tasks retrieved successfully",
        data=paginated_tasks,
    )


@router.get(
    "/tasks/{task_id}",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern Get Task Details API",
    description="Get details of a specific task assigned to the logged-in Intern.",
)
def get_task_detail_intern(
    task_id: int,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for viewing task detail."""
    task = TaskService.get_task_detail_intern(
        db=db,
        intern_user=current_intern,
        task_id=task_id,
    )
    task_response = TaskResponse.model_validate(task)

    return ResponseModel(
        success=True,
        message="Task details retrieved successfully",
        data=task_response,
    )


@router.patch(
    "/tasks/{task_id}",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern Update Task Progress API",
    description="""
    Update task progress (%) and status for an assigned task.
    
    Validation & Rules:
    - Progress cannot decrease.
    - Status can only be set to IN_PROGRESS or COMPLETED.
    - Setting progress to 100% automatically completes task.
    """,
)
def update_task_intern(
    task_id: int,
    task_in: TaskUpdateIntern,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for updating task progress."""
    updated_task = TaskService.update_task_intern(
        db=db,
        intern_user=current_intern,
        task_id=task_id,
        task_in=task_in,
    )
    task_response = TaskResponse.model_validate(updated_task)

    return ResponseModel(
        success=True,
        message="Task progress updated successfully",
        data=task_response,
    )


# --- Intern Attendance Routes (Phase 15: WiFi Geofencing & Live Timer) ---

@router.get(
    "/attendance/network-status",
    response_model=ResponseModel[NetworkStatusResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern WiFi Network Geofence & Live Timer Status API",
    description="Check if intern is currently connected to authorized Office WiFi and fetch active session timer seconds.",
)
def get_network_status(
    request: Request,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Fetch client WiFi verification status and active work timer."""
    forwarded = request.headers.get("X-Forwarded-For")
    client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "127.0.0.1")

    res = AttendanceService.get_network_and_timer_status(
        db=db,
        intern_user=current_intern,
        client_ip=client_ip,
    )
    return ResponseModel(
        success=True,
        message="Network status retrieved",
        data=res,
    )


@router.post(
    "/attendance",
    response_model=ResponseModel[AttendanceResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern Mark Daily Attendance API",
    description="""
    Mark daily check-in or check-out strictly on Office WiFi.
    
    Validation & Rules:
    - Verifies client connection to approved Office WiFi subnet / token.
    - `action="check_in"`: Records check-in time and initializes active work timer.
    - `action="check_out"`: Requires prior check-in for today. Records check-out time and updates status to `PRESENT`.
    """,
)
def mark_attendance(
    attendance_in: AttendanceMarkRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for marking attendance with WiFi verification."""
    forwarded = request.headers.get("X-Forwarded-For")
    client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "127.0.0.1")

    record = AttendanceService.mark_attendance(
        db=db,
        intern_user=current_intern,
        action=attendance_in.action,
        client_ip=client_ip,
        network_token=attendance_in.network_token,
    )
    attendance_response = AttendanceResponse.model_validate(record)

    return ResponseModel(
        success=True,
        message=f"Attendance {attendance_in.action} marked successfully on Office WiFi",
        data=attendance_response,
    )


@router.get(
    "/attendance",
    response_model=PaginatedResponseModel[AttendanceResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern View Attendance History API",
    description="List attendance history for the logged-in Intern with pagination and optional date range filter.",
)
def get_attendance_history(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    start_date: Optional[date] = Query(None, description="Filter from start date"),
    end_date: Optional[date] = Query(None, description="Filter up to end date"),
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for viewing attendance history."""
    paginated_attendance = AttendanceService.get_intern_attendance_history(
        db=db,
        intern_user=current_intern,
        page=page,
        page_size=page_size,
        start_date=start_date,
        end_date=end_date,
    )

    return PaginatedResponseModel(
        success=True,
        message="Attendance history retrieved successfully",
        data=paginated_attendance,
    )


# --- Intern Leave Routes (Phase 16) ---

@router.post(
    "/leaves",
    response_model=ResponseModel[LeaveResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Intern Apply For Leave API",
    description="Submit a leave request for a date range with initial status PENDING.",
)
def apply_leave(
    leave_in: LeaveRequestCreate,
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for submitting a leave request."""
    leave = LeaveService.apply_leave(
        db=db,
        intern_user=current_intern,
        leave_in=leave_in,
    )
    leave_response = LeaveResponse.model_validate(leave)

    return ResponseModel(
        success=True,
        message="Leave application submitted successfully",
        data=leave_response,
    )


@router.get(
    "/leaves",
    response_model=PaginatedResponseModel[LeaveResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern View Leave Applications API",
    description="List all submitted leave applications for the logged-in Intern.",
)
def list_leaves_intern(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by leave status (PENDING, APPROVED, REJECTED)"),
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Intern route handler for listing leave applications."""
    paginated_leaves = LeaveService.list_leaves_intern(
        db=db,
        intern_user=current_intern,
        page=page,
        page_size=page_size,
        status_filter=status,
    )

    return PaginatedResponseModel(
        success=True,
        message="Leave applications retrieved successfully",
        data=paginated_leaves,
    )
