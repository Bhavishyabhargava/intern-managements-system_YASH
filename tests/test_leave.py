from datetime import datetime, timedelta
from app.core.security import create_access_token, hash_password
from app.models.attendance import Attendance
from app.models.user import Intern, Manager, User


def test_intern_apply_leave_success(client, db_session):
    """Intern submits leave application, returning 201 Created with PENDING status."""
    m_user = User(email="l_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="l_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    today = datetime.utcnow().date()
    start = today.strftime("%Y-%m-%d")
    end = (today + timedelta(days=2)).strftime("%Y-%m-%d")

    response = client.post(
        "/api/v1/intern/leaves",
        headers=headers,
        json={
            "start_date": start,
            "end_date": end,
            "reason": "Family emergency",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["status"] == "PENDING"
    assert json_data["data"]["reason"] == "Family emergency"


def test_intern_apply_leave_invalid_dates(client, db_session):
    """Submitting start_date after end_date returns HTTP 400 Bad Request."""
    m_user = User(email="linv_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="linv_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    today = datetime.utcnow().date()
    start = (today + timedelta(days=5)).strftime("%Y-%m-%d")
    end = today.strftime("%Y-%m-%d")

    response = client.post(
        "/api/v1/intern/leaves",
        headers=headers,
        json={"start_date": start, "end_date": end, "reason": "Invalid Dates"},
    )
    assert response.status_code == 400
    assert response.json()["error_code"] == "INVALID_DATE_RANGE"


def test_manager_approve_leave(client, db_session):
    """Manager approves leave, automatically updating attendance records for leave dates to LEAVE."""
    m_user = User(email="appr_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="appr_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    int_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    int_headers = {"Authorization": f"Bearer {int_token}"}

    today = datetime.utcnow().date()
    start = today.strftime("%Y-%m-%d")
    end = (today + timedelta(days=1)).strftime("%Y-%m-%d")

    apply_res = client.post(
        "/api/v1/intern/leaves",
        headers=int_headers,
        json={"start_date": start, "end_date": end, "reason": "Vacation"},
    )
    leave_id = apply_res.json()["data"]["id"]

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    mgr_headers = {"Authorization": f"Bearer {mgr_token}"}

    process_res = client.patch(
        f"/api/v1/manager/leaves/{leave_id}",
        headers=mgr_headers,
        json={"status": "APPROVED"},
    )
    assert process_res.status_code == 200
    assert process_res.json()["data"]["status"] == "APPROVED"

    # Verify attendance records generated with status LEAVE for today and tomorrow
    today_att = db_session.query(Attendance).filter(Attendance.intern_id == intern.id, Attendance.date == today).first()
    assert today_att is not None
    assert today_att.status == "LEAVE"


def test_manager_reject_leave(client, db_session):
    """Manager rejects leave request."""
    m_user = User(email="rej_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="rej_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    int_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    apply_res = client.post(
        "/api/v1/intern/leaves",
        headers={"Authorization": f"Bearer {int_token}"},
        json={"start_date": "2026-08-20", "end_date": "2026-08-21", "reason": "Casual"},
    )
    leave_id = apply_res.json()["data"]["id"]

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    process_res = client.patch(
        f"/api/v1/manager/leaves/{leave_id}",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={"status": "REJECTED"},
    )
    assert process_res.status_code == 200
    assert process_res.json()["data"]["status"] == "REJECTED"


def test_manager_leave_supervision_check(client, db_session):
    """Manager attempting to process leave for unassigned intern gets HTTP 404 Not Found."""
    m1 = User(email="lm1@test.com", password_hash=hash_password("123"), full_name="M1", role="MANAGER", is_active=True)
    db_session.add(m1)
    db_session.commit()
    p1 = Manager(user_id=m1.id, department="D1")
    db_session.add(p1)

    m2 = User(email="lm2@test.com", password_hash=hash_password("123"), full_name="M2", role="MANAGER", is_active=True)
    db_session.add(m2)
    db_session.commit()
    p2 = Manager(user_id=m2.id, department="D2")
    db_session.add(p2)
    db_session.commit()

    i2 = User(email="li2@test.com", password_hash=hash_password("123"), full_name="I2", role="INTERN", is_active=True)
    db_session.add(i2)
    db_session.commit()
    intern2 = Intern(user_id=i2.id, manager_id=p2.id, college="C2", major="M2")
    db_session.add(intern2)
    db_session.commit()

    int_token = create_access_token(subject=i2.id, extra_claims={"role": "INTERN"})
    apply_res = client.post(
        "/api/v1/intern/leaves",
        headers={"Authorization": f"Bearer {int_token}"},
        json={"start_date": "2026-08-25", "end_date": "2026-08-26", "reason": "Personal"},
    )
    leave_id = apply_res.json()["data"]["id"]

    # Manager 1 attempts to process Manager 2's intern leave -> 404
    m1_token = create_access_token(subject=m1.id, extra_claims={"role": "MANAGER"})
    res = client.patch(
        f"/api/v1/manager/leaves/{leave_id}",
        headers={"Authorization": f"Bearer {m1_token}"},
        json={"status": "APPROVED"},
    )
    assert res.status_code == 404
