"""TOTP 2FA — enable, verify, disable.

Flow:
1. POST /auth/2fa/enable → returns provisioning URI + secret (QR code content)
2. POST /auth/2fa/confirm → user sends a valid TOTP code, we enable 2FA
3. Login now returns `requires_2fa: true` instead of access_token.
   Client calls POST /auth/2fa/login with {email, password, code}.
4. POST /auth/2fa/disable → requires current code to turn off.
"""
from __future__ import annotations

import pyotp
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user
from ...models.user import User
from ...security import create_token, verify_password
from ...services.audit import record

router = APIRouter(prefix="/auth/2fa", tags=["2fa"])


class ConfirmIn(BaseModel):
    code: str


class DisableIn(BaseModel):
    code: str


class LoginIn(BaseModel):
    email: str
    password: str
    code: str


@router.post("/enable")
def enable(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Generate a new TOTP secret. Not yet active until /confirm."""
    if user.totp_enabled:
        raise HTTPException(400, "2FA already enabled")
    secret = pyotp.random_base32()
    user.totp_secret = secret
    db.commit()
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="Social Scheduler")
    return {"secret": secret, "uri": uri}


@router.post("/confirm")
def confirm(payload: ConfirmIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Verify the first code after /enable; activates 2FA."""
    if not user.totp_secret:
        raise HTTPException(400, "Call /enable first")
    if user.totp_enabled:
        raise HTTPException(400, "Already active")
    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(400, "Invalid code")
    user.totp_enabled = True
    record(db, org_id=user.org_id, user_id=user.id, action="2fa.enabled",
           entity="user", entity_id=user.id)
    db.commit()
    return {"ok": True}


@router.post("/disable")
def disable(payload: DisableIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Disable 2FA (requires a valid current code)."""
    if not user.totp_enabled:
        raise HTTPException(400, "2FA not enabled")
    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(400, "Invalid code")
    user.totp_enabled = False
    user.totp_secret = ""
    record(db, org_id=user.org_id, user_id=user.id, action="2fa.disabled",
           entity="user", entity_id=user.id)
    db.commit()
    return {"ok": True}


@router.post("/login")
def login_2fa(payload: LoginIn, db: Session = Depends(get_db)):
    """Second-step login for users with 2FA enabled."""
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    if not user.totp_enabled:
        raise HTTPException(400, "2FA not enabled for this user")
    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(401, "Invalid 2FA code")
    return {"access_token": create_token(str(user.id), {"org_id": user.org_id}), "token_type": "bearer"}
