import csv
import io
import logging
import math
import uuid
from datetime import datetime
from typing import Any, Tuple
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.notification import Notification
from app.models.user import Intern, Manager, User
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.common import PaginatedData
from app.schemas.notification import ScheduleMeetingRequest, ScheduleMeetingResponse
from app.schemas.user import (
    BulkInternUploadResponse,
    BulkRowError,
    InternCreate,
    InternResponse,
    InternUpdate,
    UserCreate,
)
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.utils.constants import NotificationType, UserRole
from app.utils.errors import BadRequestException, NotFoundException

logger = logging.getLogger("ims_manager_service")


class ManagerService:
    """Business Logic Service for Department Manager workflows."""

    @classmethod
    def get_profile(cls, db: Session, manager_user: User) -> Manager:
        """Fetch profile details for the currently logged-in manager."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise NotFoundException("Manager profile not found", error_code="MANAGER_NOT_FOUND")
        return manager_profile

    @classmethod
    def register_intern(cls, db: Session, manager_user: User, intern_in: InternCreate) -> Intern:
        """
        Manager workflow to register a new Intern under their supervision.
        """
        manager_profile = cls.get_profile(db, manager_user)
        AuthService.validate_password_strength(intern_in.password)

        existing_user = UserRepository.get_by_email(db, email=intern_in.email)
        if existing_user:
            raise BadRequestException("Email already exists", error_code="EMAIL_EXISTS")

        pwd_hash = hash_password(intern_in.password)

        user_create = UserCreate(
            email=intern_in.email,
            password=intern_in.password,
            full_name=intern_in.full_name,
            role=UserRole.INTERN,
        )
        user = UserRepository.create(
            db=db,
            user_in=user_create,
            password_hash=pwd_hash,
            is_active=True,
        )

        intern = InternRepository.create(
            db=db,
            user_id=user.id,
            manager_id=manager_profile.id,
            college=intern_in.college,
            major=intern_in.major,
            phone=intern_in.phone,
            start_date=intern_in.start_date,
            end_date=intern_in.end_date,
            avatar_url=intern_in.avatar_url,
        )

        try:
            EmailService.send_welcome_intern_email(
                to_email=user.email,
                full_name=user.full_name,
                raw_password=intern_in.password,
                manager_name=manager_user.full_name,
                technology=intern.major,
                start_date=intern.start_date.strftime("%Y-%m-%d") if intern.start_date else None,
            )
        except Exception as e:
            logger.warning(f"Could not send welcome email: {e}")

        return intern

    @classmethod
    def bulk_register_interns_csv(
        cls,
        db: Session,
        manager_user: User,
        csv_file_bytes: bytes,
    ) -> BulkInternUploadResponse:
        """
        Process bulk CSV upload, registering each valid intern and isolating errors per row.
        """
        manager_profile = cls.get_profile(db, manager_user)

        try:
            content = csv_file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            content = csv_file_bytes.decode("latin-1")

        csv_reader = csv.DictReader(io.StringIO(content))
        if not csv_reader.fieldnames:
            raise BadRequestException("The uploaded CSV file is empty or missing headers.", error_code="EMPTY_CSV")

        created_interns = []
        errors = []
        row_idx = 1

        for row in csv_reader:
            row_idx += 1
            clean_row = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items() if k}

            email = clean_row.get("email") or clean_row.get("mail") or clean_row.get("email_address")
            f_name = clean_row.get("first_name") or clean_row.get("fname")
            l_name = clean_row.get("last_name") or clean_row.get("lname")
            full_name = clean_row.get("full_name") or clean_row.get("name")
            if not full_name:
                if f_name or l_name:
                    full_name = f"{f_name} {l_name}".strip()
                else:
                    full_name = ""

            password = clean_row.get("password") or clean_row.get("pwd") or "Welcome@123"
            phone = clean_row.get("phone") or clean_row.get("contact") or clean_row.get("mobile") or None
            college = clean_row.get("college") or clean_row.get("university") or "General"
            major = clean_row.get("major") or clean_row.get("domain") or clean_row.get("department") or "General"
            start_date_str = clean_row.get("start_date") or clean_row.get("start") or None
            end_date_str = clean_row.get("end_date") or clean_row.get("end") or None

            # Validate Required Fields
            if not email:
                errors.append(BulkRowError(row=row_idx, email="", name=full_name or "N/A", reason="Missing required email address."))
                continue

            if not full_name:
                errors.append(BulkRowError(row=row_idx, email=email, name="", reason="Missing required intern name."))
                continue

            if "@" not in email or "." not in email:
                errors.append(BulkRowError(row=row_idx, email=email, name=full_name, reason="Invalid email address format."))
                continue

            # Check if email exists
            existing_user = UserRepository.get_by_email(db, email=email)
            if existing_user:
                errors.append(BulkRowError(row=row_idx, email=email, name=full_name, reason=f"Email '{email}' is already registered."))
                continue

            # Parse Dates safely
            parsed_start = None
            if start_date_str:
                try:
                    parsed_start = datetime.strptime(start_date_str, "%Y-%m-%d").date()
                except ValueError:
                    pass

            parsed_end = None
            if end_date_str:
                try:
                    parsed_end = datetime.strptime(end_date_str, "%Y-%m-%d").date()
                except ValueError:
                    pass

            try:
                pwd_hash = hash_password(password)
                user_create = UserCreate(
                    email=email,
                    password=password,
                    full_name=full_name,
                    role=UserRole.INTERN,
                )
                user = UserRepository.create(
                    db=db,
                    user_in=user_create,
                    password_hash=pwd_hash,
                    is_active=True,
                )

                intern = InternRepository.create(
                    db=db,
                    user_id=user.id,
                    manager_id=manager_profile.id,
                    college=college,
                    major=major,
                    phone=phone,
                    start_date=parsed_start,
                    end_date=parsed_end,
                )

                try:
                    EmailService.send_welcome_intern_email(
                        to_email=user.email,
                        full_name=user.full_name,
                        raw_password=password,
                        manager_name=manager_user.full_name,
                        technology=intern.major,
                        start_date=parsed_start.strftime("%Y-%m-%d") if parsed_start else None,
                    )
                except Exception as e:
                    logger.warning(f"Could not send bulk welcome email to {email}: {e}")

                created_interns.append(InternResponse.model_validate(intern))
            except Exception as e:
                logger.error(f"Error registering row {row_idx} ({email}): {e}")
                errors.append(BulkRowError(row=row_idx, email=email, name=full_name, reason=f"Server error: {str(e)}"))

        return BulkInternUploadResponse(
            total_processed=len(created_interns) + len(errors),
            successful_count=len(created_interns),
            failed_count=len(errors),
            created_interns=created_interns,
            errors=errors,
        )

    @classmethod
    def list_interns(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 10,
        search: str = None,
    ) -> PaginatedData[Any]:
        """List all interns assigned to this manager."""
        manager_profile = cls.get_profile(db, manager_user)
        skip = (page - 1) * page_size
        items, total = InternRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
            search=search,
        )

        total_pages = math.ceil(total / page_size) if total > 0 else 1
        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_intern_detail(cls, db: Session, manager_user: User, intern_id: int) -> Intern:
        """
        Fetch details for a specific intern.
        Allows viewing/deleting if assigned to this manager OR if unassigned.
        """
        manager_profile = cls.get_profile(db, manager_user)

        intern = InternRepository.get_by_id(db, intern_id=intern_id)
        if not intern:
            raise NotFoundException("Intern not found", error_code="INTERN_NOT_FOUND")

        if intern.manager_id is not None and intern.manager_id != manager_profile.id:
            raise NotFoundException("Intern is assigned to another manager", error_code="INTERN_NOT_ASSIGNED")

        return intern

    @classmethod
    def update_intern(
        cls,
        db: Session,
        manager_user: User,
        intern_id: int,
        intern_in: InternUpdate,
    ) -> Intern:
        """Update intern profile information."""
        intern = cls.get_intern_detail(db, manager_user=manager_user, intern_id=intern_id)
        updated_intern = InternRepository.update(db=db, db_intern=intern, intern_in=intern_in)
        return updated_intern

    @classmethod
    def delete_intern(cls, db: Session, manager_user: User, intern_id: int) -> None:
        """Delete/remove an intern profile."""
        intern = cls.get_intern_detail(db, manager_user=manager_user, intern_id=intern_id)
        InternRepository.delete(db=db, db_intern=intern)

    @classmethod
    def schedule_sync_meeting(
        cls,
        db: Session,
        manager_user: User,
        payload: ScheduleMeetingRequest,
    ) -> ScheduleMeetingResponse:
        """
        Schedule a 1-on-1 Google Meet sync with an intern and dispatch live in-app and email notifications.
        """
        intern = cls.get_intern_detail(db, manager_user=manager_user, intern_id=payload.intern_id)
        intern_user = intern.user
        if not intern_user:
            raise NotFoundException("Intern user account not found", error_code="USER_NOT_FOUND")

        # Generate standard Google Meet link if not provided
        meet_link = payload.meeting_link
        if not meet_link or not meet_link.strip():
            random_code = f"{uuid.uuid4().hex[:3]}-{uuid.uuid4().hex[3:7]}-{uuid.uuid4().hex[7:10]}"
            meet_link = f"https://meet.google.com/{random_code}"

        # Create in-app Notification for Intern
        notif_msg = (
            f"Manager {manager_user.full_name} has scheduled a 1-on-1 sync meeting.\n"
            f"📅 Time: {payload.scheduled_time}\n"
            f"🔗 Meet Link: {meet_link}\n"
            f"📝 Agenda: {payload.agenda or 'Performance review and technical sprint sync'}"
        )

        notification = Notification(
            user_id=intern_user.id,
            title=f"📹 1-on-1 Sync: {payload.title}",
            message=notif_msg,
            type=NotificationType.INFO.value,
            is_read=False,
            created_at=datetime.utcnow(),
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)

        # Dispatch SMTP Email to Intern
        try:
            EmailService.send_meeting_notification_email(
                to_email=intern_user.email,
                intern_name=intern_user.full_name,
                manager_name=manager_user.full_name,
                meeting_title=payload.title,
                scheduled_time=payload.scheduled_time,
                meeting_link=meet_link,
                agenda=payload.agenda,
            )
        except Exception as e:
            logger.warning(f"Could not send meeting notification email: {e}")

        return ScheduleMeetingResponse(
            intern_id=intern.id,
            intern_name=intern_user.full_name,
            title=payload.title,
            scheduled_time=payload.scheduled_time,
            meeting_link=meet_link,
            agenda=payload.agenda,
            notification_id=notification.id,
        )
