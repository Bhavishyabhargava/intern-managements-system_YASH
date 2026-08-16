import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.schemas.ai import TaskDifficultyPredictRequest, ResumeSkillMatchRequest
from app.services.ai.ai_task_service import AITaskService
from app.services.ai.ai_resume_service import AIResumeService

def test_task_difficulty():
    print("\n" + "="*50)
    print("🧪 TESTING FEATURE #1: Task Difficulty Predictor")
    print("="*50)

    sample_tasks = [
        TaskDifficultyPredictRequest(
            title="Design a responsive modern Navbar and Footer in React",
            description="Create clean UI components using Tailwind CSS with mobile drawer menu",
            technology="React, TailwindCSS"
        ),
        TaskDifficultyPredictRequest(
            title="Implement Distributed Lock and Real-time WebSocket Messaging with Redis & Celery",
            description="High throughput queue architecture handling async background tasks and WebSocket broadcasts",
            technology="FastAPI, Redis, Celery, PostgreSQL"
        ),
    ]

    for t in sample_tasks:
        print(f"\n👉 Task: {t.title}")
        result = AITaskService.predict_difficulty(t)
        print(f"   - Complexity:       {result.complexity}")
        print(f"   - Estimated Hours:  {result.estimated_hours} hrs")
        print(f"   - Confidence Score: {result.confidence_score}")
        print(f"   - Reasoning:        {result.reasoning}")
        print(f"   - Suggested Skills: {', '.join(result.suggested_skills)}")
        print(f"   - Subtasks:         {', '.join(result.subtasks_breakdown)}")

def test_resume_analyzer():
    print("\n" + "="*50)
    print("🧪 TESTING FEATURE #8: Resume Analyzer & Skill Matcher")
    print("="*50)

    # Synthetic sample resume bytes for testing
    sample_text = """
    Rohan Verma
    Email: rohan.verma@example.com
    Phone: +91-9876543210
    Education: B.Tech in Computer Science and Engineering, IIT Indore (2022-2026) - CGPA: 8.9
    Technical Skills: Python, FastAPI, PostgreSQL, React, Docker, Git, REST APIs
    Projects: Built an E-Commerce Backend with JWT authentication and Stripe payment gateway.
    Certifications: AWS Certified Cloud Practitioner
    """

    print("👉 Testing Resume Extraction:")
    result = AIResumeService.analyze_resume(
        file_bytes=sample_text.encode("utf-8"),
        filename="rohan_verma_resume.txt",
        content_type="text/plain",
        intern_major="Computer Science",
    )

    print(f"   - Name:             {result.personal_info.full_name}")
    print(f"   - Email:            {result.personal_info.email}")
    print(f"   - College:          {result.education.college}")
    print(f"   - Major:            {result.education.major}")
    print(f"   - Technical Skills: {', '.join(result.skills.technical_skills)}")
    print(f"   - Quality Score:    {result.resume_quality.score}/10")
    print(f"   - Summary:          {result.resume_quality.summary}")

    print("\n👉 Testing Skill Matcher with Project Requirements:")
    match_req = ResumeSkillMatchRequest(
        resume_skills=result.skills.technical_skills,
        project_requirements=["Python", "FastAPI", "PostgreSQL", "Kubernetes", "Redis"]
    )
    match_result = AIResumeService.match_skills(match_req)
    print(f"   - Match Percentage: {match_result.match_percentage}%")
    print(f"   - Matched Skills:   {', '.join(match_result.matched_skills)}")
    print(f"   - Missing Skills:   {', '.join(match_result.missing_skills)}")
    print(f"   - Recommendation:   {match_result.recommendation}")

if __name__ == "__main__":
    test_task_difficulty()
    test_resume_analyzer()
    print("\n" + "="*50)
    print("🎉 ALL PHASE 1 AI TESTS PASSED SUCCESSFULLY!")
    print("="*50)
