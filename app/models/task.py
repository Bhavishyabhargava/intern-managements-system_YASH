from datetime import datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import backref, relationship
from app.database.base import Base
from app.utils.constants import TaskPriority, TaskStatus


class Task(Base):
    """
    Task SQLAlchemy ORM model for project task tracking and intern assignment.
    
    Relationships:
    - N:1 with Project model (project_id, ON DELETE CASCADE)
    - N:1 with Intern model (intern_id, ON DELETE SET NULL)
    """

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    intern_id = Column(
        Integer,
        ForeignKey("interns.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default=TaskStatus.TODO.value, index=True)
    priority = Column(String(50), nullable=False, default=TaskPriority.MEDIUM.value)
    progress = Column(Integer, nullable=False, default=0)
    deadline = Column(Date, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    project = relationship("Project", backref=backref("tasks", cascade="all, delete-orphan"))
    intern = relationship("Intern", backref=backref("assigned_tasks"))

    __table_args__ = (
        Index("idx_task_project_id", "project_id"),
        Index("idx_task_intern_id", "intern_id"),
        Index("idx_task_status", "status"),
        Index("idx_task_deadline", "deadline"),
    )

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}', progress={self.progress}%)>"
