"""RBAC enforcement."""
from app.models.user import User


def _demote(db_session, email: str, role: str):
    u = db_session.query(User).filter_by(email=email).first()
    u.role = role
    db_session.commit()


def test_viewer_cannot_create_post(auth_client, db):
    _demote(db, "owner@example.com", "viewer")
    r = auth_client.post("/v1/posts/", json={
        "body": "x", "targets": [{"account_id": 1, "scheduled_at": "2099-01-01T00:00:00"}],
    })
    assert r.status_code == 403


def test_viewer_cannot_disconnect(auth_client, db):
    _demote(db, "owner@example.com", "viewer")
    r = auth_client.delete("/v1/accounts/9999")
    assert r.status_code == 403
