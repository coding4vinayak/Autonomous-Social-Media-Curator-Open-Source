def test_health_ready(client):
    r = client.get("/health/ready")
    assert r.status_code == 200
    assert r.json() == {"ready": True}


def test_security_headers(client):
    r = client.get("/health/ready")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "DENY"
    assert "x-request-id" in {k.lower() for k in r.headers.keys()}
