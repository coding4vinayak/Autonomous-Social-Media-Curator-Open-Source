"""TOTP 2FA flow tests."""
import pyotp


def test_full_2fa_flow(auth_client, client, db):
    # 1. Enable — get secret
    r = auth_client.post("/v1/auth/2fa/enable")
    assert r.status_code == 200, r.text
    secret = r.json()["secret"]
    assert r.json()["uri"].startswith("otpauth://totp/")

    # 2. Confirm with a valid code
    totp = pyotp.TOTP(secret)
    code = totp.now()
    r = auth_client.post("/v1/auth/2fa/confirm", json={"code": code})
    assert r.status_code == 200, r.text

    # 3. Login now requires 2FA (use unauthenticated client)
    r = client.post("/v1/auth/login", json={"email": "owner@example.com", "password": "password1234"})
    assert r.status_code == 200
    assert r.json()["requires_2fa"] is True

    # 4. 2FA login with code
    code = totp.now()
    r = client.post("/v1/auth/2fa/login", json={
        "email": "owner@example.com", "password": "password1234", "code": code,
    })
    assert r.status_code == 200, r.text
    assert "access_token" in r.json()

    # 5. Bad code rejected
    r = client.post("/v1/auth/2fa/login", json={
        "email": "owner@example.com", "password": "password1234", "code": "000000",
    })
    assert r.status_code == 401

    # 6. Disable
    code = totp.now()
    r = auth_client.post("/v1/auth/2fa/disable", json={"code": code})
    assert r.status_code == 200


def test_enable_requires_auth(client):
    r = client.post("/v1/auth/2fa/enable")
    assert r.status_code == 401


def test_confirm_without_enable(auth_client):
    r = auth_client.post("/v1/auth/2fa/confirm", json={"code": "123456"})
    assert r.status_code == 400
