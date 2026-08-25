import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.schemas.ai import (
    CandidateInternInput,
    TeamMatcherRequest,
    WorkloadForecastRequest,
)
from app.services.ai.ai_pairing_service import AIPairingService
from app.services.ai.ai_workload_service import AIWorkloadService


def test_team_matcher():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #5: Team Collaboration Matcher")
    print("="*55)

    candidates = [
        CandidateInternInput(id=1, name="Bhavishya Bhargava", skills=["Python", "FastAPI", "PostgreSQL", "AI Models"], major="Computer Science", active_tasks_count=1),
        CandidateInternInput(id=2, name="Rahul Sharma", skills=["React", "TailwindCSS", "JavaScript", "UI Design"], major="Information Technology", active_tasks_count=2),
        CandidateInternInput(id=3, name="Adarsh Pillai", skills=["Docker", "Linux", "CI/CD", "Redis", "Python"], major="Computer Science", active_tasks_count=1),
    ]

    req = TeamMatcherRequest(
        project_name="YASH AI Analytics Microservice",
        project_description="Building a scalable telemetry and predictive analytics dashboard",
        required_technologies=["React", "FastAPI", "PostgreSQL", "Redis"],
        team_size=2,
        candidates=candidates,
    )

    result = AIPairingService.suggest_teams(req)
    print(f"👉 Project:              {result.project_name}")
    print(f"   - Assessment:         {result.overall_assessment}")
    for t in result.suggested_teams:
        print(f"\n   🌟 Suggested Team:    {t.team_name}")
        print(f"      • Synergy Score:   {t.synergy_score}%")
        print(f"      • Rationale:       {t.pairing_rationale}")
        print("      • Members:")
        for m in t.members:
            print(f"        - {m.name} -> {m.assigned_role} (Key Skills: {', '.join(m.key_strengths_for_project)})")


def test_workload_forecast():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #7: Workload Predictor & Burnout Risk")
    print("="*55)

    interns = [
        CandidateInternInput(id=1, name="Bhavishya Bhargava", active_tasks_count=4, skills=["FastAPI", "PostgreSQL"]),
        CandidateInternInput(id=2, name="Rahul Sharma", active_tasks_count=2, skills=["React", "CSS"]),
        CandidateInternInput(id=3, name="Adarsh Pillai", active_tasks_count=1, skills=["Docker", "DevOps"]),
    ]

    req = WorkloadForecastRequest(
        manager_name="Arun Lal Sir",
        timeframe_weeks=2,
        interns=interns,
    )

    result = AIWorkloadService.forecast_workload(req)
    print(f"👉 Overall Team Health:  {result.overall_team_health}")
    print(f"   - Avg Utilization:    {result.average_utilization_pct}%")
    print(f"   - Capacity Summary:   {result.summary}")
    print("\n   📊 Individual Workload Breakdown:")
    for item in result.intern_workloads:
        print(f"      • {item.intern_name}: {item.assigned_tasks_count} tasks (~{item.total_estimated_hours} hrs) -> {item.capacity_utilization_pct}% Capacity [{item.burnout_risk} RISK]")
        print(f"        Action: {item.suggested_action}")

    print("\n   💡 Rebalancing Insights:")
    for rec in result.rebalancing_recommendations:
        print(f"      • {rec}")


if __name__ == "__main__":
    test_team_matcher()
    test_workload_forecast()
    print("\n" + "="*55)
    print("🎉 ALL PHASE 3 AI TESTS PASSED SUCCESSFULLY!")
    print("="*55)
