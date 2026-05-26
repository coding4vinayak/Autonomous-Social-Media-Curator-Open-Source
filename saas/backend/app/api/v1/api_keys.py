"""Personal Access Tokens (alternative to JWT for scripted access)."""
from __future__ import annotations

import hashlib
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ...crypto import random_token
from ...db import get_db
from ...deps import current_user, require_role
from ...models.auth_tokens import ApiKey
from ...models.user import User
from ...services.audit import record

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class CreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)


def _hash(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


@router.get("/")
def list_keys(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(ApiKey).filter_by(user_id=user.id, revoked_at=None).all()
    return [
        {
            "id": k.id, "name": k.name, "last_four": k.last_four,
            "created_at": k.created_at, "last_used_at": k.last_used_at,
        }
        for k in rows
    ]


@router.post("/")
def create_key(
    payload: CreateIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    raw = f"sk_{random_token(32)}"
    key = ApiKey(
        org_id=user.org_id, user_id=user.id, name=payload.name,
        key_hash=_hash(raw), last_four=raw[-4:],
    )
    db.add(key)
    db.flush()
    record(db, org_id=user.org_id, user_id=user.id, action="api_key.create",
           entity="api_key", entity_id=key.id)
    db.commit()
    # The raw value is shown ONCE — never stored.
    return {"id": key.id, "name": key.name, "key": raw, "last_four": key.last_four}


@router.delete("/{key_id}")
def revoke(
    key_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    key = db.query(ApiKey).filter_by(id=key_id, user_id=user.id).first()
    if not key:
        raise HTTPException(404, "Not found")
    key.revoked_at = datetime.utcnow()
    record(db, org_id=user.org_id, user_id=user.id, action="api_key.revoke",
           entity="api_key", entity_id=key.id)
    db.commit()
    return {"ok": True}
