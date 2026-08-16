from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# --- Feature #1: Task Difficulty Schemas ---

class TaskDifficultyPredictRequest(BaseModel):
    """Payload schema for predicting task difficulty."""
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Detailed task requirements")
    technology: Optional[str] = Field(None, description="Technology stack e.g. React, Python, PostgreSQL")


class TaskDifficultyResponse(BaseModel):
    """Response schema for predicted task difficulty."""
    complexity: str = Field(..., description="EASY | MEDIUM | HARD | EXPERT")
    estimated_hours: int = Field(..., description="Estimated hours to complete")
    confidence_score: float = Field(..., description="Confidence score from 0.0 to 1.0")
    reasoning: str = Field(..., description="Brief rationale behind the prediction")
    suggested_skills: List[str] = Field(default_factory=list, description="Recommended skills for this task")
    subtasks_breakdown: List[str] = Field(default_factory=list, description="Suggested steps or subtasks")

    model_config = ConfigDict(from_attributes=True)


# --- Feature #8: Resume Analyzer Schemas ---

class ResumePersonalInfo(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None


class ResumeEducation(BaseModel):
    college: Optional[str] = None
    degree: Optional[str] = None
    major: Optional[str] = None
    cgpa_or_percentage: Optional[str] = None
    graduation_year: Optional[str] = None


class ResumeSkills(BaseModel):
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    tools_and_frameworks: List[str] = Field(default_factory=list)


class ResumeExperience(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    duration: Optional[str] = None
    highlights: List[str] = Field(default_factory=list)


class ResumeQualityScore(BaseModel):
    score: float = Field(..., description="Overall score out of 10")
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    summary: str = Field(..., description="Executive summary of candidate profile")


class ResumeAnalyzeResponse(BaseModel):
    """Complete parsed resume response schema."""
    personal_info: ResumePersonalInfo
    education: ResumeEducation
    skills: ResumeSkills
    experience: List[ResumeExperience] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    resume_quality: ResumeQualityScore

    model_config = ConfigDict(from_attributes=True)


class ResumeSkillMatchRequest(BaseModel):
    """Request schema for matching extracted resume skills with project requirements."""
    resume_skills: List[str]
    project_requirements: List[str]


class ResumeSkillMatchResponse(BaseModel):
    """Response schema for skill match score & breakdown."""
    match_percentage: int
    matched_skills: List[str]
    missing_skills: List[str]
    recommendation: str

    model_config = ConfigDict(from_attributes=True)


# --- Feature #2: Performance Insights Schemas ---

class PerformanceInsightsRequest(BaseModel):
    """Request schema for generating intern performance analytics."""
    intern_id: Optional[int] = None
    intern_name: str
    completed_tasks_count: int
    in_progress_tasks_count: int
    attendance_rate: float
    average_task_progress: float
    timeframe_days: int = 30


class PerformanceInsightsResponse(BaseModel):
    """Response schema for AI performance assessment."""
    performance_rating: str = Field(..., description="EXCELLENT | GOOD | AVERAGE | NEEDS_ATTENTION")
    performance_score: float = Field(..., description="Score out of 100")
    velocity_assessment: str
    strengths: List[str] = Field(default_factory=list)
    areas_for_growth: List[str] = Field(default_factory=list)
    manager_action_items: List[str] = Field(default_factory=list)
    personalized_feedback: str

    model_config = ConfigDict(from_attributes=True)


# --- Feature #3: Skill Gap Analyzer Schemas ---

class SkillGapAnalyzeRequest(BaseModel):
    """Request schema for analyzing intern skill gaps."""
    intern_name: str
    current_skills: List[str]
    target_role_or_project: str
    required_skills: List[str]


class SkillLearningResource(BaseModel):
    skill_name: str
    priority: str = Field(..., description="HIGH | MEDIUM | LOW")
    estimated_learning_hours: int
    recommended_topics: List[str]


class SkillGapAnalyzeResponse(BaseModel):
    """Response schema for skill gap analysis."""
    readiness_percentage: int
    critical_missing_skills: List[str]
    matching_skills: List[str]
    learning_roadmap: List[SkillLearningResource] = Field(default_factory=list)
    overall_recommendation: str

    model_config = ConfigDict(from_attributes=True)


class ResumeSkillGapResponse(BaseModel):
    """Combined response schema for Resume-Driven Skill Gap Analysis."""
    candidate_name: str
    target_role: str
    extracted_skills: List[str] = Field(default_factory=list)
    readiness_percentage: int
    matched_skills: List[str] = Field(default_factory=list)
    critical_missing_skills: List[str] = Field(default_factory=list)
    learning_roadmap: List[SkillLearningResource] = Field(default_factory=list)
    resume_quality_score: float
    overall_recommendation: str

    model_config = ConfigDict(from_attributes=True)


# --- Feature #4: Smart Email Composer Schemas ---

class SmartEmailComposeRequest(BaseModel):
    """Request schema for generating contextual emails."""
    recipient_name: str
    recipient_role: str = "INTERN"
    email_purpose: str = Field(..., description="STATUS_UPDATE | WARNING_NOTICE | TASK_ASSIGNMENT | ONBOARDING_WELCOME | APPRECIATION")
    context_notes: Optional[str] = None
    project_or_task_name: Optional[str] = None


class SmartEmailComposeResponse(BaseModel):
    """Response schema for AI generated email."""
    subject_line: str
    body_html: str
    body_plain_text: str
    tone: str
    suggested_action: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# --- Feature #5: Team Collaboration Matcher Schemas ---

class CandidateInternInput(BaseModel):
    id: int
    name: str
    skills: List[str] = Field(default_factory=list)
    major: Optional[str] = None
    active_tasks_count: int = 0


class TeamMatcherRequest(BaseModel):
    """Request schema for finding optimal intern teams."""
    project_name: str
    project_description: Optional[str] = None
    required_technologies: List[str]
    team_size: int = 2
    candidates: List[CandidateInternInput] = Field(default_factory=list)


class MatchedTeamMember(BaseModel):
    id: int
    name: str
    assigned_role: str
    key_strengths_for_project: List[str]


class TeamSuggestionGroup(BaseModel):
    team_name: str
    synergy_score: int = Field(..., description="Score 0 to 100")
    members: List[MatchedTeamMember]
    skill_coverage_percentage: int
    pairing_rationale: str


class TeamMatcherResponse(BaseModel):
    """Response schema for team suggestions."""
    project_name: str
    suggested_teams: List[TeamSuggestionGroup] = Field(default_factory=list)
    overall_assessment: str

    model_config = ConfigDict(from_attributes=True)


# --- Feature #7: Workload Predictor & Capacity Forecast Schemas ---

class InternWorkloadItem(BaseModel):
    intern_id: int
    intern_name: str
    assigned_tasks_count: int
    total_estimated_hours: int
    capacity_utilization_pct: int
    burnout_risk: str = Field(..., description="LOW | MODERATE | HIGH | CRITICAL")
    suggested_action: str


class WorkloadForecastRequest(BaseModel):
    """Request schema for workload and deadline forecasting."""
    manager_name: str
    timeframe_weeks: int = 2
    interns: List[CandidateInternInput] = Field(default_factory=list)


class WorkloadForecastResponse(BaseModel):
    """Response schema for capacity and workload distribution."""
    overall_team_health: str = Field(..., description="OPTIMAL | BALANCED | OVERLOADED | AT_RISK")
    average_utilization_pct: int
    intern_workloads: List[InternWorkloadItem] = Field(default_factory=list)
    rebalancing_recommendations: List[str] = Field(default_factory=list)
    summary: str

    model_config = ConfigDict(from_attributes=True)


# --- Feature #6: AI Interview Prep Assistant Schemas ---

class InterviewStartRequest(BaseModel):
    """Request to start a new mock interview session."""
    target_role: str = Field("Full Stack Developer", description="Target role e.g. Backend Engineer / React Developer")
    difficulty_level: str = Field("INTERMEDIATE", description="BEGINNER | INTERMEDIATE | ADVANCED")
    interview_type: str = Field("TECHNICAL", description="TECHNICAL | SYSTEM_DESIGN | BEHAVIORAL_HR")


class InterviewQuestionResponse(BaseModel):
    """Schema for an interview question prompt."""
    question_number: int
    total_questions: int = 5
    question_text: str
    topic_focus: str
    hints: List[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class InterviewAnswerRequest(BaseModel):
    """Request with intern's answer to evaluate."""
    target_role: str
    difficulty_level: str
    question_number: int
    total_questions: int = 5
    question_text: str
    user_answer: str


class InterviewAnswerEvaluationResponse(BaseModel):
    """Evaluation of the user's answer and next question or final summary."""
    score_out_of_10: float
    is_concluded: bool = False
    strengths: List[str] = Field(default_factory=list)
    areas_to_improve: List[str] = Field(default_factory=list)
    ideal_answer_concept: str
    encouragement: str
    next_question: Optional[InterviewQuestionResponse] = None
    final_scorecard: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
