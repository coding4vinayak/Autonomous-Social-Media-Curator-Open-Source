def test_analytics_pdf_download(auth_client):
    r = auth_client.get("/v1/reports/analytics.pdf?days=30")
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == "application/pdf"
    body = r.content
    # PDF starts with %PDF- magic header
    assert body[:5] == b"%PDF-"
    # Disposition tells the browser to download
    assert "attachment" in r.headers["content-disposition"]
