from app.services import pdf as pdf_svc


def test_analytics_pdf_bytes_are_valid_pdf():
    data = pdf_svc.analytics_report(
        org_name="Acme",
        brand_color="#0f172a",
        days=14,
        rows=[{"platform": "twitter", "impressions": 1000, "likes": 20,
               "comments": 5, "shares": 3, "clicks": 7}],
        top_posts=[{"id": 42, "body": "Hello world from Acme"}],
    )
    assert isinstance(data, (bytes, bytearray))
    assert data[:5] == b"%PDF-"
    # Has an EOF marker
    assert b"%%EOF" in data[-32:]


def test_analytics_pdf_handles_no_rows():
    data = pdf_svc.analytics_report(
        org_name="Empty Co", brand_color="#000000", days=30, rows=[],
    )
    assert data[:5] == b"%PDF-"
