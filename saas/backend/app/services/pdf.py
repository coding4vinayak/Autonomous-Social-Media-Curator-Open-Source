"""PDF report generation — pure-Python via fpdf2.

Deliberately minimal: a 1-page analytics summary, branded with the org's name
and brand color. No external font files required.
"""
from __future__ import annotations

import io
from collections.abc import Iterable, Mapping
from datetime import datetime

from fpdf import FPDF


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = (hex_color or "#0f172a").lstrip("#")
    if len(h) != 6:
        h = "0f172a"
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def analytics_report(
    *,
    org_name: str,
    brand_color: str,
    days: int,
    rows: Iterable[Mapping],
    top_posts: Iterable[Mapping] = (),
) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    r, g, b = _hex_to_rgb(brand_color)

    # Header bar
    pdf.set_fill_color(r, g, b)
    pdf.rect(0, 0, 210, 18, "F")
    pdf.set_xy(10, 5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, org_name or "Workspace", ln=1)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(10, 11)
    pdf.cell(0, 5, f"Analytics report - last {days} days", ln=1)

    # Body
    pdf.set_text_color(15, 23, 42)
    pdf.set_xy(10, 28)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Summary by platform", ln=1)

    # Table header
    pdf.set_fill_color(241, 245, 249)
    pdf.set_text_color(71, 85, 105)
    pdf.set_font("Helvetica", "B", 9)
    headers = ["Platform", "Impressions", "Likes", "Comments", "Shares", "Clicks"]
    widths = [40, 30, 22, 28, 22, 22]
    for h, w in zip(headers, widths, strict=True):
        pdf.cell(w, 7, h, border=0, align="L", fill=True)
    pdf.ln()

    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "", 9)
    total = {"impressions": 0, "likes": 0, "comments": 0, "shares": 0, "clicks": 0}
    for row in rows:
        for h, w in zip(headers, widths, strict=True):
            key = h.lower()
            value = str(row.get(key, "-"))
            if key in total and isinstance(row.get(key), (int, float)):
                total[key] += int(row[key])
            pdf.cell(w, 6, value, border="B")
        pdf.ln()

    # Totals row
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(widths[0], 7, "Total", border="T")
    for k, w in zip(("impressions", "likes", "comments", "shares", "clicks"), widths[1:], strict=True):
        pdf.cell(w, 7, f"{total[k]:,}", border="T")
    pdf.ln()

    # Top posts (if provided)
    if top_posts:
        pdf.ln(8)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, "Top posts", ln=1)
        pdf.set_font("Helvetica", "", 9)
        for p in top_posts:
            line = f"#{p.get('id', '')} - {(p.get('body') or '')[:90]}"
            pdf.multi_cell(0, 5, line)

    # Footer
    pdf.set_y(-15)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 8, f"Generated {datetime.utcnow().isoformat(timespec='minutes')}Z", align="C")

    out = pdf.output(dest="S")
    return bytes(out) if isinstance(out, (bytes, bytearray)) else out.encode("latin-1")  # fpdf2 returns str in some versions


def to_buffer(data: bytes) -> io.BytesIO:
    return io.BytesIO(data)
