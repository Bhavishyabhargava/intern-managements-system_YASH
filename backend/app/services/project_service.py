import math
from typing import Optional
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User
from app.repositories.project import ProjectRepository
from app.repositories.user import ManagerRepository
from app.schemas.common import PaginatedData
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.utils.errors import BadRequestException, NotFoundException


class ProjectService:
    """Business Logic Service for Project Management workflows."""

    @classmethod
    def create_project(cls, db: Session, manager_user: User, project_in: ProjectCreate) -> Project:
        """
        Manager workflow to create a new Project under their ownership.
        Enforces Rule PT-001: Projects are owned by Managers.
        """
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found for current user", error_code="MANAGER_NOT_FOUND")

        project = ProjectRepository.create(
            db=db,
            manager_id=manager_profile.id,
            project_in=project_in,
        )
        return project

    @classmethod
    def list_projects(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 10,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[ProjectResponse]:
        """List all projects owned by the calling manager with pagination and status filter."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        skip = (page - 1) * page_size
        projects, total = ProjectRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
            status_filter=status_filter,
        )

        items = [ProjectResponse.model_validate(p) for p in projects]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_project_detail(cls, db: Session, manager_user: User, project_id: int) -> Project:
        """
        Fetch details for a specific project owned by the calling manager.
        Enforces strict ownership check (project.manager_id == manager_profile.id).
        """
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)

        project = ProjectRepository.get_by_id(db, project_id=project_id)
        if not project or (manager_profile and project.manager_id != manager_profile.id):
            raise NotFoundException("Project not found or not owned by you", error_code="PROJECT_NOT_FOUND")

        return project

    @classmethod
    def update_project(
        cls,
        db: Session,
        manager_user: User,
        project_id: int,
        project_in: ProjectUpdate,
    ) -> Project:
        """
        Update project details or status.
        Enforces strict manager ownership check.
        """
        project = cls.get_project_detail(db, manager_user=manager_user, project_id=project_id)
        updated_project = ProjectRepository.update(db=db, db_project=project, project_in=project_in)
        return updated_project

    @classmethod
    def delete_project(cls, db: Session, manager_user: User, project_id: int) -> None:
        """
        Delete a project owned by the calling manager.
        Enforces strict manager ownership check.
        """
        project = cls.get_project_detail(db, manager_user=manager_user, project_id=project_id)
        ProjectRepository.delete(db=db, db_project=project)
