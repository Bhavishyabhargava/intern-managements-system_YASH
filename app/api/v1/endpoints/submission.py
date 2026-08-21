from typing import Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_intern, get_current_manager, get_current_user, get_db
from app.models.user import User
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.submission import SubmissionResponse, SubmissionReviewRequest
from app.services.submission_service import SubmissionService

router = APIRouter()


@router.post(
    "/upload",
    response_model=ResponseModel[SubmissionResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Intern Upload Project ZIP Submission",
    description="Intern endpoint to upload project archive (.zip, .tar.gz), github link, demo link, and notes.",
)
async def upload_project_submission(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    github_url: Optional[str] = Form(None),
    live_demo_url: Optional[str] = Form(None),
    project_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Handle multipart project zip upload from intern."""
    res = await SubmissionService.upload_submission(
        db=db,
        intern_user=current_intern,
        file=file,
        title=title,
        description=description,
        github_url=github_url,
        live_demo_url=live_demo_url,
        project_id=project_id,
    )
    return ResponseModel(
        success=True,
        message="Project submission uploaded successfully! Supervising manager has been notified.",
        data=res,
    )


@router.get(
    "/my",
    response_model=PaginatedResponseModel[SubmissionResponse],
    status_code=status.HTTP_200_OK,
    summary="Intern List Own Project Submissions",
)
def list_my_submissions(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_intern: User = Depends(get_current_intern),
):
    """Fetch all project submissions uploaded by current intern."""
    paginated = SubmissionService.list_my_submissions(
        db=db,
        intern_user=current_intern,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponseModel(
        success=True,
        message="Project submissions retrieved successfully",
        data=paginated,
    )


@router.get(
    "/manager",
    response_model=PaginatedResponseModel[SubmissionResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager List Team Intern Project Submissions",
)
def list_manager_submissions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, description="Filter by status: SUBMITTED, APPROVED, CHANGES_REQUESTED"),
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Fetch project submissions from interns supervised by current manager."""
    paginated = SubmissionService.list_manager_submissions(
        db=db,
        manager_user=current_manager,
        page=page,
        page_size=page_size,
        status_filter=status,
    )
    return PaginatedResponseModel(
        success=True,
        message="Team project submissions retrieved successfully",
        data=paginated,
    )


@router.patch(
    "/{submission_id}/review",
    response_model=ResponseModel[SubmissionResponse],
    status_code=status.HTTP_200_OK,
    summary="Manager Review & Grade Submission",
)
def review_submission(
    submission_id: int,
    payload: SubmissionReviewRequest,
    db: Session = Depends(get_db),
    current_manager: User = Depends(get_current_manager),
):
    """Manager reviews intern project submission with approval and comments."""
    updated = SubmissionService.review_submission(
        db=db,
        manager_user=current_manager,
        submission_id=submission_id,
        review_data=payload,
    )
    return ResponseModel(
        success=True,
        message="Project review submitted and intern notified successfully",
        data=updated,
    )


@router.get(
    "/{submission_id}/download",
    summary="Download Project ZIP File",
)
def download_submission_file(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Deliver project submission archive file for download."""
    return SubmissionService.get_download_file(
        db=db,
        user=current_user,
        submission_id=submission_id,
    )
