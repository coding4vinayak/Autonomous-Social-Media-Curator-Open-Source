"""Public status endpoint."""


def test_status_returns_components(client):
    r = client.get("/status")
    assert r.status_code == 200
    body = r.json()
    assert "status" in body
    assert "components" in body
    assert "api" in body["components"]
    assert "database" in body["components"]
    assert "redis" in body["components"]
    assert "worker" in body["components"]
    # API is always operational if the request itself succeeds
    assert body["components"]["api"]["status"] == "operational"


def test_status_no_auth_required(client):
    # Explicitly no Authorization header — status is public
    r = client.get("/status")
    assert r.status_code == 200
