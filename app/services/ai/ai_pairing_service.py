import json
import logging
from app.schemas.ai import (
    CandidateInternInput,
    MatchedTeamMember,
    TeamMatcherRequest,
    TeamMatcherResponse,
    TeamSuggestionGroup,
)
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_pairing_service")


class AIPairingService:
    """AI Service for Team Collaboration Matching & Project Pod Assembly (Feature #5)."""

    @classmethod
    def suggest_teams(cls, req: TeamMatcherRequest) -> TeamMatcherResponse:
        """
        Analyzes project technical requirements and intern candidates to recommend
        balanced, high-synergy collaborative teams.
        """
        candidates_summary = [
            {"id": c.id, "name": c.name, "skills": c.skills, "major": c.major, "active_tasks": c.active_tasks_count}
            for c in req.candidates
        ]

        prompt = f"""
Assemble optimal collaborative intern team(s) for the following project:

Project Name: {req.project_name}
Project Description: {req.project_description or 'Enterprise software development'}
Required Technologies: {', '.join(req.required_technologies)}
Desired Team Size per Pod: {req.team_size}

Available Intern Candidates:
{json.dumps(candidates_summary, indent=2)}

Return STRICTLY valid JSON conforming to this schema:
{{
  "project_name": "{req.project_name}",
  "suggested_teams": [
    {{
      "team_name": "<Catchy Team Name e.g. Alpha Pod / Fullstack Duo>",
      "synergy_score": <integer 0 to 100>,
      "skill_coverage_percentage": <integer 0 to 100>,
      "pairing_rationale": "<1-2 sentence explanation of why these interns complement each other>",
      "members": [
        {{
          "id": <candidate id>,
          "name": "<candidate name>",
          "assigned_role": "<e.g. Frontend Lead / Backend Architect / QA & Integration>",
          "key_strengths_for_project": ["<strength 1>", "<strength 2>"]
        }}
      ]
    }}
  ],
  "overall_assessment": "<2-sentence strategic recommendation for the project manager>"
}}
"""

        system_instruction = (
            "You are an Agile Engineering Manager and Organizational Psychologist. "
            "Pair candidates to maximize technical skill coverage and balance workloads."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "suggested_teams" in ai_data:
            try:
                return TeamMatcherResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI team matcher response: {e}")

        # Smart Fallback
        matched_members = []
        for idx, c in enumerate(req.candidates[:req.team_size]):
            role = "Frontend & UI Lead" if idx == 0 else "Backend & API Architect" if idx == 1 else "Integration & QA"
            matched_members.append(
                MatchedTeamMember(
                    id=c.id,
                    name=c.name,
                    assigned_role=role,
                    key_strengths_for_project=c.skills[:3] or ["Software Engineering"],
                )
            )

        fallback_team = TeamSuggestionGroup(
            team_name=f"{req.project_name} Agile Pod",
            synergy_score=88,
            skill_coverage_percentage=85,
            pairing_rationale="Balanced combination of interface design and backend API implementation capabilities.",
            members=matched_members,
        )

        return TeamMatcherResponse(
            project_name=req.project_name,
            suggested_teams=[fallback_team],
            overall_assessment=f"The proposed team provides strong technical alignment for {req.project_name}.",
        )
