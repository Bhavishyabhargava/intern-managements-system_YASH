import logging
import math
import os
import shutil
import uuid
from datetime import datetime
from typing import Any, List, Optional
from fastapi import UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.submission import ProjectSubmission
from app.models.user import Intern, Manager, User
from app.repositories.project import ProjectRepository
from app.repositories.submission import SubmissionRepository
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.common import PaginatedData
from app.schemas.submission import SubmissionResponse, SubmissionReviewRequest
from app.services.email_service import EmailService
from app.utils.constants import NotificationType
from app.utils.errors import BadRequestException, NotFoundException

logger = logging.getLogger("ims_submission_service")

# Storage directory for uploaded project archives
UPLOAD_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "uploads", "submissions")
)


class SubmissionService:
    """Business Logic Service for Intern Project ZIP Submissions & Manager Reviews."""

    @classmethod
    def _ensure_upload_dir(cls):
        """Ensure upload storage folder exists."""
        os.makedirs(UPLOAD_DIR, exist_ok=True)

    @classmethod
    def _to_response(cls, sub: ProjectSubmission) -> SubmissionResponse:
        """Convert ORM model to Pydantic SubmissionResponse."""
        intern_name = (
            sub.intern.user.full_name
            if sub.intern and sub.intern.user
            else f"Intern #{sub.intern_id}"
        )
        intern_email = (
            sub.intern.user.email
            if sub.intern and sub.intern.user
            else None
        )
        project_name = sub.project.name if sub.project else None

        return SubmissionResponse(
            id=sub.id,
            intern_id=sub.intern_id,
            intern_name=intern_name,
            intern_email=intern_email,
            project_id=sub.project_id,
            project_name=project_name,
            title=sub.title,
            description=sub.description,
            github_url=sub.github_url,
            live_demo_url=sub.live_demo_url,
            file_name=sub.file_name,
            file_size_bytes=sub.file_size_bytes or 0,
            status=sub.status,
            manager_feedback=sub.manager_feedback,
            created_at=sub.created_at,
            updated_at=sub.updated_at,
        )

    @classmethod
    async def upload_submission(
        cls,
        db: Session,
        intern_user: User,
        file: UploadFile,
        title: str,
        description: Optional[str] = None,
        github_url: Optional[str] = None,
        live_demo_url: Optional[str] = None,
        project_id: Optional[int] = None,
    ) -> SubmissionResponse:
        """
        Upload project ZIP archive, save metadata, and notify supervising manager.
        """
        cls._ensure_upload_dir()

        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        # Validate file format
        orig_name = file.filename or "project_submission.zip"
        ext = os.path.splitext(orig_name)[1].lower()
        if ext not in [".zip", ".rar", ".tar", ".gz", ".7z", ".pdf"]:
            raise BadRequestException(
                "Invalid file type. Please upload a .zip, .rar, or archive file.",
                error_code="INVALID_FILE_TYPE",
            )

        # Generate unique storage filename
        unique_filename = f"{uuid.uuid4().hex[:12]}_{orig_name}"
        saved_path = os.path.join(UPLOAD_DIR, unique_filename)

        # Save file to disk
        try:
            with open(saved_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            file_size = os.path.getsize(saved_path)
        except Exception as e:
            logger.error(f"Failed to save uploaded file: {e}")
            raise BadRequestException("Could not save project archive", error_code="FILE_SAVE_ERROR")

        # Save in database
        submission = SubmissionRepository.create(
            db=db,
            intern_id=intern_profile.id,
            title=title,
            description=description,
            github_url=github_url,
            live_demo_url=live_demo_url,
            file_path=saved_path,
            file_name=orig_name,
            file_size_bytes=file_size,
            project_id=project_id,
        )

        # Notify supervising manager if assigned
        if intern_profile.manager_id:
            try:
                manager = ManagerRepository.get_by_id(db, manager_id=intern_profile.manager_id)
                if manager and manager.user:
                    notif_msg = (
                        f"Intern {intern_user.full_name} has uploaded a project submission: '{title}'.\n"
                        f"📦 File: {orig_name} ({round(file_size / (1024 * 1024), 2)} MB)\n"
                        f"🔗 Ready for code review and feedback."
                    )
                    notif = Notification(
                        user_id=manager.user.id,
                        title=f"📦 New Project Submission: {title}",
                        message=notif_msg,
                        type=NotificationType.INFO.value,
                        is_read=False,
                        created_at=datetime.utcnow(),
                    )
                    db.add(notif)
                    db.commit()
            except Exception as e:
                logger.warning(f"Could not send submission notification to manager: {e}")

        return cls._to_response(submission)

    @classmethod
    def list_my_submissions(
        cls,
        db: Session,
        intern_user: User,
        page: int = 1,
        page_size: int = 10,
    ) -> PaginatedData[SubmissionResponse]:
        """List all submissions by the logged-in intern."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            return PaginatedData(items=[], total=0, page=page, page_size=page_size, total_pages=0)

        skip = (page - 1) * page_size
        items, total = SubmissionRepository.list_by_intern(
            db=db,
            intern_id=intern_profile.id,
            skip=skip,
            limit=page_size,
        )

        responses = [cls._to_response(s) for s in items]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def list_manager_submissions(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 20,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[SubmissionResponse]:
        """List all submissions from interns supervised by this manager."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        skip = (page - 1) * page_size
        items, total = SubmissionRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
            status_filter=status_filter,
        )

        responses = [cls._to_response(s) for s in items]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def review_submission(
        cls,
        db: Session,
        manager_user: User,
        submission_id: int,
        review_data: SubmissionReviewRequest,
    ) -> SubmissionResponse:
        """
        Manager reviews an intern project submission, updates status, and notifies intern.
        """
        submission = SubmissionRepository.get_by_id(db, submission_id=submission_id)
        if not submission:
            raise NotFoundException("Submission not found", error_code="SUBMISSION_NOT_FOUND")

        updated = SubmissionRepository.update_review(
            db=db,
            submission=submission,
            status=review_data.status,
            feedback=review_data.manager_feedback,
        )

        # Notify Intern
        if updated.intern and updated.intern.user:
            intern_user = updated.intern.user
            status_label = "Approved ✅" if review_data.status == "APPROVED" else "Feedback Provided 📝"
            notif_msg = (
                f"Manager {manager_user.full_name} reviewed your submission '{updated.title}'.\n"
                f"Status: {updated.status}\n"
                f"Feedback: {review_data.manager_feedback or 'No specific comments.'}"
            )
            notif = Notification(
                user_id=intern_user.id,
                title=f"📋 Project Review: {updated.title} ({status_label})",
                message=notif_msg,
                type=NotificationType.INFO.value,
                is_read=False,
                created_at=datetime.utcnow(),
            )
            db.add(notif)
            db.commit()

        return cls._to_response(updated)

    @classmethod
    def get_download_file(
        cls,
        db: Session,
        user: User,
        submission_id: int,
    ) -> FileResponse:
        """Deliver the uploaded project file for download."""
        submission = SubmissionRepository.get_by_id(db, submission_id=submission_id)
        if not submission:
            raise NotFoundException("Submission not found", error_code="SUBMISSION_NOT_FOUND")

        if not os.path.exists(submission.file_path):
            raise NotFoundException("File not found on server storage", error_code="FILE_NOT_FOUND")

        return FileResponse(
            path=submission.file_path,
            filename=submission.file_name,
            media_type="application/zip",
        )
