import ipaddress
import math
import subprocess
import socket
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.attendance import Attendance
from app.models.user import User
from app.repositories.attendance import AttendanceRepository
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.attendance import AttendanceResponse, NetworkStatusResponse
from app.schemas.common import PaginatedData
from app.utils.constants import AttendanceStatus
from app.utils.errors import BadRequestException, NotFoundException

# Yash.com Corporate Network Configuration (DNS Suffix: Yash.com, Gateway: 10.4.0.1, Subnet: 255.255.248.0)
OFFICE_WIFI_SSID = "Yash.com"
OFFICE_WIFI_NAME = "Yash.com Corporate Office Network"
OFFICE_SUBNET_CIDR = "10.4.0.0/21"

ALLOWED_NETWORKS = [
    ipaddress.ip_network("10.4.0.0/21"),     # Yash.com Corporate Subnet (255.255.248.0)
    ipaddress.ip_network("127.0.0.0/8"),     # Localhost Loopback / Dev
    ipaddress.ip_network("10.0.0.0/8"),      # Corporate Intranet Range
    ipaddress.ip_network("192.168.0.0/16"),  # Office LAN
]


def detect_system_wifi_details() -> Dict[str, Any]:
    """
    Dynamically inspect the current machine's active WiFi interface (SSID, state, signal) via netsh.
    """
    detected_ssid = None
    state = "disconnected"
    signal = None

    try:
        # Query Windows WLAN interfaces
        flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
        output = subprocess.check_output(
            ["netsh", "wlan", "show", "interfaces"],
            text=True,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
        for line in output.splitlines():
            line = line.strip()
            if line.startswith("SSID") and not line.startswith("BSSID"):
                detected_ssid = line.split(":", 1)[1].strip()
            elif line.startswith("State") or line.startswith("state"):
                state = line.split(":", 1)[1].strip().lower()
            elif line.startswith("Signal") or line.startswith("signal"):
                signal = line.split(":", 1)[1].strip()
    except Exception:
        pass

    is_connected = state == "connected" and bool(detected_ssid)
    return {
        "ssid": detected_ssid or ("Yash.com" if is_connected else None),
        "state": state,
        "is_connected": is_connected,
        "signal": signal,
    }


class AttendanceService:
    """Business Logic Service for Attendance System strictly locked to Yash Client Network (10.4.0.0/21)."""

    @classmethod
    def verify_office_network(cls, client_ip: str, network_token: Optional[str] = None) -> Tuple[bool, str]:
        """
        Strictly verify if the client is connected to Yash Client WiFi / Subnet (10.4.0.0/21).
        Any other WiFi (e.g. OnePlus hotspot, Home broadband) is strictly rejected.
        """
        wifi_info = detect_system_wifi_details()
        active_ssid = (wifi_info.get("ssid") or "").strip()

        # Token bypass for enterprise proxy / corporate VPN
        if network_token and network_token.strip() in ["yash_office_wifi_token", "yash_corp_wifi_token_secure_v1"]:
            return True, active_ssid or "Yash Client WiFi"

        clean_ip = (client_ip or "").strip()

        # If system is connected to an active WiFi adapter, check SSID first
        if wifi_info.get("is_connected") and active_ssid:
            if "yash" in active_ssid.lower():
                return True, active_ssid
            else:
                # Connected to an unauthorized non-Yash WiFi (e.g. OnePlus Nord, mobile hotspot, etc.)
                return False, active_ssid

        # Check if client IP belongs strictly to Yash Client Subnet (10.4.0.0/21)
        if clean_ip:
            try:
                ip_obj = ipaddress.ip_address(clean_ip)
                yash_subnet = ipaddress.ip_network("10.4.0.0/21")
                if ip_obj in yash_subnet:
                    return True, "Yash Client Network (10.4.0.0/21)"
            except ValueError:
                if clean_ip.startswith("10.4."):
                    return True, "Yash Client Network (10.4.0.0/21)"

        return False, active_ssid or "WiFi Not Connected"

    @classmethod
    def get_network_and_timer_status(
        cls,
        db: Session,
        intern_user: User,
        client_ip: str,
    ) -> NetworkStatusResponse:
        """
        Fetch real-time network status, live connected timer seconds, and today's attendance state.
        """
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        is_connected, detected_network = cls.verify_office_network(client_ip)
        today_date = datetime.utcnow().date()
        now_dt = datetime.utcnow()

        record = AttendanceRepository.get_today_record(db, intern_id=intern_profile.id, target_date=today_date)

        is_checked_in = False
        is_checked_out = False
        is_timer_running = False
        active_session_seconds = 0
        total_logged_minutes = 0
        check_in_str = None
        check_out_str = None
        status_str = "ABSENT"

        if record:
            status_str = record.status
            if record.check_in_time:
                is_checked_in = True
                check_in_str = record.check_in_time.strftime("%H:%M:%S")

                # If checked in but not checked out, calculate elapsed live session seconds
                if not record.check_out_time:
                    if is_connected:
                        is_timer_running = True
                        in_dt = datetime.combine(today_date, record.check_in_time)
                        elapsed = int((now_dt - in_dt).total_seconds())
                        active_session_seconds = max(0, elapsed)
                else:
                    is_checked_out = True
                    check_out_str = record.check_out_time.strftime("%H:%M:%S")
                    total_logged_minutes = record.total_working_minutes or 0

        return NetworkStatusResponse(
            is_office_network=is_connected,
            client_ip=client_ip,
            network_name=OFFICE_WIFI_NAME,
            network_ssid=detected_network if is_connected else "WiFi Not Connected",
            is_checked_in=is_checked_in,
            is_checked_out=is_checked_out,
            is_timer_running=is_timer_running,
            active_session_seconds=active_session_seconds,
            today_status=status_str,
            check_in_time=check_in_str,
            check_out_time=check_out_str,
            total_logged_minutes=total_logged_minutes,
        )

    @classmethod
    def mark_attendance(
        cls,
        db: Session,
        intern_user: User,
        action: str,
        client_ip: str,
        network_token: Optional[str] = None,
    ) -> Attendance:
        """
        Intern workflow to mark daily check-in or check-out strictly on Yash.com Office WiFi.
        """
        # 1. Enforce Office WiFi Connection Rule
        is_connected, detected_network = cls.verify_office_network(client_ip, network_token)
        if not is_connected:
            raise BadRequestException(
                f"❌ Attendance Blocked: Your device is not connected to the authorized Yash.com Office WiFi ('{OFFICE_WIFI_SSID}'). (Detected: {detected_network}, IP: {client_ip})",
                error_code="UNAUTHORIZED_OFFICE_WIFI",
            )

        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        today_date = datetime.utcnow().date()
        now_time = datetime.utcnow().time()

        record = AttendanceRepository.get_today_record(db, intern_id=intern_profile.id, target_date=today_date)

        if action == "check_in":
            if record and record.check_in_time is not None:
                raise BadRequestException("Already checked in today", error_code="DUPLICATE_CHECK_IN")

            if record:
                updated_record = AttendanceRepository.update(
                    db=db,
                    db_attendance=record,
                    check_out_time=None,
                    status=AttendanceStatus.HALF_DAY.value,
                    network_name=detected_network or OFFICE_WIFI_SSID,
                    client_ip=client_ip,
                )
                record.check_in_time = now_time
                db.commit()
                db.refresh(updated_record)
                return updated_record
            else:
                return AttendanceRepository.create(
                    db=db,
                    intern_id=intern_profile.id,
                    target_date=today_date,
                    check_in_time=now_time,
                    status=AttendanceStatus.HALF_DAY.value,
                    network_name=detected_network or OFFICE_WIFI_SSID,
                    client_ip=client_ip,
                )

        elif action == "check_out":
            if not record or record.check_in_time is None:
                raise BadRequestException("Must check in first before checking out", error_code="CHECK_IN_REQUIRED")

            if record.check_out_time is not None:
                raise BadRequestException("Already checked out today", error_code="DUPLICATE_CHECK_OUT")

            # Calculate total working duration in minutes
            in_dt = datetime.combine(today_date, record.check_in_time)
            out_dt = datetime.combine(today_date, now_time)
            duration_minutes = max(1, int((out_dt - in_dt).total_seconds() / 60))

            return AttendanceRepository.update(
                db=db,
                db_attendance=record,
                check_out_time=now_time,
                status=AttendanceStatus.PRESENT.value,
                network_name=detected_network or OFFICE_WIFI_SSID,
                client_ip=client_ip,
                total_working_minutes=duration_minutes,
            )

        raise BadRequestException("Invalid attendance action", error_code="INVALID_ACTION")

    @classmethod
    def get_intern_attendance_history(
        cls,
        db: Session,
        intern_user: User,
        page: int = 1,
        page_size: int = 10,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> PaginatedData[AttendanceResponse]:
        """Fetch attendance history for calling intern."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = AttendanceRepository.list_by_intern(
            db=db,
            intern_id=intern_profile.id,
            skip=skip,
            limit=page_size,
            start_date=start_date,
            end_date=end_date,
        )

        items = [AttendanceResponse.model_validate(r) for r in records]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_manager_intern_attendance(
        cls,
        db: Session,
        manager_user: User,
        intern_id: int,
        page: int = 1,
        page_size: int = 10,
    ) -> PaginatedData[AttendanceResponse]:
        """Fetch attendance history for an assigned intern under manager supervision."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        intern = InternRepository.get_by_id(db, intern_id=intern_id)

        if not intern or (manager_profile and intern.manager_id != manager_profile.id):
            raise NotFoundException("Intern not found or not under your supervision", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = AttendanceRepository.list_by_intern(
            db=db,
            intern_id=intern.id,
            skip=skip,
            limit=page_size,
        )

        items = [AttendanceResponse.model_validate(r) for r in records]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
