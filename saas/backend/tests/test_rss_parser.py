from app.services.rss import _parse, _render

RSS = """<?xml version="1.0"?><rss><channel>
<item><guid>g1</guid><title>Hello</title><link>https://x.com/1</link>
<description>Body &lt;b&gt;here&lt;/b&gt;</description></item>
<item><guid>g2</guid><title>World</title><link>https://x.com/2</link>
<description>Second</description></item>
</channel></rss>"""


def test_parse_rss():
    items = _parse(RSS)
    assert len(items) == 2
    assert items[0]["guid"] == "g1"
    assert items[0]["link"] == "https://x.com/1"


def test_template_rendering():
    items = _parse(RSS)
    out = _render("{title} -> {link}", items[0])
    assert out == "Hello -> https://x.com/1"


def test_invalid_xml_returns_empty():
    assert _parse("<not xml") == []
