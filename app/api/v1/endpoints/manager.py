from typing import Optional
from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_manager, get_db
from app.models.user import User
from app.schemas.attendance import AttendanceResponse
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.dashboard import ManagerDashboardResponse
from app.schemas.leave import LeaveActionRequest, LeaveResponse
from app.schemas.notification import ScheduleMeetingRequest, ScheduleMeetingResponse
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdateManager
from app.schemas.user import (
    BulkInternUploadResponse,
    InternCreate,
    InternResponse,
    InternUpdate,
    ManagerResponse,
)
from app.services.attendance_service import AttendanceService
from app.services.dashboard_service import DashboardService
from app.services.leave_service import LeaveService
from app.services.manager_service import ManagerService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.utils.errors import BadRequestException

router = APIRouter()


# --- Manager Dashboard Route (Phase 17) ---

@router.get(
    "/dashboard",
    response_model=ResponseModel[ManagerDashboardResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Department Dashboard API",
    description="Fetch aggregate statistics for manager's department, assigned interns, projects, tasks, and today's attendance.",
)
def get_manager_dashboard(
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for department dashboard metrics."""
    dashboard_data = DashboardService.get_manager_dashboard(db=db, manager_user=current_manager)

    return ResponseModel(
        success=True,
        message="Manager dashboard statistics retrieved successfully",
        data=dashboard_data,
    )


# --- Manager Profile & Intern Routes ---

@router.get(
    "/profile",
    response_model=ResponseModel[ManagerResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Profile API",
    description="Fetch profile details of the currently authenticated manager.",
)
def get_profile(
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing own profile."""
    manager_profile = ManagerService.get_profile(db=db, manager_user=current_manager)
    manager_response = ManagerResponse.model_validate(manager_profile)

    return ResponseModel(
        success=True,
        message="Manager profile retrieved successfully",
        data=manager_response,
    )


@router.post(
    "/interns",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Register Intern API",
    description="Register a new Intern assigned directly under this manager's department.",
)
def register_intern(
    intern_in: InternCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for registering an intern."""
    new_intern = ManagerService.register_intern(
        db=db,
        manager_user=current_manager,
        intern_in=intern_in,
    )
    intern_response = InternResponse.model_validate(new_intern)

    return ResponseModel(
        success=True,
        message="Intern registered successfully under your department",
        data=intern_response,
    )


@router.post(
    "/interns/bulk-upload",
    response_model=ResponseModel[BulkInternUploadResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Bulk CSV Interns Registration API",
    description="Upload a CSV file with multiple intern records to register them in batch and dispatch welcome emails.",
)
async def bulk_upload_interns(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Batch register interns via uploaded CSV file."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise BadRequestException("Please upload a valid .csv file format", error_code="INVALID_CSV")

    content = await file.read()
    res = ManagerService.bulk_register_interns_csv(
        db=db,
        manager_user=current_manager,
        csv_file_bytes=content,
    )
    return ResponseModel(
        success=True,
        message=f"Bulk upload complete: {res.successful_count} registered, {res.failed_count} skipped/errors",
        data=res,
    )


@router.get(
    "/interns",
    response_model=PaginatedResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Department Interns API",
    description="List and search all interns assigned to the authenticated manager with pagination.",
)
def list_interns(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search query by name, email, or department"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing supervised interns."""
    paginated_interns = ManagerService.list_interns(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        search=search,
    )

    return PaginatedResponseModel(
        success=True,
        message="Interns retrieved successfully",
        data=paginated_interns,
    )


@router.get(
    "/interns/{intern_id}",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Intern Detail API",
    description="Fetch full profile details for a specific supervised intern.",
)
def get_intern_detail(
    intern_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing intern details."""
    intern = ManagerService.get_intern_detail(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
    )
    intern_response = InternResponse.model_validate(intern)

    return ResponseModel(
        success=True,
        message="Intern details retrieved successfully",
        data=intern_response,
    )


@router.put(
    "/interns/{intern_id}",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Update Intern Profile API",
    description="Update profile details (major, start date, end date) for a supervised intern.",
)
def update_intern(
    intern_id: int,
    intern_in: InternUpdate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for updating intern profile."""
    updated_intern = ManagerService.update_intern(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
        intern_in=intern_in,
    )
    intern_response = InternResponse.model_validate(updated_intern)

    return ResponseModel(
        success=True,
        message="Intern updated successfully",
        data=intern_response,
    )


@router.delete(
    "/interns/{intern_id}",
    response_model=ResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="Manager Delete Intern Profile API",
    description="Delete/remove an intern assigned to this manager.",
)
def delete_intern(
    intern_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for deleting an intern."""
    ManagerService.delete_intern(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
    )

    return ResponseModel(
        success=True,
        message="Intern deleted successfully",
        data=None,
    )


# --- 📹 1-on-1 Google Meet Sync Scheduler Endpoint ---

@router.post(
    "/meetings/schedule",
    response_model=ResponseModel[ScheduleMeetingResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Schedule 1-on-1 Sync Meeting API",
    description="Schedule a 1-on-1 Google Meet sync with an intern and send live in-app and email notifications.",
)
def schedule_meeting(
    payload: ScheduleMeetingRequest,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for scheduling a 1-on-1 meeting."""
    result = ManagerService.schedule_sync_meeting(
        db=db,
        manager_user=current_manager,
        payload=payload,
    )

    return ResponseModel(
        success=True,
        message="1-on-1 meeting scheduled and intern notified successfully",
        data=result,
    )


# --- Manager Project Routes ---

@router.post(
    "/projects",
    response_model=ResponseModel[ProjectResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Create Project API",
    description="Create a new project associated with this manager.",
)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for creating a new project."""
    new_project = ProjectService.create_project(
        db=db,
        manager_user=current_manager,
        project_in=project_in,
    )
    project_response = ProjectResponse.model_validate(new_project)

    return ResponseModel(
        success=True,
        message="Project created successfully",
        data=project_response,
    )


@router.get(
    "/projects",
    response_model=PaginatedResponseModel[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Department Projects API",
    description="List all projects created by or assigned to this manager with pagination.",
)
def list_projects(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by project status"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing projects."""
    paginated_projects = ProjectService.list_projects(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        status_filter=status,
    )

    return PaginatedResponseModel(
        success=True,
        message="Projects retrieved successfully",
        data=paginated_projects,
    )


@router.get(
    "/projects/{project_id}",
    response_model=ResponseModel[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Project Detail API",
    description="Fetch project details including assigned tasks and interns count.",
)
def get_project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing a specific project."""
    project = ProjectService.get_project_detail(
        db=db,
        manager_user=current_manager,
        project_id=project_id,
    )
    project_response = ProjectResponse.model_validate(project)

    return ResponseModel(
        success=True,
        message="Project details retrieved successfully",
        data=project_response,
    )


@router.put(
    "/projects/{project_id}",
    response_model=ResponseModel[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Update Project API",
    description="Update project name, description, or status (ACTIVE / COMPLETED).",
)
def update_project(
    project_id: int,
    project_in: ProjectUpdate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for updating a project."""
    updated_project = ProjectService.update_project(
        db=db,
        manager_user=current_manager,
        project_id=project_id,
        project_in=project_in,
    )
    project_response = ProjectResponse.model_validate(updated_project)

    return ResponseModel(
        success=True,
        message="Project updated successfully",
        data=project_response,
    )


@router.delete(
    "/projects/{project_id}",
    response_model=ResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="Manager Delete Project API",
    description="Delete a project managed by the authenticated manager.",
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for deleting a project."""
    ProjectService.delete_project(
        db=db,
        manager_user=current_manager,
        project_id=project_id,
    )

    return ResponseModel(
        success=True,
        message="Project deleted successfully",
        data=None,
    )


# --- Manager Task Routes ---

@router.post(
    "/tasks",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Create and Assign Task API",
    description="Create a new task and assign it to an intern on a specific project.",
)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for creating and assigning tasks."""
    new_task = TaskService.create_task_manager(
        db=db,
        manager_user=current_manager,
        task_in=task_in,
    )
    task_response = TaskResponse.model_validate(new_task)

    return ResponseModel(
        success=True,
        message="Task created and assigned successfully",
        data=task_response,
    )


@router.get(
    "/tasks",
    response_model=PaginatedResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Department Tasks API",
    description="List all tasks managed by this manager with optional filtering by status, project_id, and intern_id.",
)
def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by task status"),
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    intern_id: Optional[int] = Query(None, description="Filter by intern ID"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing tasks."""
    paginated_tasks = TaskService.list_tasks_manager(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        project_id=project_id,
        intern_id=intern_id,
        status_filter=status,
    )

    return PaginatedResponseModel(
        success=True,
        message="Tasks retrieved successfully",
        data=paginated_tasks,
    )


@router.get(
    "/tasks/{task_id}",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Task Detail API",
    description="Fetch full details for a specific managed task.",
)
def get_task_detail(
    task_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing a single task."""
    task = TaskService.get_task_detail_manager(
        db=db,
        manager_user=current_manager,
        task_id=task_id,
    )
    task_response = TaskResponse.model_validate(task)

    return ResponseModel(
        success=True,
        message="Task details retrieved successfully",
        data=task_response,
    )


@router.put(
    "/tasks/{task_id}",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Full Update Task API",
    description="Update title, description, deadline, assigned intern, or status of a task.",
)
def update_task(
    task_id: int,
    task_in: TaskUpdateManager,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for updating task details."""
    updated_task = TaskService.update_task_manager(
        db=db,
        manager_user=current_manager,
        task_id=task_id,
        task_in=task_in,
    )
    task_response = TaskResponse.model_validate(updated_task)

    return ResponseModel(
        success=True,
        message="Task updated successfully",
        data=task_response,
    )


@router.delete(
    "/tasks/{task_id}",
    response_model=ResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="Manager Delete Task API",
    description="Delete a task managed by the authenticated manager.",
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for deleting a task."""
    TaskService.delete_task_manager(
        db=db,
        manager_user=current_manager,
        task_id=task_id,
    )

    return ResponseModel(
        success=True,
        message="Task deleted successfully",
        data=None,
    )


# --- Manager Attendance & Leave Routes ---

@router.get(
    "/attendance",
    response_model=PaginatedResponseModel[AttendanceResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Team Attendance API",
    description="View attendance records for all department interns with optional date and intern filters.",
)
def list_attendance_manager(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    date: Optional[str] = Query(None, description="Filter by date YYYY-MM-DD"),
    intern_id: Optional[int] = Query(None, description="Filter by intern ID"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing team attendance."""
    paginated_attendance = AttendanceService.list_attendance_manager(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        date_str=date,
        intern_id=intern_id,
    )

    return PaginatedResponseModel(
        success=True,
        message="Team attendance records retrieved successfully",
        data=paginated_attendance,
    )


@router.get(
    "/leaves",
    response_model=PaginatedResponseModel[LeaveResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Team Leave Applications API",
    description="List all leave requests submitted by department interns with optional status filter.",
)
def list_leaves_manager(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by leave status (PENDING, APPROVED, REJECTED)"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing intern leave requests."""
    paginated_leaves = LeaveService.list_leaves_manager(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        status_filter=status,
    )

    return PaginatedResponseModel(
        success=True,
        message="Intern leave requests retrieved successfully",
        data=paginated_leaves,
    )


@router.patch(
    "/leaves/{leave_id}",
    response_model=ResponseModel[LeaveResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Process Leave Application API",
    description="Approve or Reject an intern's leave application. Approving automatically updates attendance status to LEAVE.",
)
def process_leave_manager(
    leave_id: int,
    action_in: LeaveActionRequest,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for approving or rejecting a leave request."""
    updated_leave = LeaveService.process_leave_manager(
        db=db,
        manager_user=current_manager,
        leave_id=leave_id,
        action_in=action_in,
    )
    leave_response = LeaveResponse.model_validate(updated_leave)

    return ResponseModel(
        success=True,
        message=f"Leave application {action_in.status.value.lower()} successfully",
        data=leave_response,
    )
