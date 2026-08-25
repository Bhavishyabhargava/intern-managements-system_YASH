import json
import logging
from app.schemas.ai import (
    InternWorkloadItem,
    WorkloadForecastRequest,
    WorkloadForecastResponse,
)
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_workload_service")


class AIWorkloadService:
    """AI Service for Workload Forecasting, Capacity Analysis & Burnout Prevention (Feature #7)."""

    @classmethod
    def forecast_workload(cls, req: WorkloadForecastRequest) -> WorkloadForecastResponse:
        """
        Calculates sprint capacity utilization per intern, flags burnout risks,
        and provides intelligent workload rebalancing recommendations.
        """
        interns_data = [
            {"id": i.id, "name": i.name, "active_tasks": i.active_tasks_count, "skills": i.skills}
            for i in req.interns
        ]

        prompt = f"""
Analyze the engineering workload distribution for Manager {req.manager_name}'s team over the next {req.timeframe_weeks} weeks:

Team Interns & Current Active Tasks:
{json.dumps(interns_data, indent=2)}

Standard Capacity: 40 hours/week per intern ({req.timeframe_weeks * 40} total hours in timeframe).

Return STRICTLY valid JSON conforming to this schema:
{{
  "overall_team_health": "OPTIMAL" | "BALANCED" | "OVERLOADED" | "AT_RISK",
  "average_utilization_pct": <integer 0 to 100>,
  "intern_workloads": [
    {{
      "intern_id": <id>,
      "intern_name": "<name>",
      "assigned_tasks_count": <active_tasks>,
      "total_estimated_hours": <estimated hours across tasks>,
      "capacity_utilization_pct": <percentage 0 to 150>,
      "burnout_risk": "LOW" | "MODERATE" | "HIGH" | "CRITICAL",
      "suggested_action": "<Actionable recommendation e.g. Delegate 1 task / Assign stretch project>"
    }}
  ],
  "rebalancing_recommendations": [
    "<Specific recommendation 1>",
    "<Specific recommendation 2>"
  ],
  "summary": "<2-sentence executive summary of sprint capacity health>"
}}
"""

        system_instruction = (
            "You are a Capacity Planning and Agile Scrum Master. Identify uneven workload spikes early "
            "and suggest optimal task delegation to prevent burnout while meeting sprint milestones."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "intern_workloads" in ai_data:
            try:
                return WorkloadForecastResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI workload response: {e}")

        # Smart Fallback
        items = []
        total_util = 0
        for i in req.interns:
            tasks_cnt = max(1, i.active_tasks_count)
            est_hours = tasks_cnt * 10
            util_pct = min(120, int((est_hours / (req.timeframe_weeks * 40)) * 100))
            total_util += util_pct
            risk = "CRITICAL" if util_pct > 100 else "HIGH" if util_pct > 80 else "MODERATE" if util_pct > 50 else "LOW"
            action = "Reassign pending task to balance capacity" if risk in ["HIGH", "CRITICAL"] else "Capacity available for new tasks"

            items.append(
                InternWorkloadItem(
                    intern_id=i.id,
                    intern_name=i.name,
                    assigned_tasks_count=tasks_cnt,
                    total_estimated_hours=est_hours,
                    capacity_utilization_pct=util_pct,
                    burnout_risk=risk,
                    suggested_action=action,
                )
            )

        avg_u = int(total_util / len(req.interns)) if req.interns else 70
        health = "BALANCED" if avg_u < 85 else "OVERLOADED"

        return WorkloadForecastResponse(
            overall_team_health=health,
            average_utilization_pct=avg_u,
            intern_workloads=items,
            rebalancing_recommendations=[
                "Redistribute high-complexity tasks among available team members.",
                "Set clear sprint milestones to maintain steady velocity.",
            ],
            summary=f"Team is operating at {avg_u}% capacity. Current distribution is sustainable with minor delegation adjustments.",
        )
