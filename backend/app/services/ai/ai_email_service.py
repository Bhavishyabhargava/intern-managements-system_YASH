import logging
from app.schemas.ai import SmartEmailComposeRequest, SmartEmailComposeResponse
from app.services.ai.ai_base_service import AIBaseService

logger = logging.getLogger("ims_ai_email_service")


class AIEmailService:
    """AI Service for Contextual Enterprise Email Composition (Feature #4)."""

    @classmethod
    def compose_email(cls, req: SmartEmailComposeRequest) -> SmartEmailComposeResponse:
        """
        Drafts comprehensive, highly professional, enterprise-grade HTML and plain-text corporate emails.
        """
        sender_title = "Engineering Management Team"
        company_name = "YASH Technologies"
        project_ref = req.project_or_task_name or "Internship Engineering Program"

        prompt = f"""
Write a comprehensive, professional, enterprise-grade business email.
Do NOT write short 2-3 line summaries. Write a well-structured corporate email with formal greetings, multi-paragraph context, bulleted action items/expectations, timeline references, and an executive sign-off.

--- Email Metadata ---
Recipient Name: {req.recipient_name}
Recipient Role: {req.recipient_role}
Email Purpose: {req.email_purpose} (e.g. STATUS_UPDATE, ONBOARDING_WELCOME, APPRECIATION, TASK_ASSIGNMENT, WARNING_NOTICE)
Project / Sprint Name: {project_ref}
Context / Specific Points: {req.context_notes or 'Standard sprint deliverables and enterprise milestones'}
Organization: {company_name}

--- Content Structure Required ---
1. Subject Line: High-impact, professional subject with clear bracketed context e.g., '[{company_name} | {project_ref}] Sprint Update & Deliverables'
2. Salutation: Formal and polite greeting.
3. Opening Paragraph: Clear statement of purpose and appreciation/context.
4. Main Body: In-depth discussion of key deliverables, milestones, observations, or feedback.
5. Action Items & Next Steps: Clear, bulleted list with expectations, deadlines, or support resources.
6. Closing & Support: Encouragement, contact availability, and formal sign-off.

Return STRICTLY valid JSON conforming to this schema:
{{
  "subject_line": "<Compelling, corporate subject line>",
  "body_html": "<Clean styled HTML body with <p>, <ul>, <li>, <strong> tags for professional email formatting>",
  "body_plain_text": "<Full multi-paragraph plain text version formatted with standard linebreaks>",
  "tone": "EXECUTIVE_PROFESSIONAL",
  "suggested_action": "<1-sentence recommended next step for sender or recipient>"
}}
"""

        system_instruction = (
            "You are a Senior Director of Engineering and Corporate Communications Executive at a global IT consulting firm. "
            "Write thorough, articulate, polite, and comprehensive business emails that reflect top-tier enterprise standards."
        )

        ai_data = AIBaseService.generate_json_response(
            prompt=prompt,
            system_instruction=system_instruction,
        )

        if ai_data and "subject_line" in ai_data and len(ai_data.get("body_plain_text", "")) > 100:
            try:
                return SmartEmailComposeResponse.model_validate(ai_data)
            except Exception as e:
                logger.error(f"Error parsing AI email response: {e}")

        # Comprehensive Purpose-Specific Enterprise Fallbacks
        return cls._generate_rich_fallback(req, company_name, project_ref, sender_title)

    @classmethod
    def _generate_rich_fallback(
        cls,
        req: SmartEmailComposeRequest,
        company_name: str,
        project_ref: str,
        sender_title: str,
    ) -> SmartEmailComposeResponse:
        """Generates multi-paragraph, professional enterprise email fallbacks tailored to each purpose."""
        purpose = req.email_purpose.upper()
        notes = req.context_notes or "Please review the upcoming milestones and assigned deliverables."

        if purpose == "ONBOARDING_WELCOME":
            subject = f"[{company_name}] Welcome to the Engineering Team – Onboarding & First Steps"
            body_plain = f"""Dear {req.recipient_name},

On behalf of the entire engineering leadership at {company_name}, I am pleased to officially welcome you to our team for the {project_ref}. We are thrilled to have you join us and look forward to the valuable contributions and fresh perspective you will bring.

To help you get acclimated quickly, your onboarding itinerary and environment setup instructions have been provisioned in the IMS platform. During your initial weeks, you will work closely with your mentor and team leads to familiarize yourself with our coding standards, architectural guidelines, and sprint cadence.

Key Action Items for Your First Week:
• Complete your IMS profile setup and verify your repository credentials.
• Review the technical documentation and repository guidelines for {project_ref}.
• Schedule your introductory 1-on-1 connect with your supervising manager.
• Attend the morning daily standup at 10:00 AM IST.

Specific Notes: {notes}

If you have any questions or require assistance during your ramp-up period, please do not hesitate to reach out to your team lead or the HR coordinator. Once again, welcome aboard, and we wish you a rewarding and successful journey with {company_name}.

Warm regards,

{sender_title}
{company_name} | Engineering Excellence"""

            body_html = f"""<p>Dear {req.recipient_name},</p>
<p>On behalf of the entire engineering leadership at <strong>{company_name}</strong>, I am pleased to officially welcome you to our team for the <strong>{project_ref}</strong>. We are thrilled to have you join us and look forward to the valuable contributions and fresh perspective you will bring.</p>
<p>To help you get acclimated quickly, your onboarding itinerary and environment setup instructions have been provisioned in the IMS platform. During your initial weeks, you will work closely with your mentor and team leads to familiarize yourself with our coding standards, architectural guidelines, and sprint cadence.</p>
<p><strong>Key Action Items for Your First Week:</strong></p>
<ul>
  <li>Complete your IMS profile setup and verify your repository credentials.</li>
  <li>Review the technical documentation and architecture guidelines for <strong>{project_ref}</strong>.</li>
  <li>Schedule your introductory 1-on-1 connect with your supervising manager.</li>
  <li>Attend the morning daily standup at 10:00 AM IST.</li>
</ul>
<p><em>Specific Notes:</em> {notes}</p>
<p>If you have any questions or require assistance during your ramp-up period, please do not hesitate to reach out to your team lead or the HR coordinator. Once again, welcome aboard, and we wish you a rewarding and successful journey with {company_name}.</p>
<p>Warm regards,<br/><strong>{sender_title}</strong><br/>{company_name} | Engineering Excellence</p>"""

        elif purpose == "APPRECIATION":
            subject = f"[{company_name} | {project_ref}] Recognition of Exceptional Performance & Dedication"
            body_plain = f"""Dear {req.recipient_name},

I am writing to personally commend you on your outstanding dedication, velocity, and high quality of engineering work on {project_ref}. Your consistent delivery and proactive problem-solving have been noticeable assets to the entire squad.

Your attention to detail, adherence to best practices, and collaborative mindset have directly contributed to our recent sprint milestones. It is inspiring to see interns take ownership of complex challenges with such professionalism.

Key Highlights of Your Contribution:
• Timely execution of assigned tasks with high code quality and test coverage.
• Proactive communication during standups and constructive peer collaboration.
• Strong technical growth and initiative demonstrated throughout {project_ref}.

Specific Notes: {notes}

Thank you for your hard work and commitment. Please keep up this great momentum as we advance into the next phase of our deliverables.

Best regards,

{sender_title}
{company_name}"""

            body_html = f"""<p>Dear {req.recipient_name},</p>
<p>I am writing to personally commend you on your outstanding dedication, velocity, and high quality of engineering work on <strong>{project_ref}</strong>. Your consistent delivery and proactive problem-solving have been noticeable assets to the entire squad.</p>
<p>Your attention to detail, adherence to best practices, and collaborative mindset have directly contributed to our recent sprint milestones. It is inspiring to see interns take ownership of complex challenges with such professionalism.</p>
<p><strong>Key Highlights of Your Contribution:</strong></p>
<ul>
  <li>Timely execution of assigned tasks with high code quality and test coverage.</li>
  <li>Proactive communication during standups and constructive peer collaboration.</li>
  <li>Strong technical growth and initiative demonstrated throughout <strong>{project_ref}</strong>.</li>
</ul>
<p><em>Specific Notes:</em> {notes}</p>
<p>Thank you for your hard work and commitment. Please keep up this great momentum as we advance into the next phase of our deliverables.</p>
<p>Best regards,<br/><strong>{sender_title}</strong><br/>{company_name}</p>"""

        elif purpose == "WARNING_NOTICE":
            subject = f"[IMPORTANT | {company_name}] Performance & Attendance Alignment Notice"
            body_plain = f"""Dear {req.recipient_name},

This communication serves as a formal follow-up regarding your recent deliverables, attendance regularity, and task progress on {project_ref}. As part of our commitment to maintaining professional standards, we want to ensure you are receiving the support required to meet expected benchmarks.

We have observed recent gaps in schedule adherence, standup attendance, or sprint delivery milestones. We take intern growth seriously and believe that timely feedback is essential for continuous professional development.

Expected Remedial Steps:
• Review and update the status of all your pending tasks in the IMS portal immediately.
• Ensure daily attendance check-in and active participation in scheduled team syncs.
• Meet with your mentor within the next 48 hours to discuss any technical blockers.
• Maintain consistent communication regarding task progress and delivery timelines.

Context & Management Notes: {notes}

Please consider this notice an opportunity to realign with team expectations. We are committed to supporting your recovery plan and look forward to seeing your performance stabilize in the upcoming sprint.

Sincerely,

{sender_title}
{company_name}"""

            body_html = f"""<p>Dear {req.recipient_name},</p>
<p>This communication serves as a formal follow-up regarding your recent deliverables, attendance regularity, and task progress on <strong>{project_ref}</strong>. As part of our commitment to maintaining professional standards, we want to ensure you are receiving the support required to meet expected benchmarks.</p>
<p>We have observed recent gaps in schedule adherence, standup attendance, or sprint delivery milestones. We take intern growth seriously and believe that timely feedback is essential for continuous professional development.</p>
<p><strong>Expected Remedial Steps:</strong></p>
<ul>
  <li>Review and update the status of all your pending tasks in the IMS portal immediately.</li>
  <li>Ensure daily attendance check-in and active participation in scheduled team syncs.</li>
  <li>Meet with your mentor within the next 48 hours to discuss any technical blockers.</li>
  <li>Maintain consistent communication regarding task progress and delivery timelines.</li>
</ul>
<p><em>Context & Management Notes:</em> {notes}</p>
<p>Please consider this notice an opportunity to realign with team expectations. We are committed to supporting your recovery plan and look forward to seeing your performance stabilize in the upcoming sprint.</p>
<p>Sincerely,<br/><strong>{sender_title}</strong><br/>{company_name}</p>"""

        elif purpose == "TASK_ASSIGNMENT":
            subject = f"[{company_name} | {project_ref}] New Engineering Task Assignment & Specifications"
            body_plain = f"""Dear {req.recipient_name},

A new technical assignment has been allocated to you under {project_ref}. The scope, technical acceptance criteria, and timeline have been detailed below and logged in your IMS Task Dashboard.

Please review the requirements thoroughly and ensure that your implementation adheres to our architectural standards, testing protocols, and documentation guidelines.

Task Overview & Deliverables:
• Project Stream: {project_ref}
• Priority: High
• Key Objective: Complete the implementation with modular, well-tested code.
• Code Review Protocol: Submit your Pull Request for review upon reaching 80% progress.

Specific Instructions & Context: {notes}

Please acknowledge receipt of this assignment by updating the task status to 'IN PROGRESS' on your dashboard. If you identify any ambiguities or require architectural clarification, reach out on the team channel.

Best regards,

{sender_title}
{company_name}"""

            body_html = f"""<p>Dear {req.recipient_name},</p>
<p>A new technical assignment has been allocated to you under <strong>{project_ref}</strong>. The scope, technical acceptance criteria, and timeline have been detailed below and logged in your IMS Task Dashboard.</p>
<p>Please review the requirements thoroughly and ensure that your implementation adheres to our architectural standards, testing protocols, and documentation guidelines.</p>
<p><strong>Task Overview & Deliverables:</strong></p>
<ul>
  <li><strong>Project Stream:</strong> {project_ref}</li>
  <li><strong>Priority:</strong> High</li>
  <li><strong>Key Objective:</strong> Complete the implementation with modular, well-tested code.</li>
  <li><strong>Code Review Protocol:</strong> Submit your Pull Request for review upon reaching 80% progress.</li>
</ul>
<p><em>Specific Instructions & Context:</em> {notes}</p>
<p>Please acknowledge receipt of this assignment by updating the task status to <em>'IN PROGRESS'</em> on your dashboard. If you identify any ambiguities or require architectural clarification, reach out on the team channel.</p>
<p>Best regards,<br/><strong>{sender_title}</strong><br/>{company_name}</p>"""

        else:  # STATUS_UPDATE default
            subject = f"[{company_name} | {project_ref}] Sprint Status Report & Deliverables Review"
            body_plain = f"""Dear {req.recipient_name},

I am reaching out to provide a consolidated status update and review of current sprint deliverables for {project_ref}. As we progress toward our milestone release, maintaining alignment across engineering streams is vital.

We have reviewed the current backlog and task velocity in the IMS portal. Overall progress remains on track, and we appreciate your proactive focus on code quality and timely commits.

Key Focus Areas for Current Sprint:
• Ensure all assigned subtasks and unit tests are completed and documented.
• Address open code review comments and resolve pending merge conflicts.
• Verify that daily attendance and activity logs in the IMS portal are up to date.
• Prepare your progress summary for the upcoming milestone showcase.

Sprint Notes: {notes}

Thank you for your ongoing commitment to engineering quality. Please reach out if you encounter any technical impediments or require assistance.

Best regards,

{sender_title}
{company_name}"""

            body_html = f"""<p>Dear {req.recipient_name},</p>
<p>I am reaching out to provide a consolidated status update and review of current sprint deliverables for <strong>{project_ref}</strong>. As we progress toward our milestone release, maintaining alignment across engineering streams is vital.</p>
<p>We have reviewed the current backlog and task velocity in the IMS portal. Overall progress remains on track, and we appreciate your proactive focus on code quality and timely commits.</p>
<p><strong>Key Focus Areas for Current Sprint:</strong></p>
<ul>
  <li>Ensure all assigned subtasks and unit tests are completed and documented.</li>
  <li>Address open code review comments and resolve pending merge conflicts.</li>
  <li>Verify that daily attendance and activity logs in the IMS portal are up to date.</li>
  <li>Prepare your progress summary for the upcoming milestone showcase.</li>
</ul>
<p><em>Sprint Notes:</em> {notes}</p>
<p>Thank you for your ongoing commitment to engineering quality. Please reach out if you encounter any technical impediments or require assistance.</p>
<p>Best regards,<br/><strong>{sender_title}</strong><br/>{company_name}</p>"""

        return SmartEmailComposeResponse(
            subject_line=subject,
            body_html=body_html,
            body_plain_text=body_plain,
            tone="EXECUTIVE_PROFESSIONAL",
            suggested_action="Review and dispatch to recipient via corporate email.",
        )
