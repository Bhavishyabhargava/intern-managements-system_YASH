from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.services.activity_log_service import ActivityLogService


def test_log_activity_creation(db_session):
    """Service successfully logs system activity."""
    user = User(email="log_user@test.com", password_hash=hash_password("123"), full_name="Log User", role="INTERN", is_active=True)
    db_session.add(user)
    db_session.commit()

    log_entry = ActivityLogService.log_activity(
        db=db_session,
        action="USER_LOGIN",
        user_id=user.id,
        entity_type="USER",
        entity_id=user.id,
        details={"ip": "127.0.0.1"},
    )
    assert log_entry is not None
    assert log_entry.action == "USER_LOGIN"
    assert log_entry.user_id == user.id


def test_get_audit_logs_admin(client, db_session):
    """Admin can fetch audit logs with filters."""
    admin_user = User(email="audit_admin@test.com", password_hash=hash_password("123"), full_name="Admin", role="ADMIN", is_active=True)
    db_session.add(admin_user)
    db_session.commit()

    ActivityLogService.log_activity(
        db=db_session,
        action="MANAGER_CREATED",
        user_id=admin_user.id,
        entity_type="MANAGER",
        entity_id=1,
    )

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/admin/audit-logs?action=MANAGER_CREATED", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 1
    assert json_data["data"]["items"][0]["action"] == "MANAGER_CREATED"


def test_get_audit_logs_forbidden(client, db_session):
    """Non-admin user (e.g. Intern) gets HTTP 403 Forbidden when accessing audit logs."""
    intern_user = User(email="audit_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(intern_user)
    db_session.commit()

    token = create_access_token(subject=intern_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/admin/audit-logs", headers=headers)
    assert response.status_code == 403
