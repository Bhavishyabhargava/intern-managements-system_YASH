import logging
from typing import Optional

from app.schemas.ai import (
    InterviewAnswerEvaluationResponse,
    InterviewAnswerRequest,
    InterviewQuestionResponse,
    InterviewStartRequest,
)
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_interview_service")


class AIInterviewService:
    """AI Service for Interactive Mock Technical & Behavioral Interviews (Feature #6)."""

    @classmethod
    def start_interview(cls, req: InterviewStartRequest) -> InterviewQuestionResponse:
        """
        Starts a mock interview and generates Question #1 customized for the target role.
        """
        prompt = f"""
Generate the first interview question for a candidate:
Target Role: {req.target_role}
Difficulty: {req.difficulty_level}
Interview Type: {req.interview_type}

Return STRICTLY valid JSON conforming to this schema:
{{
  "question_number": 1,
  "total_questions": 5,
  "question_text": "<Clear, realistic interview question>",
  "topic_focus": "<e.g. Database Indexing / React State Management / REST API Idempotency>",
  "hints": ["<Hint 1>", "<Hint 2>"]
}}
"""

        system_instruction = (
            "You are a Staff Software Engineer and Technical Interviewer at a top tier technology company. "
            "Ask practical, thought-provoking questions tailored to software engineering interns."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "question_text" in ai_data:
            try:
                return InterviewQuestionResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI interview start: {e}")

        # Smart Fallback
        return InterviewQuestionResponse(
            question_number=1,
            total_questions=5,
            question_text=f"How would you design and structure a clean RESTful API endpoint in {req.target_role}, ensuring proper error handling and authentication?",
            topic_focus="API Design & Error Handling",
            hints=["Mention HTTP status codes", "Discuss middleware authentication with JWT"],
        )

    @classmethod
    def evaluate_answer(cls, req: InterviewAnswerRequest) -> InterviewAnswerEvaluationResponse:
        """
        Evaluates the candidate's answer, provides scoring and feedback,
        and generates either the next question or final scorecard.
        """
        is_last = req.question_number >= req.total_questions
        next_q_num = req.question_number + 1

        prompt = f"""
Evaluate this candidate's interview answer:

Target Role: {req.target_role}
Difficulty: {req.difficulty_level}
Question ({req.question_number} of {req.total_questions}): {req.question_text}
Candidate's Answer: {req.user_answer}

Is this the final question of the session? {is_last}

Return STRICTLY valid JSON conforming to this schema:
{{
  "score_out_of_10": <float between 1.0 and 10.0>,
  "is_concluded": {str(is_last).lower()},
  "strengths": ["<Strength 1>", "<Strength 2>"],
  "areas_to_improve": ["<Improvement 1>", "<Improvement 2>"],
  "ideal_answer_concept": "<Concise 2-sentence summary of the key technical concept expected>",
  "encouragement": "<1-sentence positive feedback>",
  "next_question": { "null" if is_last else f"""{{
    "question_number": {next_q_num},
    "total_questions": {req.total_questions},
    "question_text": "<Next engaging follow-up or new topic question for {req.target_role}>",
    "topic_focus": "<Topic name>",
    "hints": ["<Hint 1>"]
  }}""" },
  "final_scorecard": { '"<Overall executive assessment & hiring recommendation summary>"' if is_last else 'null' }
}}
"""

        system_instruction = (
            "You are an encouraging and insightful Technical Interview Mentor. "
            "Give honest scores with actionable advice to help interns ace real-world technical interviews."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "score_out_of_10" in ai_data:
            try:
                return InterviewAnswerEvaluationResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI interview evaluation: {e}")

        # Smart Fallback
        score = 8.0 if len(req.user_answer.split()) > 20 else 6.5
        next_q = None
        if not is_last:
            next_q = InterviewQuestionResponse(
                question_number=next_q_num,
                total_questions=req.total_questions,
                question_text=f"Explain how you would handle asynchronous operations and database query optimization in {req.target_role}.",
                topic_focus="Async Execution & DB Optimization",
                hints=["Mention connection pooling and indexing"],
            )

        final_card = f"Candidate completed all {req.total_questions} questions for {req.target_role} with strong foundational knowledge and clear technical communication." if is_last else None

        return InterviewAnswerEvaluationResponse(
            score_out_of_10=score,
            is_concluded=is_last,
            strengths=["Clear articulated thought process", "Relevant technical vocabulary"],
            areas_to_improve=["Include more real-world edge cases in your explanations"],
            ideal_answer_concept="A complete answer clearly explains the underlying mechanism, trade-offs, and practical failure recovery.",
            encouragement="Well done! You demonstrated solid understanding.",
            next_question=next_q,
            final_scorecard=final_card,
        )
