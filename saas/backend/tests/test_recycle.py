from datetime import datetime, timedelta

from app.models.org import Organization
from app.models.post import Post
from app.models.schedule import RecycleRule
from app.models.user import User
from app.services.recycle import run_once


def test_recycle_creates_drafts(db):
    org = Organization(name="O", slug="o-recycle")
    db.add(org)
    db.flush()
    user = User(org_id=org.id, email="u-recycle@x.com", password_hash="x", role="owner")
    db.add(user)
    db.flush()
    db.add(Post(
        org_id=org.id, author_id=user.id, body="Evergreen",
        category="evergreen", status="published",
        created_at=datetime.utcnow() - timedelta(days=60),
    ))
    db.add(RecycleRule(org_id=org.id, category="evergreen", cadence_days=30, active=True))
    db.commit()

    n = run_once()
    assert n >= 1
    drafts = db.query(Post).filter_by(org_id=org.id, status="draft").count()
    assert drafts >= 1
