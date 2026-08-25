import logging
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from app.core.config import settings

logger = logging.getLogger("ims_email_service")


class EmailService:
    """Service for handling SMTP email notifications and HTML templates."""

    @classmethod
    def send_email_smtp(cls, to_email: str, subject: str, html_content: str) -> bool:
        """
        Send an email via standard SMTP (TLS).
        Safe error handling: Returns True on success, False on error.
        """
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            logger.warning(
                f"[SMTP SKIPPED] SMTP_USER or SMTP_PASSWORD not set in .env. Would send email to: {to_email}"
            )
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{settings.EMAILS_FROM_NAME} <{settings.SMTP_USER}>"
            msg["To"] = to_email

            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)

            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.ehlo()
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, to_email, msg.as_string())
            server.close()

            logger.info(f"✅ Email successfully sent to {to_email} with subject: '{subject}'")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send SMTP email to {to_email}: {str(e)}")
            return False

    @classmethod
    def send_welcome_intern_email(
        cls,
        to_email: str,
        full_name: str,
        raw_password: Optional[str] = None,
        manager_name: Optional[str] = None,
        technology: Optional[str] = None,
        start_date: Optional[str] = None,
    ) -> bool:
        """
        Send a professional HTML welcome email to a newly registered intern.
        """
        subject = "Welcome to YASH Technologies - Intern Management System"
        login_url = settings.FRONTEND_URL or "http://localhost:3000"
        year_str = str(datetime.utcnow().year)

        manager_display = manager_name or "Assigned Department Manager"
        tech_display = technology or "Full Stack Engineering"
        start_display = start_date or "Immediate"
        pwd_display = raw_password if raw_password else "Set during registration"

        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Welcome to YASH Technologies</title>
    <style>
        body {{ font-family: Arial, sans-serif; background-color: #f4f6f9; margin: 0; padding: 0; }}
        .container {{ width: 100%; max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }}
        .header {{ background-color: #4169E1; padding: 30px; text-align: center; color: #ffffff; }}
        .content {{ padding: 30px; color: #333333; line-height: 1.6; }}
        .btn {{ display: inline-block; padding: 12px 24px; background-color: #4169E1; color: #ffffff; text-decoration: none; border-radius: 6px; font-weight: bold; margin: 20px 0; }}
        .details-box {{ background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 16px; margin: 20px 0; }}
        .footer {{ background-color: #f8fafc; padding: 20px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h2>YASH Technologies</h2>
        <p>Intern Management System</p>
    </div>
    <div class="content">
        <h3>Welcome, {full_name}! 👋</h3>
        <p>Congratulations and welcome to the team! Your intern account has been provisioned on the IMS platform.</p>
        <div class="details-box">
            <p><strong>Email:</strong> {to_email}</p>
            <p><strong>Temporary Password:</strong> {pwd_display}</p>
            <p><strong>Department Manager:</strong> {manager_display}</p>
            <p><strong>Assigned Stream:</strong> {tech_display}</p>
        </div>
        <p><a href="{login_url}" class="btn" style="color: #ffffff;">Log In to IMS Portal</a></p>
        <p>Best regards,<br/><strong>YASH Technologies Engineering Team</strong></p>
    </div>
    <div class="footer">
        <p>© {year_str} YASH Technologies. All rights reserved.</p>
    </div>
</div>
</body>
</html>"""
        return cls.send_email_smtp(to_email=to_email, subject=subject, html_content=html_content)

    @classmethod
    def send_meeting_notification_email(
        cls,
        to_email: str,
        intern_name: str,
        manager_name: str,
        meeting_title: str,
        scheduled_time: str,
        meeting_link: str,
        agenda: Optional[str] = None,
    ) -> bool:
        """
        Send an instant Google Meet 1-on-1 Sync Meeting invitation email to the intern.
        """
        subject = f"📹 1-on-1 Sync Meeting Scheduled: {meeting_title}"
        year_str = str(datetime.utcnow().year)
        agenda_display = agenda or "Performance sync, sprint review, and technical check-in."

        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>1-on-1 Sync Meeting</title>
    <style>
        body {{ font-family: Arial, sans-serif; background-color: #f4f6f9; margin: 0; padding: 0; }}
        .container {{ width: 100%; max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 16px rgba(0,0,0,0.08); }}
        .header {{ background: linear-gradient(135deg, #4169E1 0%, #1e40af 100%); padding: 30px; text-align: center; color: #ffffff; }}
        .content {{ padding: 30px; color: #333333; line-height: 1.6; font-size: 14px; }}
        .btn {{ display: inline-block; padding: 14px 28px; background-color: #059669; color: #ffffff !important; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 15px; margin: 20px 0; }}
        .details-box {{ background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 18px; margin: 20px 0; }}
        .details-box p {{ margin: 6px 0; }}
        .footer {{ background-color: #f8fafc; padding: 20px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h2 style="margin: 0;">YASH Technologies</h2>
        <p style="margin: 5px 0 0 0; opacity: 0.9;">1-on-1 Manager Sync Meeting</p>
    </div>
    <div class="content">
        <h3 style="color: #1e293b; margin-top: 0;">Hello {intern_name},</h3>
        <p>Your supervising manager <strong>{manager_name}</strong> has scheduled a 1-on-1 Google Meet sync session with you.</p>
        
        <div class="details-box">
            <p><strong>📌 Meeting Topic:</strong> {meeting_title}</p>
            <p><strong>⏰ Scheduled Time:</strong> {scheduled_time}</p>
            <p><strong>👤 Host Manager:</strong> {manager_name}</p>
            <p><strong>📝 Agenda:</strong> {agenda_display}</p>
        </div>

        <div style="text-align: center;">
            <a href="{meeting_link}" target="_blank" class="btn">🟢 Join Google Meet Now</a>
        </div>

        <p style="font-size: 12px; color: #64748b;">Or copy this direct meeting URL into your browser:<br/>
        <a href="{meeting_link}" style="color: #4169E1;">{meeting_link}</a></p>

        <p>Please ensure you join on time and have your IMS portal open for review.</p>
        
        <p>Best regards,<br/><strong>{manager_name}</strong><br/>YASH Technologies</p>
    </div>
    <div class="footer">
        <p>© {year_str} YASH Technologies IMS Platform • Automated Meeting Dispatch</p>
    </div>
</div>
</body>
</html>"""

        return cls.send_email_smtp(to_email=to_email, subject=subject, html_content=html_content)
