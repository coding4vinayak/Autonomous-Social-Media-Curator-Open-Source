"""RSS / Atom poller — schedules new entries as posts."""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from xml.etree import ElementTree as ET

import httpx

from .. import db as _db
from ..models.account import SocialAccount
from ..models.feeds import RSSFeed
from ..models.post import Post, PostTarget

log = logging.getLogger("rss")

NS = {"atom": "http://www.w3.org/2005/Atom"}


def _parse(xml: str) -> list[dict]:
    """Return entries as {guid, title, link, summary, published}."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return []
    items: list[dict] = []
    # RSS 2.0
    for item in root.findall(".//item"):
        items.append({
            "guid": (item.findtext("guid") or item.findtext("link") or "").strip(),
            "title": (item.findtext("title") or "").strip(),
            "link": (item.findtext("link") or "").strip(),
            "summary": (item.findtext("description") or "").strip(),
        })
    # Atom
    for entry in root.findall(".//atom:entry", NS):
        link_el = entry.find("atom:link", NS)
        link = link_el.get("href", "") if link_el is not None else ""
        items.append({
            "guid": (entry.findtext("atom:id", default="", namespaces=NS) or link).strip(),
            "title": (entry.findtext("atom:title", default="", namespaces=NS) or "").strip(),
            "link": link,
            "summary": (entry.findtext("atom:summary", default="", namespaces=NS) or "").strip(),
        })
    return items


_TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(s: str) -> str:
    return _TAG_RE.sub("", s).strip()


def _render(template: str, entry: dict) -> str:
    return template.format(
        title=entry.get("title", ""),
        link=entry.get("link", ""),
        summary=_strip_html(entry.get("summary", ""))[:280],
    )


def poll_one(db, feed: RSSFeed) -> int:
    try:
        with httpx.Client(timeout=20, follow_redirects=True) as c:
            r = c.get(feed.url)
            r.raise_for_status()
    except httpx.HTTPError as e:
        log.warning("rss fetch failed %s: %s", feed.url, e)
        return 0
    entries = _parse(r.text)
    if not entries:
        return 0
    created = 0
    for entry in entries:
        if not entry.get("guid"):
            continue
        if feed.last_seen_guid and entry["guid"] == feed.last_seen_guid:
            break  # caught up
        body = _render(feed.template or "{title}\n\n{link}", entry)
        post = Post(
            org_id=feed.org_id, author_id=0, body=body,
            status="pending_approval" if feed.require_approval else "scheduled",
            category="rss", tags=["rss"], meta={"feed_id": feed.id, "guid": entry["guid"]},
        )
        db.add(post)
        db.flush()
        for acct_id in feed.target_account_ids or []:
            acct = db.query(SocialAccount).filter_by(id=acct_id, org_id=feed.org_id).first()
            if not acct:
                continue
            db.add(PostTarget(
                post_id=post.id, account_id=acct.id, body=body,
                scheduled_at=datetime.utcnow() + timedelta(minutes=5),
                status="draft" if feed.require_approval else "scheduled",
            ))
        created += 1
    if entries:
        feed.last_seen_guid = entries[0]["guid"]
    feed.last_polled_at = datetime.utcnow()
    return created


def run_once() -> int:
    total = 0
    with _db.SessionLocal() as db:
        for feed in db.query(RSSFeed).filter_by(active=True).all():
            total += poll_one(db, feed)
        db.commit()
    return total
