def test_signup_login_me(client):
    r = client.post("/v1/auth/signup", json={
        "email": "a@b.com", "password": "longenough", "org_name": "Acme",
    })
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]

    r = client.post("/v1/auth/login", json={"email": "a@b.com", "password": "longenough"})
    assert r.status_code == 200

    r = client.get("/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "a@b.com"
    assert r.json()["role"] == "owner"


def test_signup_duplicate_email(client):
    payload = {"email": "x@y.com", "password": "longenough", "org_name": "Xx"}
    assert client.post("/v1/auth/signup", json=payload).status_code == 200
    assert client.post("/v1/auth/signup", json=payload).status_code == 409


def test_me_requires_auth(client):
    assert client.get("/v1/auth/me").status_code == 401
