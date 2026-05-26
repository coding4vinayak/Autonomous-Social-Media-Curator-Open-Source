def test_invite_and_accept_flow(auth_client, client, db):
    r = auth_client.post("/v1/team/invite", json={"email": "new@x.com", "role": "editor"})
    assert r.status_code == 200, r.text

    from app.models.auth_tokens import Invitation
    inv = db.query(Invitation).filter_by(email="new@x.com").first()
    assert inv is not None and not inv.accepted

    # Accept (unauthenticated, with token)
    r = client.post("/v1/team/accept", json={
        "token": inv.token, "name": "New Person", "password": "supersecret",
    })
    assert r.status_code == 200, r.text
    assert "access_token" in r.json()

    db.refresh(inv)
    assert inv.accepted is True


def test_invite_blocks_duplicate_email(auth_client):
    r = auth_client.post("/v1/team/invite", json={"email": "owner@example.com", "role": "editor"})
    assert r.status_code == 409


def test_invite_requires_admin(auth_client, db):
    from app.models.user import User
    u = db.query(User).filter_by(email="owner@example.com").first()
    u.role = "editor"
    db.commit()
    r = auth_client.post("/v1/team/invite", json={"email": "x@y.com", "role": "viewer"})
    assert r.status_code == 403
