import logging
from datetime import date
from typing import List, Optional, Tuple
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.models.user import Intern, Manager, User
from app.schemas.user import InternUpdate, UserCreate, UserUpdate
from app.utils.constants import UserRole

logger = logging.getLogger("ims_user_repository")


class UserRepository:
    """Data Access Layer for User entity CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        user_in: UserCreate,
        password_hash: str,
        is_active: bool = True,
    ) -> User:
        """Create a new User record in database."""
        db_user = User(
            email=user_in.email.lower().strip(),
            password_hash=password_hash,
            full_name=user_in.full_name.strip(),
            role=user_in.role.value if hasattr(user_in.role, "value") else str(user_in.role),
            is_active=is_active,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        """Fetch User by primary key ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        """Fetch User by email (case-insensitive lookup)."""
        return db.query(User).filter(func.lower(User.email) == email.lower().strip()).first()

    @staticmethod
    def list_users(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[User], int]:
        """List users with pagination, role filter, active state filter, and text search."""
        query = db.query(User)

        if role:
            query = query.filter(User.role == role)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        if search and search.strip():
            search_pattern = f"%{search.strip().lower()}%"
            query = query.filter(
                (func.lower(User.email).like(search_pattern))
                | (func.lower(User.full_name).like(search_pattern))
            )

        total = query.count()
        users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
        return users, total

    @staticmethod
    def update(db: Session, db_user: User, user_in: UserUpdate) -> User:
        """Update existing User fields."""
        update_data = user_in.model_dump(exclude_unset=True)

        if "full_name" in update_data and update_data["full_name"]:
            db_user.full_name = update_data["full_name"].strip()

        if "email" in update_data and update_data["email"]:
            db_user.email = update_data["email"].lower().strip()

        if "role" in update_data and update_data["role"]:
            db_user.role = update_data["role"].value if hasattr(update_data["role"], "value") else str(update_data["role"])

        if "is_active" in update_data and update_data["is_active"] is not None:
            db_user.is_active = update_data["is_active"]

        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user


