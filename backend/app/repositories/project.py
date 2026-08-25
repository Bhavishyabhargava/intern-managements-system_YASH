from typing import List, Optional, Tuple
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectRepository:
    """Data Access Layer for Project entity CRUD operations."""

    @staticmethod
    def create(db: Session, manager_id: int, project_in: ProjectCreate) -> Project:
        """Create a new Project record in database."""
        db_project = Project(
            manager_id=manager_id,
            name=project_in.name.strip(),
            description=project_in.description.strip() if project_in.description else None,
            status=project_in.status.value if hasattr(project_in.status, "value") else str(project_in.status),
            start_date=project_in.start_date,
            end_date=project_in.end_date,
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Optional[Project]:
        """Fetch Project record by primary key ID."""
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def list_by_manager(
        db: Session,
        manager_id: int,
        skip: int = 0,
        limit: int = 10,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[Project], int]:
        """List projects owned by a specific manager with pagination and optional status filter."""
        query = db.query(Project).filter(Project.manager_id == manager_id)

        if status_filter:
            query = query.filter(Project.status == status_filter)

        total = query.count()
        projects = query.order_by(Project.created_at.desc()).offset(skip).limit(limit).all()
        return projects, total

    @staticmethod
    def update(db: Session, db_project: Project, project_in: ProjectUpdate) -> Project:
        """Update existing Project record fields."""
        update_data = project_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_project, field) and value is not None:
                if field == "status" and hasattr(value, "value"):
                    value = value.value
                elif field in ["name", "description"] and isinstance(value, str):
                    value = value.strip()
                setattr(db_project, field, value)

        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def delete(db: Session, db_project: Project) -> None:
        """Delete Project record from database."""
        db.delete(db_project)
        db.commit()
