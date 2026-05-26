def test_api_key_lifecycle(auth_client):
    r = auth_client.post("/v1/api-keys/", json={"name": "ci-bot"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["key"].startswith("sk_")
    assert data["last_four"] == data["key"][-4:]

    r = auth_client.get("/v1/api-keys/")
    assert r.status_code == 200
    assert any(k["name"] == "ci-bot" for k in r.json())
    # Raw key never returned in list
    assert all("key" not in k for k in r.json())

    key_id = data["id"]
    r = auth_client.delete(f"/v1/api-keys/{key_id}")
    assert r.status_code == 200
    # Revoked keys hidden
    r = auth_client.get("/v1/api-keys/")
    assert all(k["id"] != key_id for k in r.json())
