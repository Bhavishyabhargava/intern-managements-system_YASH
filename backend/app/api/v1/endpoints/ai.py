import logging
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import (
    InterviewAnswerEvaluationResponse,
    InterviewAnswerRequest,
    InterviewQuestionResponse,
    InterviewStartRequest,
    PerformanceInsightsRequest,
    PerformanceInsightsResponse,
    ResumeAnalyzeResponse,
    ResumeSkillGapResponse,
    ResumeSkillMatchRequest,
    ResumeSkillMatchResponse,
    SkillGapAnalyzeRequest,
    SkillGapAnalyzeResponse,
    SmartEmailComposeRequest,
    SmartEmailComposeResponse,
    TaskDifficultyPredictRequest,
    TaskDifficultyResponse,
    TeamMatcherRequest,
    TeamMatcherResponse,
    WorkloadForecastRequest,
    WorkloadForecastResponse,
)
from app.schemas.common import ResponseModel
from app.services.ai.ai_email_service import AIEmailService
from app.services.ai.ai_interview_service import AIInterviewService
from app.services.ai.ai_pairing_service import AIPairingService
from app.services.ai.ai_performance_service import AIPerformanceService
from app.services.ai.ai_resume_service import AIResumeService
from app.services.ai.ai_skill_service import AISkillService
from app.services.ai.ai_task_service import AITaskService
from app.services.ai.ai_workload_service import AIWorkloadService
from app.utils.errors import BadRequestException

logger = logging.getLogger("ims_ai_endpoints")

router = APIRouter(prefix="/ai", tags=["AI & Intelligent Features"])


# --- Feature #1: Task Difficulty Prediction ---

