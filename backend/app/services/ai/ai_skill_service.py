import logging
from typing import Optional

from app.schemas.ai import (
    ResumeSkillGapResponse,
    SkillGapAnalyzeRequest,
    SkillGapAnalyzeResponse,
    SkillLearningResource,
)
from app.services.ai.ai_base_service import AIBaseService
from app.services.ai.ai_resume_service import AIResumeService

logger = logging.getLogger("ims_ai_skill_service")


class AISkillService:
    """AI Service for Skill Gap Analysis & Learning Roadmaps (Feature #3)."""

    ROLE_REQUIREMENTS_MAP = {
        "Full Stack Engineer (React & Python)": ["React", "FastAPI", "PostgreSQL", "Docker", "Redis", "REST APIs", "TailwindCSS", "Git"],
        "Backend API Developer (FastAPI & PostgreSQL)": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Redis", "Docker", "Kafka", "Unit Testing"],
        "Frontend UI Specialist (React & TailwindCSS)": ["React", "JavaScript", "TypeScript", "TailwindCSS", "HTML/CSS", "Redux", "Vite", "Responsive Design"],
        "Cloud & DevOps Engineer (Docker & Linux)": ["Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "PostgreSQL", "Bash Scripting", "Monitoring"],
        "AI & Data Science Trainee": ["Python", "Machine Learning", "Pandas", "NumPy", "PyTorch", "SQL", "FastAPI", "Data Visualization"],
    }

    @classmethod
    def analyze_skill_gap(cls, req: SkillGapAnalyzeRequest) -> SkillGapAnalyzeResponse:
        """
        Compares an intern's current skill repertoire against target project requirements
        and generates a prioritized learning roadmap with recommended topics and estimated hours.
        """
        prompt = f"""
Analyze the technical skill gap for candidate {req.intern_name}:

Current Skills: {', '.join(req.current_skills)}
Target Project / Role: {req.target_role_or_project}
Required Skills for Role: {', '.join(req.required_skills)}

Return STRICTLY valid JSON conforming to this schema:
{{
  "readiness_percentage": <integer between 0 and 100>,
  "critical_missing_skills": ["<missing skill 1>", "<missing skill 2>"],
  "matching_skills": ["<matching skill 1>", "<matching skill 2>"],
  "learning_roadmap": [
    {{
      "skill_name": "<skill name>",
      "priority": "HIGH" | "MEDIUM" | "LOW",
      "estimated_learning_hours": <integer e.g. 10>,
      "recommended_topics": ["<topic 1>", "<topic 2>", "<topic 3>"]
    }}
  ],
  "overall_recommendation": "<Concise 2-sentence roadmap recommendation for the manager and intern>"
}}
"""

        system_instruction = (
            "You are a Technical Curriculum Architect and Principal Engineer. Evaluate skill gaps objectively "
            "and suggest structured, actionable learning paths."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "readiness_percentage" in ai_data:
            try:
                return SkillGapAnalyzeResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI skill gap data: {e}")

        # Smart Fallback
        current_set = {s.lower().strip() for s in req.current_skills}
        required_set = {s.lower().strip() for s in req.required_skills}

        matched = [s for s in req.required_skills if s.lower().strip() in current_set]
        missing = [s for s in req.required_skills if s.lower().strip() not in current_set]

        pct = int((len(matched) / len(required_set)) * 100) if required_set else 100

        roadmap = [
            SkillLearningResource(
                skill_name=s,
                priority="HIGH" if idx == 0 else "MEDIUM",
                estimated_learning_hours=8 + (idx * 4),
                recommended_topics=[f"Core fundamentals of {s}", f"Integrating {s} with existing codebase", f"Hands-on project practice with {s}"],
            )
            for idx, s in enumerate(missing[:4])
        ]

        return SkillGapAnalyzeResponse(
            readiness_percentage=pct,
            critical_missing_skills=missing,
            matching_skills=matched,
            learning_roadmap=roadmap,
            overall_recommendation=f"Candidate is {pct}% aligned with {req.target_role_or_project}. Completing the recommended learning roadmap will prepare them for full autonomy.",
        )

    @classmethod
    def analyze_skill_gap_from_resume(
        cls,
        file_bytes: bytes,
        filename: str,
        content_type: str = "application/pdf",
        target_role: Optional[str] = None,
        intern_name: Optional[str] = None,
    ) -> ResumeSkillGapResponse:
        """
        Parses candidate resume, extracts real technical skills, and performs
        a personalized Skill Gap analysis against target role requirements.
        """
        chosen_role = target_role or "Full Stack Engineer (React & Python)"
        required_skills = cls.ROLE_REQUIREMENTS_MAP.get(
            chosen_role,
            ["React", "FastAPI", "PostgreSQL", "Docker", "Git", "REST APIs"]
        )

        # 1. Parse Resume with Gemini Vision
        parsed_resume = AIResumeService.analyze_resume(
            file_bytes=file_bytes,
            filename=filename,
            content_type=content_type,
            intern_major=chosen_role,
        )

        extracted_skills = parsed_resume.skills.technical_skills or ["Programming Fundamentals", "Problem Solving"]
        candidate_name = intern_name or parsed_resume.personal_info.full_name or "Intern Candidate"

        # 2. Analyze Skill Gap with extracted skills
        gap_req = SkillGapAnalyzeRequest(
            intern_name=candidate_name,
            current_skills=extracted_skills,
            target_role_or_project=chosen_role,
            required_skills=required_skills,
        )

        gap_analysis = cls.analyze_skill_gap(gap_req)

        return ResumeSkillGapResponse(
            candidate_name=candidate_name,
            target_role=chosen_role,
            extracted_skills=extracted_skills,
            readiness_percentage=gap_analysis.readiness_percentage,
            matched_skills=gap_analysis.matching_skills,
            critical_missing_skills=gap_analysis.critical_missing_skills,
            learning_roadmap=gap_analysis.learning_roadmap,
            resume_quality_score=parsed_resume.resume_quality.score,
            overall_recommendation=gap_analysis.overall_recommendation,
        )
