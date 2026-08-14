from datetime import datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import backref, relationship
from app.database.base import Base
from app.utils.constants import ProjectStatus


class Project(Base):
    """
    Project SQLAlchemy ORM model owned by Managers.
    
    Relationships:
    - N:1 with Manager model (manager_id, ON DELETE CASCADE)
    - 1:N with Task model (Phase 14)
    """

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    manager_id = Column(
        Integer,
        ForeignKey("managers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default=ProjectStatus.ACTIVE.value, index=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    manager = relationship("Manager", backref=backref("projects", cascade="all, delete-orphan"))

    __table_args__ = (
        Index("idx_project_manager_id", "manager_id"),
        Index("idx_project_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}', manager_id={self.manager_id})>"
