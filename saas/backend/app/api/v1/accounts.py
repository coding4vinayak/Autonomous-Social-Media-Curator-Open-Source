"""Connected social profiles. Connect/list/disconnect per platform."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id, require_role
from ...models.account import SocialAccount
from ...models.user import User
from ...platforms import REGISTRY
from ...services.audit import record

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountOut(BaseModel):
    id: int
    platform: str
    handle: str
    display_name: str
    status: str

    class Config:
        from_attributes = True


class ConnectIn(BaseModel):
    platform: str
    handle: str
    credentials: dict = {}


@router.get("/", response_model=list[AccountOut])
def list_accounts(org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    return db.query(SocialAccount).filter_by(org_id=org_id).all()


@router.get("/platforms")
def supported_platforms() -> list[dict]:
    return [
        {
            "key": k,
            "name": v.display_name,
            "max_chars": v.max_chars,
            "supports_threads": v.supports_threads,
            "supports_image": v.supports_image,
            "supports_video": v.supports_video,
            "needs_app_review": v.needs_app_review,
        }
        for k, v in REGISTRY.items()
    ]


@router.post("/", response_model=AccountOut)
def connect(
    payload: ConnectIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    if payload.platform not in REGISTRY:
        raise HTTPException(400, f"Unknown platform '{payload.platform}'")
    acct = SocialAccount(org_id=user.org_id, platform=payload.platform, handle=payload.handle)
    acct.set_credentials(payload.credentials)
    db.add(acct)
    db.flush()
    record(db, org_id=user.org_id, user_id=user.id, action="account.connect",
           entity="social_account", entity_id=acct.id, data={"platform": payload.platform})
    db.commit()
    db.refresh(acct)
    return acct


@router.delete("/{account_id}")
def disconnect(
    account_id: int,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    acct = db.query(SocialAccount).filter_by(id=account_id, org_id=user.org_id).first()
    if not acct:
        raise HTTPException(404, "Not found")
    record(db, org_id=user.org_id, user_id=user.id, action="account.disconnect",
           entity="social_account", entity_id=acct.id)
    db.delete(acct)
    db.commit()
    return {"ok": True}
