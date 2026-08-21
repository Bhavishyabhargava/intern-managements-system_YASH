from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, ConfigDict, field_validator, model_validator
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
    """Payload schema for Manager registering a new Intern with full details."""

    email: EmailStr
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    college: str
    major: str
    phone: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    avatar_url: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def assemble_full_name(cls, values: dict) -> dict:
        if isinstance(values, dict):
            fn = values.get("first_name", "") or ""
            ln = values.get("last_name", "") or ""
            full = values.get("full_name", "") or ""
            if not full and (fn or ln):
                values["full_name"] = f"{fn} {ln}".strip()
            elif not full:
                values["full_name"] = "Intern Candidate"
        return values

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

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    college: Optional[str] = None
    major: Optional[str] = None
    phone: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    avatar_url: Optional[str] = None


class InternResponse(BaseModel):
    """Schema for Intern profile response."""

    id: int
    user: Optional[UserResponse] = None
    manager_id: Optional[int] = None
    college: Optional[str] = None
    major: Optional[str] = None
    phone: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    avatar_url: Optional[str] = None
    is_tenure_active: Optional[bool] = True
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def calculate_tenure_status(self) -> "InternResponse":
        if self.end_date:
            today = datetime.utcnow().date()
            self.is_tenure_active = self.end_date >= today
        else:
            self.is_tenure_active = True
        return self

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)


class ManagerDetailResponse(ManagerResponse):
    """Schema for detailed Manager view including assigned interns and metrics."""

    interns: List[InternResponse] = []
    projects_count: int = 0
    tasks_count: int = 0
    interns_count: int = 0


# --- Bulk Upload Schemas ---

class BulkRowError(BaseModel):
    row: int
    email: Optional[str] = None
    name: Optional[str] = None
    reason: str


class BulkInternUploadResponse(BaseModel):
    total_processed: int
    successful_count: int
    failed_count: int
    created_interns: List[InternResponse] = []
    errors: List[BulkRowError] = []

