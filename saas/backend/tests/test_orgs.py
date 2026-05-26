def test_get_and_update_org(auth_client):
    r = auth_client.get("/v1/orgs/me")
    assert r.status_code == 200
    assert r.json()["name"] == "Test Org"

    r = auth_client.patch("/v1/orgs/me", json={"brand_color": "#0f172a", "name": "Renamed"})
    assert r.status_code == 200
    body = r.json()
    assert body["brand_color"] == "#0f172a"
    assert body["name"] == "Renamed"


def test_sub_org_requires_agency_plan(auth_client):
    r = auth_client.post("/v1/orgs/children", json={"name": "Client A"})
    assert r.status_code == 403


def test_create_sub_org_when_agency(auth_client, db):
    from app.models.org import Organization
    from app.models.user import User
    user = db.query(User).filter_by(email="owner@example.com").first()
    org = db.get(Organization, user.org_id)
    org.plan = "agency"
    db.commit()

    r = auth_client.post("/v1/orgs/children", json={"name": "Client A"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["parent_org_id"] == user.org_id

    r = auth_client.get("/v1/orgs/children")
    assert any(c["name"] == "Client A" for c in r.json())
