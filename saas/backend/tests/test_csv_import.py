import io


def test_csv_import_creates_posts(auth_client):
    # Connect a webhook account to use as a target
    r = auth_client.post("/v1/accounts/", json={
        "platform": "webhook", "handle": "x", "credentials": {"url": "https://example.invalid/h"},
    })
    assert r.status_code == 200
    acct_id = r.json()["id"]

    csv = (
        "body,scheduled_at,account_ids\n"
        f'"Hello world",2099-01-01T10:00:00,{acct_id}\n'
        f'"Second post",2099-01-02T10:00:00,{acct_id}\n'
    )
    r = auth_client.post(
        "/v1/imports/csv",
        files={"file": ("posts.csv", io.BytesIO(csv.encode()), "text/csv")},
    )
    assert r.status_code == 200, r.text
    assert r.json()["created"] == 2

    r = auth_client.get("/v1/posts/")
    assert len(r.json()) >= 2


def test_csv_invalid_account_filtered(auth_client):
    csv = "body,scheduled_at,account_ids\nfoo,2099-01-01T00:00:00,9999\n"
    r = auth_client.post(
        "/v1/imports/csv",
        files={"file": ("p.csv", io.BytesIO(csv.encode()), "text/csv")},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["created"] == 0
    assert any("no valid account_ids" in e["error"] for e in body["errors"])
