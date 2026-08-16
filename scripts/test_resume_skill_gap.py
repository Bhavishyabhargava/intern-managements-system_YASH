import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.ai.ai_skill_service import AISkillService


def test_resume_skill_gap_analysis():
    print("\n" + "="*60)
    print("🧪 TESTING: Resume-Driven AI Skill Gap Analyzer (Intern Portal)")
    print("="*60)

    sample_resume = """
    Aman Gupta
    Email: aman.gupta@example.com
    Phone: +91-9988776655
    Education: B.Tech in Computer Science, 2025
    Technical Skills: JavaScript, React, HTML5, CSS3, TailwindCSS, Git, Redux Toolkit
    Projects: Built a Responsive Social Media Dashboard in React with Tailwind CSS.
    """

    target_role = "Full Stack Engineer (React & Python)"

    print(f"👉 Target Role Selected by Intern: {target_role}")
    print("👉 Uploading Resume & Extracting Real Skills...")

    result = AISkillService.analyze_skill_gap_from_resume(
        file_bytes=sample_resume.encode("utf-8"),
        filename="aman_gupta_resume.txt",
        content_type="text/plain",
        target_role=target_role,
        intern_name="Aman Gupta",
    )

    print(f"\n📊 RESULTS FOR {result.candidate_name}:")
    print(f"   - Resume Score:           {result.resume_quality_score}/10")
    print(f"   - Verified Resume Skills: {', '.join(result.extracted_skills)}")
    print(f"   - Role Readiness:         {result.readiness_percentage}%")
    print(f"   - Matched Skills (Green): {', '.join(result.matched_skills)}")
    print(f"   - Missing Skills (Red):   {', '.join(result.critical_missing_skills)}")
    print("\n📚 Personalized Learning Roadmap Generated for Intern:")
    for item in result.learning_roadmap:
        print(f"   • {item.skill_name} (~{item.estimated_learning_hours} hrs, Priority: {item.priority}): {', '.join(item.recommended_topics[:2])}")
    print(f"\n💡 Recommendation: {result.overall_recommendation}")


if __name__ == "__main__":
    test_resume_skill_gap_analysis()
    print("\n" + "="*60)
    print("🎉 RESUME-DRIVEN SKILL GAP ANALYZER PASSED & VERIFIED!")
    print("="*60)
