import logging
from typing import Optional

from app.schemas.ai import TaskDifficultyPredictRequest, TaskDifficultyResponse
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_task_service")


class AITaskService:
    """AI Service for Task Difficulty & Workload Prediction (Feature #1)."""

    @classmethod
    def predict_difficulty(cls, req: TaskDifficultyPredictRequest) -> TaskDifficultyResponse:
        """
        Analyzes task title and requirements using Gemini AI to predict complexity and estimated hours.
        """
        prompt = f"""
Analyze this software engineering task and provide an accurate complexity assessment:

Task Title: {req.title}
Task Description: {req.description or 'No specific details provided'}
Technology Stack: {req.technology or 'Full Stack / Web Development'}

Respond strictly in valid JSON matching this schema:
{{
  "complexity": "EASY" | "MEDIUM" | "HARD" | "EXPERT",
  "estimated_hours": <integer between 2 and 80>,
  "confidence_score": <float between 0.70 and 0.99>,
  "reasoning": "<clear 1-2 sentence explanation of the technical effort required>",
  "suggested_skills": ["<skill1>", "<skill2>", "<skill3>"],
  "subtasks_breakdown": ["<step 1>", "<step 2>", "<step 3>"]
}}
"""

        system_instruction = (
            "You are a Senior Technical Project Manager. Evaluate engineering task complexity realistically "
            "for undergraduate and early-career interns. Provide concise, constructive breakdowns."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "complexity" in ai_data:
            try:
                return TaskDifficultyResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Failed to validate AI response: {e}")

        # --- Rule-Based Smart Heuristic Fallback ---
        return cls._fallback_predict(req)

    @classmethod
    def _fallback_predict(cls, req: TaskDifficultyPredictRequest) -> TaskDifficultyResponse:
        """Deterministic rule-based fallback when offline or without API key."""
        text = f"{req.title} {req.description or ''}".lower()

        if any(w in text for w in ["ai", "machine learning", "neural", "deep learning", "architecture", "microservices", "kubernetes"]):
            complexity = "HARD"
            hours = 24
            skills = ["Python", "Machine Learning", "System Architecture"]
        elif any(w in text for w in ["jwt", "auth", "payment", "stripe", "database migration", "websocket", "docker"]):
            complexity = "MEDIUM"
            hours = 12
            skills = ["Backend API", "Authentication", "PostgreSQL"]
        elif any(w in text for w in ["css", "ui", "button", "typo", "readme", "color", "header", "navbar"]):
            complexity = "EASY"
            hours = 4
            skills = ["HTML/CSS", "React UI", "TailwindCSS"]
        else:
            complexity = "MEDIUM"
            hours = 8
            skills = ["Full Stack", "Problem Solving"]

        return TaskDifficultyResponse(
            complexity=complexity,
            estimated_hours=hours,
            confidence_score=0.85,
            reasoning=f"Estimated based on keyword analysis for '{req.title}'.",
            suggested_skills=skills,
            subtasks_breakdown=["Requirement Analysis", "Implementation", "Testing & Verification"],
        )
