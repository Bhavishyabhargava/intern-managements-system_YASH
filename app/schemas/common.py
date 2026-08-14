from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """Standard success API response wrapper."""

    success: bool = True
    message: str = "Operation completed successfully"
    data: Optional[T] = None


class PaginatedData(BaseModel, Generic[T]):
    """Container for paginated items with meta headers."""

    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class PaginatedResponseModel(BaseModel, Generic[T]):
    """Standard paginated API response wrapper."""

    success: bool = True
    message: str = "Data retrieved successfully"
    data: PaginatedData[T]


class ErrorResponseModel(BaseModel):
    """Standard error API response schema."""

    success: bool = False
    message: str
    error_code: str = "ERROR"
    data: Optional[dict] = None
