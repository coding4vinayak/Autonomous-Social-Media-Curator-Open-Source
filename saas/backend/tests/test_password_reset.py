def test_password_reset_flow(client, db):
    r = client.post("/v1/auth/signup", json={
        "email": "reset@x.com", "password": "originalpw1", "org_name": "Reset Org",
    })
    assert r.status_code == 200

    # Forgot password — should always return 200, never reveal user existence
    assert client.post("/v1/auth/forgot-password", json={"email": "reset@x.com"}).status_code == 200
    assert client.post("/v1/auth/forgot-password", json={"email": "ghost@x.com"}).status_code == 200

    from app.models.auth_tokens import VerificationToken
    from app.models.user import User
    user = db.query(User).filter_by(email="reset@x.com").first()
    tok = db.query(VerificationToken).filter_by(user_id=user.id, kind="password_reset").first()
    assert tok is not None

    # Use the token
    r = client.post("/v1/auth/reset-password", json={
        "token": tok.token, "password": "newsecurepw",
    })
    assert r.status_code == 200

    # Old password fails, new works
    assert client.post("/v1/auth/login", json={
        "email": "reset@x.com", "password": "originalpw1",
    }).status_code == 401
    assert client.post("/v1/auth/login", json={
        "email": "reset@x.com", "password": "newsecurepw",
    }).status_code == 200


def test_reset_invalid_token(client):
    r = client.post("/v1/auth/reset-password", json={
        "token": "nope", "password": "x" * 12,
    })
    assert r.status_code == 400
