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
        Trigger official YASH Technologies welcome email template to newly registered intern.
        """
        subject = f"Welcome to YASH Technologies - Intern Management System"
        login_url = f"{settings.FRONTEND_URL}/login"
        mgr_str = manager_name if manager_name else "Department Manager"
        tech_str = technology if technology else "Software Engineering"
        date_str = start_date if start_date else datetime.now().strftime("%B %d, %Y")
        year_str = str(datetime.now().year)

        pwd_html = (
            f"<tr><td class='detail-label'>Password</td><td class='detail-value'>{raw_password}</td></tr>"
            if raw_password
            else ""
        )

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to YASH Technologies</title>
    <style>
        body {{
            margin: 0;
            padding: 0;
            background-color: #f4f7fb;
            font-family: Arial, Helvetica, sans-serif;
            color: #263238;
        }}
        table {{
            border-spacing: 0;
            border-collapse: collapse;
        }}
        .email-wrapper {{
            width: 100%;
            background-color: #f4f7fb;
            padding: 40px 15px;
        }}
        .email-container {{
            width: 100%;
            max-width: 650px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.08);
        }}
        .header {{
            background-color: #0b4f9c;
            padding: 28px 40px;
            text-align: center;
        }}
        .logo {{
            color: #ffffff;
            font-size: 26px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }}
        .tagline {{
            color: #dbeafe;
            font-size: 13px;
            margin-top: 6px;
        }}
        .content {{
            padding: 40px;
        }}
        .welcome-title {{
            font-size: 28px;
            color: #172b4d;
            margin: 0 0 20px;
        }}
        .content p {{
            font-size: 15px;
            line-height: 1.7;
            color: #4b5563;
            margin: 0 0 16px;
        }}
        .highlight-box {{
            background-color: #f0f6ff;
            border-left: 4px solid #0b4f9c;
            padding: 20px;
            margin: 25px 0;
            border-radius: 6px;
        }}
        .highlight-box table {{
            width: 100%;
        }}
        .detail-label {{
            color: #6b7280;
            font-size: 13px;
            padding: 7px 0;
            width: 40%;
        }}
        .detail-value {{
            color: #172b4d;
            font-size: 14px;
            font-weight: 600;
            padding: 7px 0;
        }}
        .button-container {{
            text-align: center;
            margin: 30px 0;
        }}
        .button {{
            display: inline-block;
            background-color: #0b4f9c;
            color: #ffffff !important;
            text-decoration: none;
            padding: 13px 28px;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
        }}
        .note {{
            background-color: #fff8e6;
            border: 1px solid #f4d58d;
            padding: 15px;
            border-radius: 6px;
            margin-top: 25px;
        }}
        .note p {{
            margin: 0;
            font-size: 13px;
            color: #795548;
        }}
        .footer {{
            background-color: #f8fafc;
            border-top: 1px solid #e5e7eb;
            padding: 25px 40px;
            text-align: center;
        }}
        .footer p {{
            margin: 5px 0;
            color: #6b7280;
            font-size: 12px;
            line-height: 1.6;
        }}
        .footer strong {{
            color: #374151;
        }}
        @media screen and (max-width: 600px) {{
            .content {{
                padding: 30px 22px;
            }}
            .header {{
                padding: 25px 20px;
            }}
            .footer {{
                padding: 22px;
            }}
            .welcome-title {{
                font-size: 24px;
            }}
        }}
    </style>
</head>
<body>

<table class="email-wrapper" width="100%">
    <tr>
        <td>
            <table class="email-container">
                <!-- HEADER -->
                <tr>
                    <td class="header">
                        <div class="logo">
                            YASH Technologies
                        </div>
                        <div class="tagline">
                            Intern Management System
                        </div>
                    </td>
                </tr>

                <!-- CONTENT -->
                <tr>
                    <td class="content">
                        <h1 class="welcome-title">
                            Welcome, {full_name}!
                        </h1>

                        <p>
                            We are delighted to have you on board with
                            <strong>YASH Technologies</strong>.
                        </p>

                        <p>
                            Your internship profile has been successfully
                            registered in our Intern Management System. We are
                            excited to have you join our team and look forward
                            to supporting you throughout your internship journey.
                        </p>

                        <!-- INTERN DETAILS -->
                        <div class="highlight-box">
                            <table>
                                <tr>
                                    <td class="detail-label">Name</td>
                                    <td class="detail-value">{full_name}</td>
                                </tr>
                                <tr>
                                    <td class="detail-label">Email</td>
                                    <td class="detail-value">{to_email}</td>
                                </tr>
                                <tr>
                                    <td class="detail-label">Manager</td>
                                    <td class="detail-value">{mgr_str}</td>
                                </tr>
                                <tr>
                                    <td class="detail-label">Technology / Domain</td>
                                    <td class="detail-value">{tech_str}</td>
                                </tr>
                                <tr>
                                    <td class="detail-label">Internship Start Date</td>
                                    <td class="detail-value">{date_str}</td>
                                </tr>
                                {pwd_html}
                            </table>
                        </div>

                        <p>
                            You can now access the Intern Management System
                            using your registered credentials. The platform
                            will help you manage your internship activities,
                            attendance, documents, tasks and other important
                            information.
                        </p>

                        <!-- LOGIN BUTTON -->
                        <div class="button-container">
                            <a href="{login_url}" class="button" target="_blank">
                                Access Intern Portal
                            </a>
                        </div>

                        <p>
                            We encourage you to make the most of this
                            opportunity, stay engaged, and reach out to your
                            manager whenever you need guidance or assistance.
                        </p>

                        <p>
                            Once again, welcome to the team. We wish you a
                            successful and rewarding internship experience!
                        </p>

                        <p>
                            Regards,<br>
                            <strong>YASH Technologies</strong><br>
                            Intern Management Team
                        </p>

                        <!-- SECURITY / INFORMATION NOTE -->
                        <div class="note">
                            <p>
                                <strong>Important:</strong>
                                This email was automatically generated by the
                                Intern Management System. Please do not reply
                                to this email.
                            </p>
                        </div>
                    </td>
                </tr>

                <!-- FOOTER -->
                <tr>
                    <td class="footer">
                        <p><strong>YASH Technologies</strong></p>
                        <p>Intern Management System</p>
                        <p>This is an automated notification.</p>
                        <p>© {year_str} YASH Technologies. All rights reserved.</p>
                    </td>
                </tr>
            </table>
        </td>
    </tr>
</table>

</body>
</html>
"""

        return cls.send_email_smtp(to_email=to_email, subject=subject, html_content=html_content)