class ManagerRepository:
    """Data Access Layer for Manager profile CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        user_id: int,
        department: str = "General",
        phone: Optional[str] = None,
    ) -> Manager:
        """Create a new Manager profile linked to a User."""
        manager = Manager(
            user_id=user_id,
            department=department.strip(),
            phone=phone.strip() if phone else None,
        )
        db.add(manager)
        db.commit()
        db.refresh(manager)
        return manager

    @staticmethod
    def get_by_id(db: Session, manager_id: int) -> Optional[Manager]:
        """Fetch Manager record by primary key ID."""
        return db.query(Manager).filter(Manager.id == manager_id).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: int) -> Optional[Manager]:
        """Fetch Manager record by linked user_id."""
        return db.query(Manager).filter(Manager.user_id == user_id).first()

    @staticmethod
    def list_managers(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[Manager], int]:
        """List manager profiles with pagination and search."""
        query = db.query(Manager).join(User, Manager.user_id == User.id)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        if search and search.strip():
            search_pattern = f"%{search.strip().lower()}%"
            query = query.filter(
                (func.lower(User.email).like(search_pattern))
                | (func.lower(User.full_name).like(search_pattern))
                | (func.lower(Manager.department).like(search_pattern))
            )

        total = query.count()
        managers = query.order_by(Manager.created_at.desc()).offset(skip).limit(limit).all()
        return managers, total

    @staticmethod
    def get_intern_count_for_manager(db: Session, manager_id: int) -> int:
        """Count total interns assigned to a manager."""
        return db.query(Intern).filter(Intern.manager_id == manager_id).count()


class InternRepository:
    """Data Access Layer for Intern profile CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        user_id: int,
        manager_id: Optional[int] = None,
        college: Optional[str] = "General",
        major: Optional[str] = "General",
        phone: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        avatar_url: Optional[str] = None,
    ) -> Intern:
        """Create a new Intern profile linked to a User."""
        intern = Intern(
            user_id=user_id,
            manager_id=manager_id,
            college=college or "General",
            major=major or "General",
            phone=phone.strip() if phone else None,
            start_date=start_date,
            end_date=end_date,
            avatar_url=avatar_url.strip() if avatar_url else None,
        )
        db.add(intern)
        db.commit()
        db.refresh(intern)
        return intern

    @staticmethod
    def get_by_id(db: Session, intern_id: int) -> Optional[Intern]:
        """Fetch Intern record by primary key ID."""
        return db.query(Intern).filter(Intern.id == intern_id).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: int) -> Optional[Intern]:
        """Fetch Intern record by linked user_id. Lazily creates Intern profile for self-registered interns."""
        intern = db.query(Intern).filter(Intern.user_id == user_id).first()
        if not intern:
            user = db.query(User).filter(User.id == user_id).first()
            if user and user.role == "INTERN":
                intern = Intern(user_id=user_id, college="General", major="General")
                db.add(intern)
                db.commit()
                db.refresh(intern)
        return intern

    @staticmethod
    def list_by_manager(
        db: Session,
        manager_id: int,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None,
    ) -> Tuple[List[Intern], int]:
        """
        List interns assigned to a specific manager or unassigned.
        Active interns appear first, ended tenures appear last,
        with alphabetical ordering by full name (A-Z) in both groups.
        """
        today = date.today()
        # 0 = active / ongoing / future, 1 = tenure ended
        is_tenure_ended = case(
            (Intern.end_date != None, case((Intern.end_date < today, 1), else_=0)),
            else_=0
        )

        query = (
            db.query(Intern)
            .outerjoin(User, Intern.user_id == User.id)
            .filter(
                (Intern.manager_id == manager_id) | (Intern.manager_id.is_(None))
            )
        )

        if search and search.strip():
            search_pattern = f"%{search.strip().lower()}%"
            query = query.filter(
                (func.lower(User.email).like(search_pattern))
                | (func.lower(User.full_name).like(search_pattern))
                | (func.lower(Intern.college).like(search_pattern))
                | (func.lower(Intern.major).like(search_pattern))
                | (func.lower(Intern.phone).like(search_pattern))
            )

        total = query.count()
        interns = (
            query.order_by(
                is_tenure_ended.asc(),
                func.coalesce(func.lower(User.full_name), '').asc(),
                Intern.created_at.desc(),
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return interns, total

    @staticmethod
    def update(
        db: Session,
        db_intern: Intern,
        intern_in: InternUpdate,
    ) -> Intern:
        """Update existing Intern profile and linked User attributes."""
        update_data = intern_in.model_dump(exclude_unset=True)

        # Update full name if first_name / last_name or full_name provided
        if "full_name" in update_data and update_data["full_name"]:
            db_intern.user.full_name = update_data["full_name"].strip()
        elif "first_name" in update_data or "last_name" in update_data:
            fn = update_data.get("first_name", "") or ""
            ln = update_data.get("last_name", "") or ""
            if fn or ln:
                db_intern.user.full_name = f"{fn} {ln}".strip()

        if "college" in update_data and update_data["college"]:
            db_intern.college = update_data["college"].strip()

        if "major" in update_data and update_data["major"]:
            db_intern.major = update_data["major"].strip()

        if "phone" in update_data:
            db_intern.phone = update_data["phone"].strip() if update_data["phone"] else None

        if "start_date" in update_data:
            db_intern.start_date = update_data["start_date"]

        if "end_date" in update_data:
            db_intern.end_date = update_data["end_date"]

        if "avatar_url" in update_data:
            db_intern.avatar_url = update_data["avatar_url"].strip() if update_data["avatar_url"] else None

        db.add(db_intern)
        db.commit()
        db.refresh(db_intern)
        return db_intern

    @staticmethod
    def delete(db: Session, db_intern: Intern) -> None:
        """Permanently delete intern profile and linked base user from database."""
        user = db_intern.user
        if user:
            db.delete(user)
        else:
            db.delete(db_intern)
        db.commit()
