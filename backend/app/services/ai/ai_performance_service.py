import logging
from app.schemas.ai import PerformanceInsightsRequest, PerformanceInsightsResponse
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_performance_service")


class AIPerformanceService:
    """AI Service for Intern Performance Insights & Growth Evaluation (Feature #2)."""

    @classmethod
    def evaluate_performance(cls, req: PerformanceInsightsRequest) -> PerformanceInsightsResponse:
        """
        Evaluates metrics (task completion velocity, attendance rate, average progress)
        and generates an objective evaluation with actionable growth recommendations.
        """
        prompt = f"""
Evaluate this software engineering intern's performance over the last {req.timeframe_days} days:

Intern Name: {req.intern_name}
Completed Tasks: {req.completed_tasks_count}
In-Progress Tasks: {req.in_progress_tasks_count}
Attendance Rate: {req.attendance_rate}%
Average Task Progress: {req.average_task_progress}%

Return STRICTLY valid JSON conforming to this schema:
{{
  "performance_rating": "EXCELLENT" | "GOOD" | "AVERAGE" | "NEEDS_ATTENTION",
  "performance_score": <float between 0.0 and 100.0>,
  "velocity_assessment": "<Brief 1-sentence evaluation of task completion velocity>",
  "strengths": ["<Strength 1>", "<Strength 2>"],
  "areas_for_growth": ["<Area 1>", "<Area 2>"],
  "manager_action_items": ["<Action 1 for manager to support intern>", "<Action 2>"],
  "personalized_feedback": "<2-sentence encouraging constructive feedback directly for the intern>"
}}
"""

        system_instruction = (
            "You are a compassionate yet rigorous Engineering Mentor and Director of Internships. "
            "Provide quantitative insights, identifying both key strengths and growth opportunities."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "performance_rating" in ai_data:
            try:
                return PerformanceInsightsResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI performance insights: {e}")

        # Smart Fallback
        score = min(100.0, max(20.0, (req.attendance_rate * 0.4) + (req.average_task_progress * 0.4) + (req.completed_tasks_count * 5.0)))
        rating = "EXCELLENT" if score >= 85 else "GOOD" if score >= 70 else "AVERAGE" if score >= 50 else "NEEDS_ATTENTION"

        return PerformanceInsightsResponse(
            performance_rating=rating,
            performance_score=round(score, 1),
            velocity_assessment=f"Completed {req.completed_tasks_count} tasks with {req.average_task_progress}% average completion.",
            strengths=["Consistent attendance and check-in regularity", "Steady task progression"],
            areas_for_growth=["Increase technical complexity of chosen tasks", "Enhance documentation quality"],
            manager_action_items=["Schedule 1-on-1 sprint review", "Assign higher-impact architecture subtask"],
            personalized_feedback=f"Great dedication {req.intern_name}! Continue maintaining this momentum while expanding your technical scope.",
        )
