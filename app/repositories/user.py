from typing import Any, Dict, List, Optional, Tuple, Union
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.user import Intern, Manager, User
from app.schemas.user import InternUpdate, UserCreate, UserUpdate


class UserRepository:
    """Data Access Layer for User entity CRUD operations."""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        """Fetch user by primary key ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        """Fetch user by email using case-insensitive comparison."""
        return db.query(User).filter(func.lower(User.email) == func.lower(email)).first()

    @staticmethod
    def create(
        db: Session,
        user_in: UserCreate,
        password_hash: str,
        is_active: bool = False,
    ) -> User:
        """Create new User record in database."""
        db_user = User(
            email=user_in.email.lower(),
            password_hash=password_hash,
            full_name=user_in.full_name,
            role=user_in.role.value if hasattr(user_in.role, "value") else str(user_in.role),
            is_active=is_active,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def update(
        db: Session,
        db_user: User,
        user_in: Union[UserUpdate, Dict[str, Any]],
    ) -> User:
        """Update existing User record fields."""
        if isinstance(user_in, dict):
            update_data = user_in
        else:
            update_data = user_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_user, field) and value is not None:
                if field == "email":
                    value = value.lower()
                elif field == "role" and hasattr(value, "value"):
                    value = value.value
                setattr(db_user, field, value)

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
        department: str,
        phone: Optional[str] = None,
    ) -> Manager:
        """Create a new Manager profile linked to a User."""
        manager = Manager(
            user_id=user_id,
            department=department,
            phone=phone,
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
        """Fetch Manager record by linked user_id. Creates default profile if missing."""
        manager = db.query(Manager).filter(Manager.user_id == user_id).first()
        if not manager:
            user = db.query(User).filter(User.id == user_id).first()
            if user and user.role == "MANAGER":
                manager = Manager(user_id=user_id, department="General")
                db.add(manager)
                db.commit()
                db.refresh(manager)
        return manager

    @staticmethod
    def get_intern_count_for_manager(db: Session, manager_id: int) -> int:
        """Get total count of assigned interns for a manager."""
        return db.query(Intern).filter(Intern.manager_id == manager_id).count()

    @staticmethod
    def list(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[Manager], int]:
        """List managers with pagination and filters."""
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


class InternRepository:
    """Data Access Layer for Intern profile CRUD operations."""

    @staticmethod
    def create(
        db: Session,
        user_id: int,
        manager_id: Optional[int] = None,
        college: str = "General",
        major: str = "General",
    ) -> Intern:
        """Create a new Intern profile linked to a User."""
        intern = Intern(
            user_id=user_id,
            manager_id=manager_id,
            college=college,
            major=major,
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
    ) -> Tuple[List[Intern], int]:
        """List interns assigned to a specific manager with pagination."""
        query = db.query(Intern).filter(Intern.manager_id == manager_id)
        total = query.count()
        interns = query.order_by(Intern.created_at.desc()).offset(skip).limit(limit).all()
        return interns, total

    @staticmethod
    def update(
        db: Session,
        db_intern: Intern,
        intern_in: InternUpdate,
    ) -> Intern:
        """Update existing Intern profile and linked User attributes."""
        update_data = intern_in.model_dump(exclude_unset=True)

        if "full_name" in update_data and update_data["full_name"]:
            db_intern.user.full_name = update_data["full_name"].strip()

        if "college" in update_data and update_data["college"]:
            db_intern.college = update_data["college"].strip()

        if "major" in update_data and update_data["major"]:
            db_intern.major = update_data["major"].strip()

        db.add(db_intern)
        db.commit()
        db.refresh(db_intern)
        return db_intern
