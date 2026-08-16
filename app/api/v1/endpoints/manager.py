from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_manager, get_db
from app.models.user import User
from app.schemas.attendance import AttendanceResponse
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.dashboard import ManagerDashboardResponse
from app.schemas.leave import LeaveActionRequest, LeaveResponse
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdateManager
from app.schemas.user import InternCreate, InternResponse, InternUpdate, ManagerResponse
from app.services.attendance_service import AttendanceService
from app.services.dashboard_service import DashboardService
from app.services.leave_service import LeaveService
from app.services.manager_service import ManagerService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService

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
    description="""
    Register a new Intern under the logged-in Manager.
    
    Validation & Authorization:
    - Protected by `get_current_manager` (Manager role required).
    - Creates User record with `role=INTERN` and `is_active=True`.
    - Automatically assigns intern to logged-in manager's ID.
    """,
)
def register_intern(
    intern_in: InternCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for registering an intern."""
    created_intern = ManagerService.register_intern(
        db=db,
        manager_user=current_manager,
        intern_in=intern_in,
    )
    intern_response = InternResponse.model_validate(created_intern)

    return ResponseModel(
        success=True,
        message="Intern registered successfully",
        data=intern_response,
    )


@router.get(
    "/interns",
    response_model=PaginatedResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Assigned Interns API",
    description="List all interns assigned to the logged-in Manager with pagination.",
)
def list_assigned_interns(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing assigned interns."""
    paginated_interns = ManagerService.list_assigned_interns(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
    )

    return PaginatedResponseModel(
        success=True,
        message="Assigned interns retrieved successfully",
        data=paginated_interns,
    )


@router.get(
    "/interns/{intern_id}",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Get Intern Details API",
    description="Get details of a specific assigned intern under manager supervision.",
)
def get_intern_detail(
    intern_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for fetching an assigned intern's detail."""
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


@router.patch(
    "/interns/{intern_id}",
    response_model=ResponseModel[InternResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Update Intern Profile API",
    description="Update profile details (college, major, full_name) for an assigned intern.",
)
def update_intern(
    intern_id: int,
    intern_in: InternUpdate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for updating an assigned intern."""
    updated_intern = ManagerService.update_intern(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
        intern_in=intern_in,
    )
    intern_response = InternResponse.model_validate(updated_intern)

    return ResponseModel(
        success=True,
        message="Intern profile updated successfully",
        data=intern_response,
    )


@router.delete(
    "/interns/{intern_id}",
    response_model=ResponseModel[dict],
    status_code=status.HTTP_200_OK,
    summary="Manager Delete Intern API",
    description="Remove an assigned intern under manager supervision.",
)
def delete_intern(
    intern_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for deleting an assigned intern."""
    ManagerService.delete_intern(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
    )
    return ResponseModel(
        success=True,
        message="Intern profile removed successfully",
        data={"intern_id": intern_id},
    )



@router.get(
    "/interns/{intern_id}/attendance",
    response_model=PaginatedResponseModel[AttendanceResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager View Intern Attendance API",
    description="Fetch attendance history for an assigned intern under manager supervision.",
)
def get_intern_attendance_manager(
    intern_id: int,
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for viewing an intern's attendance."""
    paginated_attendance = AttendanceService.get_manager_intern_attendance(
        db=db,
        manager_user=current_manager,
        intern_id=intern_id,
        page=page,
        page_size=page_size,
    )

    return PaginatedResponseModel(
        success=True,
        message="Intern attendance retrieved successfully",
        data=paginated_attendance,
    )


# --- Manager Project Routes (Phase 13) ---

@router.post(
    "/projects",
    response_model=ResponseModel[ProjectResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Create Project API",
    description="Create a new Project owned by the logged-in Manager.",
)
def create_project(
    project_in: ProjectCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for creating a project."""
    project = ProjectService.create_project(
        db=db,
        manager_user=current_manager,
        project_in=project_in,
    )
    project_response = ProjectResponse.model_validate(project)

    return ResponseModel(
        success=True,
        message="Project created successfully",
        data=project_response,
    )


@router.get(
    "/projects",
    response_model=PaginatedResponseModel[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Projects API",
    description="List all projects owned by the logged-in Manager with pagination and status filter.",
)
def list_projects(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by project status (ACTIVE, COMPLETED)"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for listing owned projects."""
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
    summary="Manager Get Project Details API",
    description="Get details of a specific project owned by the logged-in Manager.",
)
def get_project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for fetching a project detail."""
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


@router.patch(
    "/projects/{project_id}",
    response_model=ResponseModel[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Update Project API",
    description="Update project details or status for a project owned by the logged-in Manager.",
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
    response_model=ResponseModel[dict],
    status_code=status.HTTP_200_OK,
    summary="Manager Delete Project API",
    description="Delete a project owned by the logged-in Manager.",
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
        data={"project_id": project_id},
    )


# --- Manager Task Routes (Phase 14) ---

@router.post(
    "/tasks",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Manager Create & Assign Task API",
    description="Create a new task within an owned project and assign it to an intern.",
)
def create_task_manager(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for task creation and assignment."""
    task = TaskService.create_task_manager(
        db=db,
        manager_user=current_manager,
        task_in=task_in,
    )
    task_response = TaskResponse.model_validate(task)

    return ResponseModel(
        success=True,
        message="Task created successfully",
        data=task_response,
    )


@router.get(
    "/tasks",
    response_model=PaginatedResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Tasks API",
    description="List all tasks created in owned projects with filters for project_id, intern_id, and status.",
)
def list_tasks_manager(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    intern_id: Optional[int] = Query(None, description="Filter by assigned intern ID"),
    status: Optional[str] = Query(None, description="Filter by task status"),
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


@router.patch(
    "/tasks/{task_id}",
    response_model=ResponseModel[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Update Task API",
    description="Update task details, status, priority, progress, or intern reassignment.",
)
def update_task_manager(
    task_id: int,
    task_in: TaskUpdateManager,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager route handler for updating a task."""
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


# --- Manager Leave Routes (Phase 16) ---

@router.get(
    "/leaves",
    response_model=PaginatedResponseModel[LeaveResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Leave Applications API",
    description="List leave applications submitted by assigned interns.",
)
def list_leaves_manager(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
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
