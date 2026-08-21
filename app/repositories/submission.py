from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.submission import ProjectSubmission
from app.models.user import Intern, User


class SubmissionRepository:
    """Data Access Layer for Project Submissions."""

    @staticmethod
    def create(
        db: Session,
        intern_id: int,
        title: str,
        file_path: str,
        file_name: str,
        file_size_bytes: int,
        description: Optional[str] = None,
        github_url: Optional[str] = None,
        live_demo_url: Optional[str] = None,
        project_id: Optional[int] = None,
    ) -> ProjectSubmission:
        """Create a new project submission record."""
        sub = ProjectSubmission(
            intern_id=intern_id,
            project_id=project_id,
            title=title.strip(),
            description=description.strip() if description else None,
            github_url=github_url.strip() if github_url else None,
            live_demo_url=live_demo_url.strip() if live_demo_url else None,
            file_path=file_path,
            file_name=file_name,
            file_size_bytes=file_size_bytes,
            status="SUBMITTED",
        )
        db.add(sub)
        db.commit()
        db.refresh(sub)
        return sub

    @staticmethod
    def get_by_id(db: Session, submission_id: int) -> Optional[ProjectSubmission]:
        """Fetch submission by primary key ID."""
        return (
            db.query(ProjectSubmission)
            .filter(ProjectSubmission.id == submission_id)
            .first()
        )

    @staticmethod
    def list_by_intern(
        db: Session,
        intern_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[ProjectSubmission], int]:
        """List submissions made by a specific intern."""
        query = db.query(ProjectSubmission).filter(
            ProjectSubmission.intern_id == intern_id
        )
        total = query.count()
        items = (
            query.order_by(ProjectSubmission.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    @staticmethod
    def list_by_manager(
        db: Session,
        manager_id: int,
        skip: int = 0,
        limit: int = 20,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[ProjectSubmission], int]:
        """List submissions from all interns supervised by a manager."""
        query = (
            db.query(ProjectSubmission)
            .join(Intern, ProjectSubmission.intern_id == Intern.id)
            .filter(
                (Intern.manager_id == manager_id) | (Intern.manager_id == None)
            )
        )

        if status_filter and status_filter.strip():
            query = query.filter(ProjectSubmission.status == status_filter.strip())

        total = query.count()
        items = (
            query.order_by(ProjectSubmission.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    @staticmethod
    def update_review(
        db: Session,
        submission: ProjectSubmission,
        status: str,
        feedback: Optional[str] = None,
    ) -> ProjectSubmission:
        """Update submission review status and feedback notes."""
        submission.status = status
        if feedback is not None:
            submission.manager_feedback = feedback
        db.add(submission)
        db.commit()
        db.refresh(submission)
        return submission
