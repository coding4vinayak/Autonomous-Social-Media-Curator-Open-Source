"""Team management — list members, invite by email, accept invitations."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from ...config import settings
from ...crypto import random_token
from ...db import get_db
from ...deps import current_user, require_role
from ...models.auth_tokens import Invitation
from ...models.org import Organization
from ...models.user import User
from ...security import create_token, hash_password
from ...services import email as email_svc
from ...services.audit import record

router = APIRouter(prefix="/team", tags=["team"])


class InviteIn(BaseModel):
    email: EmailStr
    role: str = "editor"  # editor | viewer | approver | admin


class AcceptIn(BaseModel):
    token: str
    name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8)


class MemberOut(BaseModel):
    id: int
    email: str
    name: str
    role: str
    email_verified: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=list[MemberOut])
def members(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(User).filter_by(org_id=user.org_id).order_by(User.id).all()


@router.post("/invite")
def invite(
    payload: InviteIn,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    if payload.role not in ("viewer", "approver", "editor", "admin"):
        raise HTTPException(400, "Invalid role")
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(409, "User already exists")
    inv = Invitation(
        org_id=user.org_id,
        invited_by=user.id,
        email=payload.email,
        role=payload.role,
        token=random_token(24),
        expires_at=datetime.utcnow() + timedelta(days=7),
    )
    db.add(inv)
    db.flush()
    org = db.get(Organization, user.org_id)
    link = f"{settings.FRONTEND_URL}/invite/{inv.token}"
    email_svc.send_invitation(to=payload.email, inviter=user.name or user.email, org=org.name, link=link)
    record(db, org_id=user.org_id, user_id=user.id, action="team.invite",
           entity="invitation", entity_id=inv.id, data={"email": payload.email, "role": payload.role})
    db.commit()
    return {"invitation_id": inv.id}


@router.post("/accept")
def accept(payload: AcceptIn, db: Session = Depends(get_db)):
    inv = db.query(Invitation).filter_by(token=payload.token, accepted=False).first()
    if not inv or inv.expires_at < datetime.utcnow():
        raise HTTPException(400, "Invitation invalid or expired")
    if db.query(User).filter_by(email=inv.email).first():
        raise HTTPException(409, "User already exists with this email")
    user = User(
        org_id=inv.org_id,
        email=inv.email,
        password_hash=hash_password(payload.password),
        name=payload.name,
        role=inv.role,
        email_verified=True,  # invite implies trust
    )
    db.add(user)
    db.flush()
    inv.accepted = True
    record(db, org_id=inv.org_id, user_id=user.id, action="team.accept",
           entity="user", entity_id=user.id)
    db.commit()
    return {"access_token": create_token(str(user.id), {"org_id": user.org_id})}


@router.delete("/members/{user_id}")
def remove_member(
    user_id: int,
    actor: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    if user_id == actor.id:
        raise HTTPException(400, "Cannot remove yourself")
    target = db.query(User).filter_by(id=user_id, org_id=actor.org_id).first()
    if not target:
        raise HTTPException(404, "Not found")
    if target.role == "owner":
        raise HTTPException(400, "Cannot remove owner")
    record(db, org_id=actor.org_id, user_id=actor.id, action="team.remove",
           entity="user", entity_id=user_id)
    db.delete(target)
    db.commit()
    return {"ok": True}
