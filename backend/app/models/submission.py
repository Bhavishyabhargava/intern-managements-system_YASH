import enum
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import backref, relationship
from app.database.base import Base


class SubmissionStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    CHANGES_REQUESTED = "CHANGES_REQUESTED"


class ProjectSubmission(Base):
    """
    SQLAlchemy ORM model for Intern Project ZIP submissions.
    """

    __tablename__ = "project_submissions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    intern_id = Column(
        Integer,
        ForeignKey("interns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    github_url = Column(String(500), nullable=True)
    live_demo_url = Column(String(500), nullable=True)
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_size_bytes = Column(Integer, nullable=True, default=0)
    status = Column(
        String(50),
        nullable=False,
        default=SubmissionStatus.SUBMITTED.value,
        index=True,
    )
    manager_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    intern = relationship(
        "Intern",
        backref=backref("submissions", cascade="all, delete-orphan"),
    )
    project = relationship(
        "Project",
        backref=backref("submissions", cascade="all, delete-orphan"),
    )

    __table_args__ = (
        Index("idx_submission_intern_id", "intern_id"),
        Index("idx_submission_project_id", "project_id"),
        Index("idx_submission_status", "status"),
    )

    def __repr__(self) -> str:
        return (
            f"<ProjectSubmission(id={self.id}, title='{self.title}', "
            f"intern_id={self.intern_id}, status='{self.status}')>"
        )
