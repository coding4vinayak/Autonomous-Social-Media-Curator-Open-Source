"""Organisation profile + agency / sub-org management."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.org import Organization
from ...models.user import User
from ...services.audit import record

router = APIRouter(prefix="/orgs", tags=["orgs"])


class OrgOut(BaseModel):
    id: int
    name: str
    slug: str
    plan: str
    parent_org_id: int | None
    brand_logo_url: str
    brand_color: str

    class Config:
        from_attributes = True


class UpdateIn(BaseModel):
    name: str | None = None
    brand_logo_url: str | None = None
    brand_color: str | None = None


class CreateChildIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)


@router.get("/me", response_model=OrgOut)
def get_org(user: User = Depends(current_user), db: Session = Depends(get_db)):
    org = db.get(Organization, user.org_id)
    if not org:
        raise HTTPException(404, "Not found")
    return org


@router.patch("/me", response_model=OrgOut)
def update_org(
    payload: UpdateIn,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    org = db.get(Organization, user.org_id)
    if not org:
        raise HTTPException(404, "Not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(org, k, v)
    record(db, org_id=org.id, user_id=user.id, action="org.update", entity="org",
           entity_id=org.id, data=payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(org)
    return org


@router.get("/children", response_model=list[OrgOut])
def list_children(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Agency-mode: workspaces this org owns."""
    return db.query(Organization).filter_by(parent_org_id=user.org_id).all()


@router.post("/children", response_model=OrgOut)
def create_child(
    payload: CreateChildIn,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    parent = db.get(Organization, user.org_id)
    if parent and parent.plan != "agency":
        raise HTTPException(403, "Sub-organisations require the agency plan")
    slug_base = payload.name.lower().replace(" ", "-")[:120]
    slug = slug_base
    n = 1
    while db.query(Organization).filter_by(slug=slug).first():
        n += 1
        slug = f"{slug_base}-{n}"
    child = Organization(name=payload.name, slug=slug, parent_org_id=user.org_id, plan="free")
    db.add(child)
    db.flush()
    record(db, org_id=user.org_id, user_id=user.id, action="org.create_child",
           entity="org", entity_id=child.id)
    db.commit()
    db.refresh(child)
    return child
