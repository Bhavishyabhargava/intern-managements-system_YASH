from typing import Any, Dict, List, Optional, Tuple, Union
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.task import Task
from app.schemas.task import TaskCreate


class TaskRepository:
    """Data Access Layer for Task entity CRUD operations."""

    @staticmethod
    def create(db: Session, task_in: TaskCreate) -> Task:
        """Create a new Task record in database."""
        db_task = Task(
            project_id=task_in.project_id,
            intern_id=task_in.intern_id,
            title=task_in.title.strip(),
            description=task_in.description.strip() if task_in.description else None,
            priority=task_in.priority.value if hasattr(task_in.priority, "value") else str(task_in.priority),
            deadline=task_in.deadline,
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> Optional[Task]:
        """Fetch Task record by primary key ID."""
        return db.query(Task).filter(Task.id == task_id).first()

    @staticmethod
    def list_by_manager(
        db: Session,
        manager_id: int,
        skip: int = 0,
        limit: int = 10,
        project_id: Optional[int] = None,
        intern_id: Optional[int] = None,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[Task], int]:
        """List tasks created in projects owned by a specific manager."""
        query = db.query(Task).join(Project, Task.project_id == Project.id).filter(Project.manager_id == manager_id)

        if project_id:
            query = query.filter(Task.project_id == project_id)
        if intern_id:
            query = query.filter(Task.intern_id == intern_id)
        if status_filter:
            query = query.filter(Task.status == status_filter)

        total = query.count()
        tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()
        return tasks, total

    @staticmethod
    def list_by_intern(
        db: Session,
        intern_id: int,
        skip: int = 0,
        limit: int = 10,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[Task], int]:
        """List tasks assigned to a specific intern."""
        query = db.query(Task).filter(Task.intern_id == intern_id)

        if status_filter:
            query = query.filter(Task.status == status_filter)

        total = query.count()
        tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()
        return tasks, total

    @staticmethod
    def update(db: Session, db_task: Task, update_data: Dict[str, Any]) -> Task:
        """Update existing Task record fields."""
        for field, value in update_data.items():
            if hasattr(db_task, field) and value is not None:
                if hasattr(value, "value"):
                    value = value.value
                elif isinstance(value, str) and field in ["title", "description"]:
                    value = value.strip()
                setattr(db_task, field, value)

        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task
