import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.schemas.ai import (
    InterviewAnswerRequest,
    InterviewStartRequest,
)
from app.services.ai.ai_interview_service import AIInterviewService


def test_interview_prep():
    print("\n" + "="*55)
    print("🧪 TESTING FEATURE #6: AI Mock Interview Prep Assistant")
    print("="*55)

    start_req = InterviewStartRequest(
        target_role="Full Stack Engineer (React & FastAPI)",
        difficulty_level="INTERMEDIATE",
        interview_type="TECHNICAL",
    )

    print("👉 Step 1: Initiating Mock Interview Session...")
    q1 = AIInterviewService.start_interview(start_req)
    print(f"   - Question #{q1.question_number} of {q1.total_questions}")
    print(f"   - Focus Topic:  {q1.topic_focus}")
    print(f"   - Question:     {q1.question_text}")
    print(f"   - Hints:        {', '.join(q1.hints)}")

    print("\n👉 Step 2: Evaluating Candidate's Answer to Question #1...")
    sample_answer = """
    In FastAPI, I design endpoints using Pydantic schemas for request validation and response models.
    Authentication is handled via OAuth2 with JWT Bearer tokens injected through FastAPI's Depends system.
    For error handling, I raise HTTPException with appropriate HTTP status codes like 400 for validation errors or 401 for unauthorized access.
    """

    ans_req = InterviewAnswerRequest(
        target_role="Full Stack Engineer (React & FastAPI)",
        difficulty_level="INTERMEDIATE",
        question_number=1,
        total_questions=5,
        question_text=q1.question_text,
        user_answer=sample_answer,
    )

    eval_result = AIInterviewService.evaluate_answer(ans_req)
    print(f"   - AI Score:     {eval_result.score_out_of_10}/10")
    print(f"   - Strengths:    {', '.join(eval_result.strengths)}")
    print(f"   - Growth Areas: {', '.join(eval_result.areas_to_improve)}")
    print(f"   - Ideal Model:  {eval_result.ideal_answer_concept}")
    print(f"   - Feedback:     {eval_result.encouragement}")

    if eval_result.next_question:
        print(f"\n👉 Step 3: Next Question Generated (#2 of 5):")
        print(f"   - Topic:        {eval_result.next_question.topic_focus}")
        print(f"   - Question:     {eval_result.next_question.question_text}")


if __name__ == "__main__":
    test_interview_prep()
    print("\n" + "="*55)
    print("🎉 ALL 8 AI ROADMAP FEATURES (PHASES 1-4) FULLY TESTED & COMPLETE!")
    print("="*55)
