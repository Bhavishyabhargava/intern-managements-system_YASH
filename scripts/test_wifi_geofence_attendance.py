import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern
from app.models.attendance import Attendance
from app.services.attendance_service import AttendanceService
from app.utils.errors import BadRequestException


def test_wifi_geofenced_attendance():
    print("\n" + "="*75)
    print("🧪 TESTING: Office WiFi Geofenced Attendance & Live Network Timer")
    print("="*75)

    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        intern_user = db.query(User).filter(User.role == "INTERN").first()
        if not intern_user:
            print("⚠️ No intern user found in database.")
            return

        intern_profile = db.query(Intern).filter(Intern.user_id == intern_user.id).first()
        if not intern_profile:
            print("⚠️ No intern profile found.")
            return

        print(f"👉 Testing with Intern: {intern_user.full_name} ({intern_user.email})")

        # 1. Test Network Verification Rule
        print("\n1️⃣ Testing Network Whitelisting...")
        assert AttendanceService.verify_office_network("127.0.0.1") is True
        assert AttendanceService.verify_office_network("192.168.1.100") is True
        assert AttendanceService.verify_office_network("10.0.4.15") is True
        assert AttendanceService.verify_office_network("203.0.113.88") is False
        print("   ✅ Network IP validation logic passed.")

        # 2. Test Check-In from Unauthorized External IP
        print("\n2️⃣ Testing Check-In from External / Unauthorized Network...")
        blocked = False
        try:
            AttendanceService.mark_attendance(
                db=db,
                intern_user=intern_user,
                action="check_in",
                client_ip="203.0.113.88",
            )
        except BadRequestException as e:
            blocked = True
            print(f"   🛡️ Correctly blocked unauthorized network: {e.message}")

        assert blocked is True, "External IP check-in should have been blocked!"

        # 3. Clean today's attendance record for fresh test
        from datetime import datetime
        today_date = datetime.utcnow().date()
        db.query(Attendance).filter(Attendance.intern_id == intern_profile.id, Attendance.date == today_date).delete()
        db.commit()

        # 4. Test Check-In from Authorized Office WiFi
        print("\n3️⃣ Testing Check-In from Authorized Office WiFi (192.168.1.105)...")
        rec = AttendanceService.mark_attendance(
            db=db,
            intern_user=intern_user,
            action="check_in",
            client_ip="192.168.1.105",
        )
        print(f"   ✅ Check-In Successful! Time: {rec.check_in_time}, Status: {rec.status}, Network: {rec.network_name}")
        assert rec.status == "HALF_DAY"
        assert rec.network_name is not None

        # 5. Test Live Timer Telemetry Status
        print("\n4️⃣ Testing Live Stopwatch Timer Telemetry Query...")
        timer_status = AttendanceService.get_network_and_timer_status(
            db=db,
            intern_user=intern_user,
            client_ip="192.168.1.105",
        )
        print(f"   ⏱️ Timer Running: {timer_status.is_timer_running}")
        print(f"   ⏱️ Active Seconds: {timer_status.active_session_seconds}s")
        print(f"   📶 Connected WiFi: {timer_status.network_ssid}")
        assert timer_status.is_timer_running is True
        assert timer_status.is_checked_in is True

        # 6. Test Check-Out on Office WiFi
        print("\n5️⃣ Testing Check-Out & Total Hours Calculation...")
        out_rec = AttendanceService.mark_attendance(
            db=db,
            intern_user=intern_user,
            action="check_out",
            client_ip="192.168.1.105",
        )
        print(f"   ✅ Check-Out Successful! Status: {out_rec.status}, Logged Minutes: {out_rec.total_working_minutes}m")
        assert out_rec.status == "PRESENT"

        print("\n🎉 ALL TESTS PASSED! Office WiFi Geofenced Attendance & Live Timer is 100% operational.")

    finally:
        db.close()


if __name__ == "__main__":
    test_wifi_geofenced_attendance()
