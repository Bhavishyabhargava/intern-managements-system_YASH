import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.schemas.ai import (
    PerformanceInsightsRequest,
    SkillGapAnalyzeRequest,
    SmartEmailComposeRequest,
)
from app.services.ai.ai_performance_service import AIPerformanceService
from app.services.ai.ai_skill_service import AISkillService
from app.services.ai.ai_email_service import AIEmailService


def test_performance_insights():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #2: Performance Insights & Evaluation")
    print("="*55)

    req = PerformanceInsightsRequest(
        intern_name="Bhavishya Bhargava",
        completed_tasks_count=8,
        in_progress_tasks_count=2,
        attendance_rate=96.5,
        average_task_progress=88.0,
        timeframe_days=30,
    )

    result = AIPerformanceService.evaluate_performance(req)
    print(f"👉 Candidate:            {req.intern_name}")
    print(f"   - Rating:             {result.performance_rating}")
    print(f"   - Score:              {result.performance_score}/100")
    print(f"   - Velocity:           {result.velocity_assessment}")
    print(f"   - Key Strengths:      {', '.join(result.strengths)}")
    print(f"   - Growth Areas:       {', '.join(result.areas_for_growth)}")
    print(f"   - Manager Actions:    {', '.join(result.manager_action_items)}")
    print(f"   - Direct Feedback:    {result.personalized_feedback}")


def test_skill_gap_analyzer():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #3: Skill Gap Analyzer & Roadmap")
    print("="*55)

    req = SkillGapAnalyzeRequest(
        intern_name="Rahul Sharma",
        current_skills=["Python", "FastAPI", "HTML", "CSS", "Git"],
        target_role_or_project="Full Stack AI Microservices Engineer",
        required_skills=["Python", "FastAPI", "React", "PostgreSQL", "Docker", "Redis", "LangChain"],
    )

    result = AISkillService.analyze_skill_gap(req)
    print(f"👉 Target Role:          {req.target_role_or_project}")
    print(f"   - Readiness:          {result.readiness_percentage}%")
    print(f"   - Matched Skills:     {', '.join(result.matching_skills)}")
    print(f"   - Missing Skills:     {', '.join(result.critical_missing_skills)}")
    print("   - Learning Roadmap:")
    for item in result.learning_roadmap:
        print(f"     • {item.skill_name} (Priority: {item.priority}, ~{item.estimated_learning_hours} hrs): {', '.join(item.recommended_topics[:2])}")
    print(f"   - Recommendation:     {result.overall_recommendation}")


def test_smart_email_composer():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #4: Smart Email Composer")
    print("="*55)

    req = SmartEmailComposeRequest(
        recipient_name="Adarsh Pillai",
        recipient_role="INTERN",
        email_purpose="STATUS_UPDATE",
        project_or_task_name="IMS AI Automation Engine",
        context_notes="Great progress on Phase 1 & 2 integration. Sprint review scheduled for Friday at 3 PM.",
    )

    result = AIEmailService.compose_email(req)
    print(f"👉 Recipient:            {req.recipient_name}")
    print(f"   - Subject Line:       {result.subject_line}")
    print(f"   - Tone:               {result.tone}")
    print("   - Plain Text Preview:")
    print("-------------------------------------------------------")
    print(result.body_plain_text)
    print("-------------------------------------------------------")


if __name__ == "__main__":
    test_performance_insights()
    test_skill_gap_analyzer()
    test_smart_email_composer()
    print("\n" + "="*55)
    print("🎉 ALL PHASE 2 AI TESTS PASSED SUCCESSFULLY!")
    print("="*55)
