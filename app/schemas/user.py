from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
from app.utils.constants import UserRole


class UserBase(BaseModel):
    """Base shared User properties."""

    email: EmailStr
    full_name: str
    role: UserRole = UserRole.INTERN
    is_active: bool = False


class UserCreate(BaseModel):
    """Schema for user creation requests."""

    email: EmailStr
    password: str
    full_name: str
    role: UserRole = UserRole.INTERN


class UserUpdate(BaseModel):
    """Schema for updating user information."""

    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Public user response schema excluding password hash."""

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserInDB(UserResponse):
    """Internal user model including password_hash."""

    password_hash: str

    model_config = ConfigDict(from_attributes=True)


# --- Manager Schemas ---

class ManagerCreate(BaseModel):
    """Payload schema for Admin creating a new Manager."""

    email: EmailStr
    full_name: str
    department: str
    phone: Optional[str] = None
    password: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Full name cannot be empty")
        return v.strip()

    @field_validator("department")
    @classmethod
    def validate_department_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Department cannot be empty")
        return v.strip()


class ManagerResponse(BaseModel):
    """Schema for Manager profile response."""

    id: int
    user: UserResponse
    department: Optional[str] = None
    phone: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ManagerListItemResponse(ManagerResponse):
    """Schema for item in manager listing with aggregate intern count."""

    intern_count: int = 0


# --- Intern Schemas ---

class InternCreate(BaseModel):
    """Payload schema for Manager registering a new Intern."""

    email: EmailStr
    password: str
    full_name: str
    college: str
    major: str

    @field_validator("full_name")
    @classmethod
    def validate_full_name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Full name cannot be empty")
        return v.strip()

    @field_validator("college")
    @classmethod
    def validate_college_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("College cannot be empty")
        return v.strip()

    @field_validator("major")
    @classmethod
    def validate_major_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Major cannot be empty")
        return v.strip()


class InternUpdate(BaseModel):
    """Schema for updating intern information."""

    full_name: Optional[str] = None
    college: Optional[str] = None
    major: Optional[str] = None


class InternResponse(BaseModel):
    """Schema for Intern profile response."""

    id: int
    user: UserResponse
    manager_id: Optional[int] = None
    college: Optional[str] = None
    major: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ManagerDetailResponse(ManagerResponse):
    """Schema for detailed Manager view including assigned interns and metrics."""

    interns: List[InternResponse] = []
    projects_count: int = 0
    tasks_count: int = 0
    interns_count: int = 0