@router.post(
    "/tasks/predict-difficulty",
    response_model=ResponseModel[TaskDifficultyResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Task Difficulty & Workload Prediction API",
    description="Predict task complexity level, estimated hours, and suggested subtasks using Gemini AI.",
)
def predict_task_difficulty(
    payload: TaskDifficultyPredictRequest,
    current_user: User = Depends(get_current_user),
):
    """Analyze a task and predict its complexity."""
    prediction = AITaskService.predict_difficulty(payload)
    return ResponseModel(
        success=True,
        message="Task difficulty predicted successfully",
        data=prediction,
    )


# --- Feature #8: Resume Analyzer ---

@router.post(
    "/resume/analyze",
    response_model=ResponseModel[ResumeAnalyzeResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Resume Analyzer & Parser API",
    description="Upload a PDF or image resume to extract candidate details, skills, and quality score using Gemini Vision.",
)
async def analyze_resume(
    file: UploadFile = File(..., description="Resume PDF, PNG, or JPG file"),
    intern_major: Optional[str] = Form(None, description="Optional target major or interest area"),
    current_user: User = Depends(get_current_user),
):
    """Parses resume file using Gemini Multimodal Vision API."""
    if not file.filename:
        raise BadRequestException("No file uploaded", error_code="EMPTY_FILE")

    content_type = file.content_type or "application/pdf"
    file_bytes = await file.read()

    if len(file_bytes) == 0:
        raise BadRequestException("Uploaded file is empty", error_code="EMPTY_FILE")

    if len(file_bytes) > 10 * 1024 * 1024:  # 10 MB limit
        raise BadRequestException("File size exceeds 10MB limit", error_code="FILE_TOO_LARGE")

    extracted_data = AIResumeService.analyze_resume(
        file_bytes=file_bytes,
        filename=file.filename,
        content_type=content_type,
        intern_major=intern_major,
    )

    return ResponseModel(
        success=True,
        message="Resume analyzed successfully",
        data=extracted_data,
    )


@router.post(
    "/resume/match-skills",
    response_model=ResponseModel[ResumeSkillMatchResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Match Resume Skills with Project Requirements API",
    description="Calculates skill match percentage and gap analysis for a project.",
)
def match_resume_skills(
    payload: ResumeSkillMatchRequest,
    current_user: User = Depends(get_current_user),
):
    """Match extracted skills against project requirements."""
    match_result = AIResumeService.match_skills(payload)
    return ResponseModel(
        success=True,
        message="Skill matching completed successfully",
        data=match_result,
    )


# --- Feature #2: Performance Insights ---

@router.post(
    "/performance/insights",
    response_model=ResponseModel[PerformanceInsightsResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Performance Insights & Growth Evaluation API",
    description="Generates performance ratings, strengths, growth areas, and manager action items.",
)
def evaluate_performance(
    payload: PerformanceInsightsRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate AI-powered intern performance evaluation."""
    insights = AIPerformanceService.evaluate_performance(payload)
    return ResponseModel(
        success=True,
        message="Performance evaluated successfully",
        data=insights,
    )


# --- Feature #3: Skill Gap Analyzer ---

@router.post(
    "/skills/analyze-gap",
    response_model=ResponseModel[SkillGapAnalyzeResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Skill Gap & Learning Roadmap API",
    description="Analyzes readiness percentage and builds structured learning roadmaps.",
)
def analyze_skill_gap(
    payload: SkillGapAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    """Analyze skill gap and create prioritized learning roadmap."""
    gap_analysis = AISkillService.analyze_skill_gap(payload)
    return ResponseModel(
        success=True,
        message="Skill gap analysis completed successfully",
        data=gap_analysis,
    )


@router.post(
    "/skills/analyze-from-resume",
    response_model=ResponseModel[ResumeSkillGapResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Resume-Driven Skill Gap Analyzer API",
    description="Upload candidate resume PDF/Image to extract verified skills and generate personalized skill gap analysis against a target role.",
)
async def analyze_skill_gap_from_resume(
    file: UploadFile = File(..., description="Resume PDF, PNG, or JPG file"),
    target_role: Optional[str] = Form("Full Stack Engineer (React & Python)", description="Target engineering role"),
    current_user: User = Depends(get_current_user),
):
    """Parses resume and generates customized skill gap analysis."""
    if not file.filename:
        raise BadRequestException("No file uploaded", error_code="EMPTY_FILE")

    content_type = file.content_type or "application/pdf"
    file_bytes = await file.read()

    if len(file_bytes) == 0:
        raise BadRequestException("Uploaded file is empty", error_code="EMPTY_FILE")

    if len(file_bytes) > 10 * 1024 * 1024:
        raise BadRequestException("File size exceeds 10MB limit", error_code="FILE_TOO_LARGE")

    result = AISkillService.analyze_skill_gap_from_resume(
        file_bytes=file_bytes,
        filename=file.filename,
        content_type=content_type,
        target_role=target_role,
        intern_name=current_user.full_name,
    )

    return ResponseModel(
        success=True,
        message="Resume skill gap analysis completed successfully",
        data=result,
    )


# --- Feature #4: Smart Email Composer ---

@router.post(
    "/email/compose",
    response_model=ResponseModel[SmartEmailComposeResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Smart Email Composer API",
    description="Drafts customized professional HTML and plain text emails for intern communication.",
)
def compose_email(
    payload: SmartEmailComposeRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate contextual email draft using AI."""
    draft = AIEmailService.compose_email(payload)
    return ResponseModel(
        success=True,
        message="Email draft generated successfully",
        data=draft,
    )


# --- Feature #5: Team Collaboration Matcher ---

@router.post(
    "/teams/match",
    response_model=ResponseModel[TeamMatcherResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Team Collaboration & Pod Matching API",
    description="Recommends optimal collaborative pairings and roles based on project tech stack.",
)
def match_team(
    payload: TeamMatcherRequest,
    current_user: User = Depends(get_current_user),
):
    """Match candidates into high-synergy teams."""
    teams = AIPairingService.suggest_teams(payload)
    return ResponseModel(
        success=True,
        message="Team suggestions generated successfully",
        data=teams,
    )


# --- Feature #7: Workload Predictor & Capacity Forecast ---

@router.post(
    "/workload/forecast",
    response_model=ResponseModel[WorkloadForecastResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Workload Predictor & Capacity Forecast API",
    description="Forecasts sprint workload, detects burnout risks, and suggests capacity rebalancing.",
)
def forecast_workload(
    payload: WorkloadForecastRequest,
    current_user: User = Depends(get_current_user),
):
    """Forecast team workload and burnout risks."""
    forecast = AIWorkloadService.forecast_workload(payload)
    return ResponseModel(
        success=True,
        message="Workload forecast generated successfully",
        data=forecast,
    )


# --- Feature #6: AI Mock Interview Prep Assistant ---

@router.post(
    "/interview/start",
    response_model=ResponseModel[InterviewQuestionResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Start Mock Interview Session API",
    description="Starts a new tailored mock technical or behavioral interview and returns Question #1.",
)
def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
):
    """Initiate mock interview session."""
    q1 = AIInterviewService.start_interview(payload)
    return ResponseModel(
        success=True,
        message="Interview session started",
        data=q1,
    )


@router.post(
    "/interview/answer",
    response_model=ResponseModel[InterviewAnswerEvaluationResponse],
    status_code=status.HTTP_200_OK,
    summary="AI Evaluate Mock Interview Answer API",
    description="Evaluates intern's answer with instant scoring, feedback, and delivers Question #N+1 or Final Scorecard.",
)
def evaluate_interview_answer(
    payload: InterviewAnswerRequest,
    current_user: User = Depends(get_current_user),
):
    """Evaluate candidate answer and advance interview."""
    eval_res = AIInterviewService.evaluate_answer(payload)
    return ResponseModel(
        success=True,
        message="Answer evaluated successfully",
        data=eval_res,
    )
