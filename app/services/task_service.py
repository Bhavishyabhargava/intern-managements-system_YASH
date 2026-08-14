import math
from typing import Optional
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.common import PaginatedData
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdateIntern, TaskUpdateManager
from app.utils.constants import TaskStatus
from app.utils.errors import BadRequestException, NotFoundException


class TaskService:
    """Business Logic Service for Task Management workflows."""

    @classmethod
    def create_task_manager(cls, db: Session, manager_user: User, task_in: TaskCreate) -> Task:
        """
        Manager workflow to create and assign a Task in an owned project.
        Enforces:
        - Manager owns target project.
        - Assigned intern (if provided) belongs to calling manager.
        """
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        project = ProjectRepository.get_by_id(db, project_id=task_in.project_id)
        if not project or project.manager_id != manager_profile.id:
            raise NotFoundException("Target project not found or not owned by you", error_code="PROJECT_NOT_FOUND")

        if task_in.intern_id:
            intern = InternRepository.get_by_id(db, intern_id=task_in.intern_id)
            if not intern or intern.manager_id != manager_profile.id:
                raise BadRequestException("Assigned intern not under your supervision", error_code="INVALID_INTERN")

        task = TaskRepository.create(db=db, task_in=task_in)
        return task

    @classmethod
    def list_tasks_manager(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 10,
        project_id: Optional[int] = None,
        intern_id: Optional[int] = None,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[TaskResponse]:
        """List tasks created in projects owned by calling manager."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        skip = (page - 1) * page_size
        tasks, total = TaskRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
            project_id=project_id,
            intern_id=intern_id,
            status_filter=status_filter,
        )

        items = [TaskResponse.model_validate(t) for t in tasks]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def update_task_manager(
        cls,
        db: Session,
        manager_user: User,
        task_id: int,
        task_in: TaskUpdateManager,
    ) -> Task:
        """Manager workflow to update task details, status, priority, or intern assignment."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        task = TaskRepository.get_by_id(db, task_id=task_id)

        if not task or not task.project or (manager_profile and task.project.manager_id != manager_profile.id):
            raise NotFoundException("Task not found or not owned by you", error_code="TASK_NOT_FOUND")

        update_data = task_in.model_dump(exclude_unset=True)

        if "intern_id" in update_data and update_data["intern_id"] is not None:
            intern = InternRepository.get_by_id(db, intern_id=update_data["intern_id"])
            if not intern or (manager_profile and intern.manager_id != manager_profile.id):
                raise BadRequestException("Assigned intern not under your supervision", error_code="INVALID_INTERN")

        if "progress" in update_data and update_data["progress"] == 100:
            update_data["status"] = TaskStatus.COMPLETED.value

        updated_task = TaskRepository.update(db=db, db_task=task, update_data=update_data)
        return updated_task

    @classmethod
    def list_tasks_intern(
        cls,
        db: Session,
        intern_user: User,
        page: int = 1,
        page_size: int = 10,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[TaskResponse]:
        """Intern workflow to list assigned tasks."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        tasks, total = TaskRepository.list_by_intern(
            db=db,
            intern_id=intern_profile.id,
            skip=skip,
            limit=page_size,
            status_filter=status_filter,
        )

        items = [TaskResponse.model_validate(t) for t in tasks]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_task_detail_intern(cls, db: Session, intern_user: User, task_id: int) -> Task:
        """Intern workflow to view details of a specific assigned task."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        task = TaskRepository.get_by_id(db, task_id=task_id)

        if not task or not intern_profile or task.intern_id != intern_profile.id:
            raise NotFoundException("Task not found or not assigned to you", error_code="TASK_NOT_FOUND")

        return task

    @classmethod
    def update_task_intern(
        cls,
        db: Session,
        intern_user: User,
        task_id: int,
        task_in: TaskUpdateIntern,
    ) -> Task:
        """
        Intern workflow to update task progress and status.
        Enforces Rule PT-003 & PT-004:
        - Progress cannot decrease.
        - Interns can only set status to IN_PROGRESS or COMPLETED.
        """
        task = cls.get_task_detail_intern(db, intern_user=intern_user, task_id=task_id)
        update_data = task_in.model_dump(exclude_unset=True)

        if "progress" in update_data and update_data["progress"] is not None:
            new_progress = update_data["progress"]
            if new_progress < task.progress:
                raise BadRequestException("Task progress cannot decrease", error_code="INVALID_PROGRESS")

            if new_progress == 100:
                update_data["status"] = TaskStatus.COMPLETED.value

        if "status" in update_data and update_data["status"] is not None:
            status_val = update_data["status"].value if hasattr(update_data["status"], "value") else str(update_data["status"])
            if status_val not in [TaskStatus.IN_PROGRESS.value, TaskStatus.COMPLETED.value]:
                raise BadRequestException("Interns can only update status to IN_PROGRESS or COMPLETED", error_code="INVALID_STATUS")

        updated_task = TaskRepository.update(db=db, db_task=task, update_data=update_data)
        return updated_task
