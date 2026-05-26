"""Link-in-bio pages — Later-style mini-site, one or many per workspace."""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.feeds import BioLink, BioPage
from ...models.user import User

router = APIRouter(tags=["bio"])

SLUG_RE = re.compile(r"^[a-z0-9-]{3,64}$")


class PageIn(BaseModel):
    slug: str = Field(min_length=3, max_length=64)
    title: str = Field(min_length=1, max_length=120)
    bio: str = ""
    avatar_url: str = ""
    theme: str = "light"


class LinkIn(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    url: HttpUrl
    position: int = 0


# ---- Authenticated management -------------------------------------------- #
@router.get("/v1/bio/", tags=["bio"])
def list_pages(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(BioPage).filter_by(org_id=user.org_id).all()


@router.post("/v1/bio/", tags=["bio"])
def create_page(
    payload: PageIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    if not SLUG_RE.match(payload.slug):
        raise HTTPException(400, "Slug must be 3-64 chars, lowercase letters/digits/dashes")
    if db.query(BioPage).filter_by(slug=payload.slug).first():
        raise HTTPException(409, "Slug taken")
    page = BioPage(org_id=user.org_id, **payload.model_dump())
    db.add(page)
    db.commit()
    db.refresh(page)
    return page


@router.post("/v1/bio/{page_id}/links", tags=["bio"])
def add_link(
    page_id: int,
    payload: LinkIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    page = db.query(BioPage).filter_by(id=page_id, org_id=user.org_id).first()
    if not page:
        raise HTTPException(404, "Not found")
    link = BioLink(page_id=page.id, label=payload.label, url=str(payload.url), position=payload.position)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


@router.delete("/v1/bio/{page_id}/links/{link_id}", tags=["bio"])
def remove_link(
    page_id: int,
    link_id: int,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    page = db.query(BioPage).filter_by(id=page_id, org_id=user.org_id).first()
    if not page:
        raise HTTPException(404, "Not found")
    link = db.query(BioLink).filter_by(id=link_id, page_id=page.id).first()
    if not link:
        raise HTTPException(404, "Not found")
    db.delete(link)
    db.commit()
    return {"ok": True}


# ---- Public, unauthenticated --------------------------------------------- #
@router.get("/p/{slug}", tags=["public"])
def public_page(slug: str, db: Session = Depends(get_db)):
    page = db.query(BioPage).filter_by(slug=slug, published=True).first()
    if not page:
        raise HTTPException(404, "Not found")
    links = (
        db.query(BioLink)
        .filter_by(page_id=page.id)
        .order_by(BioLink.position, BioLink.id)
        .all()
    )
    return {
        "slug": page.slug,
        "title": page.title,
        "bio": page.bio,
        "avatar_url": page.avatar_url,
        "theme": page.theme,
        "links": [{"id": link.id, "label": link.label, "url": link.url} for link in links],
    }


@router.get("/p/{slug}/click/{link_id}", tags=["public"])
def click(slug: str, link_id: int, db: Session = Depends(get_db)):
    from fastapi.responses import RedirectResponse

    page = db.query(BioPage).filter_by(slug=slug, published=True).first()
    if not page:
        raise HTTPException(404, "Not found")
    link = db.query(BioLink).filter_by(id=link_id, page_id=page.id).first()
    if not link:
        raise HTTPException(404, "Not found")
    link.clicks = (link.clicks or 0) + 1
    db.commit()
    return RedirectResponse(link.url, status_code=302)
