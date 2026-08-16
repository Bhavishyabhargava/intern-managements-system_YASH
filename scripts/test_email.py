import sys
import os
from datetime import datetime

# Ensure backend path is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.email_service import EmailService
from app.core.config import settings

def main():
    print("=" * 65)
    print("📧 YASH Technologies - IMS SMTP Welcome Email Test Utility")
    print("=" * 65)
    print(f"SMTP Host: {settings.SMTP_HOST}:{settings.SMTP_PORT}")
    print(f"SMTP User: {settings.SMTP_USER if settings.SMTP_USER else '(Not Set)'}")
    print("=" * 65)

    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print("\n❌ Error: SMTP_USER and SMTP_PASSWORD are not configured in backend/.env")
        print("\nPlease update backend/.env with your SMTP credentials:")
        print("  SMTP_HOST=smtp.gmail.com")
        print("  SMTP_PORT=587")
        print("  SMTP_USER=your_email@gmail.com")
        print("  SMTP_PASSWORD=your_app_password")
        return

    to_email = input("\nEnter recipient email address to send test mail to: ").strip()
    if not to_email:
        print("Recipient email cannot be empty.")
        return

    print(f"\nSending YASH Technologies Welcome Email to {to_email}...")
    success = EmailService.send_welcome_intern_email(
        to_email=to_email,
        full_name="Bhavishya Bhargava",
        raw_password="TestPassword123!",
        manager_name="Arun lal sir",
        technology="Python Data Science / AI",
        start_date=datetime.now().strftime("%B %d, %Y"),
    )

    if success:
        print(f"\n🎉 SUCCESS! Official YASH Technologies Email sent to {to_email}. Check your inbox / spam!")
    else:
        print(f"\n❌ FAILED! Could not send email. Please check your SMTP credentials or App Password.")

if __name__ == "__main__":
    main()
