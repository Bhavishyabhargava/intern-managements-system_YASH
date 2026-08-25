from app.core.security import create_access_token, hash_password
from app.models.user import Intern, Manager, User


def test_intern_check_in_success(client, db_session):
    """Intern marks check-in, creating attendance record with HALF_DAY status."""
    m_user = User(email="att_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="att_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_in"})
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["status"] == "HALF_DAY"
    assert json_data["data"]["check_in_time"] is not None
    assert json_data["data"]["check_out_time"] is None


def test_intern_check_out_success(client, db_session):
    """Intern marks check-out after check-in, updating status to PRESENT."""
    m_user = User(email="co_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="co_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    # First check in
    client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_in"})

    # Then check out
    co_res = client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_out"})
    assert co_res.status_code == 200
    json_data = co_res.json()
    assert json_data["success"] is True
    assert json_data["data"]["status"] == "PRESENT"
    assert json_data["data"]["check_out_time"] is not None


def test_duplicate_check_in_blocked(client, db_session):
    """Second check-in on the same day returns HTTP 400 Bad Request."""
    m_user = User(email="dup_att_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="dup_att_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    # Check in #1
    res1 = client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_in"})
    assert res1.status_code == 200

    # Check in #2 -> 400 Bad Request
    res2 = client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_in"})
    assert res2.status_code == 400
    assert res2.json()["error_code"] == "DUPLICATE_CHECK_IN"


def test_check_out_without_check_in_blocked(client, db_session):
    """Check-out attempt without prior check-in returns HTTP 400 Bad Request."""
    m_user = User(email="noci_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="noci_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post("/api/v1/intern/attendance", headers=headers, json={"action": "check_out"})
    assert res.status_code == 400
    assert res.json()["error_code"] == "CHECK_IN_REQUIRED"


def test_manager_view_intern_attendance(client, db_session):
    """Manager can view attendance history of an assigned intern."""
    m_user = User(email="view_att_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="view_att_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    intern_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    client.post("/api/v1/intern/attendance", headers={"Authorization": f"Bearer {intern_token}"}, json={"action": "check_in"})

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {mgr_token}"}

    response = client.get(f"/api/v1/manager/interns/{intern.id}/attendance", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 1
    assert json_data["data"]["items"][0]["status"] == "HALF_DAY"
