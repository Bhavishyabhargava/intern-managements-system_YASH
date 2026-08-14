import math
import uuid
from typing import Optional
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import Manager
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.common import PaginatedData
from app.schemas.user import (
    InternResponse,
    ManagerCreate,
    ManagerDetailResponse,
    ManagerListItemResponse,
    UserCreate,
    UserResponse,
)
from app.utils.constants import UserRole
from app.utils.errors import BadRequestException, NotFoundException


class AdminService:
    """Business Logic Service for System Administration workflows."""

    @classmethod
    def create_manager(cls, db: Session, manager_in: ManagerCreate) -> Manager:
        """
        Admin workflow to register a new Manager account.
        
        Business Rules:
        - Email must be unique across system (case-insensitive).
        - Base user created with role MANAGER and is_active=False (admin approval required).
        - Extended profile created in managers table.
        """
        # Rule 1: Email uniqueness check
        existing_user = UserRepository.get_by_email(db, email=manager_in.email)
        if existing_user:
            raise BadRequestException("Email already exists", error_code="EMAIL_EXISTS")

        # Determine password (use provided or generate temporary random password)
        temp_pwd = manager_in.password if manager_in.password else f"Manager@{uuid.uuid4().hex[:8]}"
        pwd_hash = hash_password(temp_pwd)

        # Rule 2: Create base User record (is_active=False for Manager)
        user_create = UserCreate(
            email=manager_in.email,
            password=temp_pwd,
            full_name=manager_in.full_name,
            role=UserRole.MANAGER,
        )
        user = UserRepository.create(
            db=db,
            user_in=user_create,
            password_hash=pwd_hash,
            is_active=False,
        )

        # Rule 3: Create linked Manager profile record
        manager = ManagerRepository.create(
            db=db,
            user_id=user.id,
            department=manager_in.department,
            phone=manager_in.phone,
        )

        return manager

    @classmethod
    def list_managers(
        cls,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> PaginatedData[ManagerListItemResponse]:
        """List all managers with pagination, active status filtering, keyword search, and intern counts."""
        skip = (page - 1) * page_size
        managers, total = ManagerRepository.list(
            db=db,
            skip=skip,
            limit=page_size,
            is_active=is_active,
            search=search,
        )

        items = []
        for mgr in managers:
            count = ManagerRepository.get_intern_count_for_manager(db, manager_id=mgr.id)
            mgr_item = ManagerListItemResponse(
                id=mgr.id,
                user=UserResponse.model_validate(mgr.user),
                department=mgr.department,
                phone=mgr.phone,
                intern_count=count,
                created_at=mgr.created_at,
                updated_at=mgr.updated_at,
            )
            items.append(mgr_item)

        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_manager_detail(cls, db: Session, manager_id: int) -> ManagerDetailResponse:
        """Fetch detailed manager profile including assigned interns and summary metrics."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        interns, count = InternRepository.list_by_manager(db, manager_id=manager_id, skip=0, limit=100)
        intern_responses = [InternResponse.model_validate(i) for i in interns]

        return ManagerDetailResponse(
            id=mgr.id,
            user=UserResponse.model_validate(mgr.user),
            department=mgr.department,
            phone=mgr.phone,
            interns=intern_responses,
            projects_count=0,
            tasks_count=0,
            interns_count=count,
            created_at=mgr.created_at,
            updated_at=mgr.updated_at,
        )

    @classmethod
    def activate_manager(cls, db: Session, manager_id: int) -> Manager:
        """Activate an inactive manager account, allowing them to authenticate into the system."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        UserRepository.update(db, db_user=mgr.user, user_in={"is_active": True})
        db.refresh(mgr)
        return mgr

    @classmethod
    def deactivate_manager(cls, db: Session, manager_id: int) -> Manager:
        """Deactivate an active manager account, immediately revoking login authorization."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        UserRepository.update(db, db_user=mgr.user, user_in={"is_active": False})
        db.refresh(mgr)
        return mgr
