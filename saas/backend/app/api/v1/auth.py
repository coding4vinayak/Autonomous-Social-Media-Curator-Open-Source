"""Sign-up / sign-in + email verification + password reset."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from ...config import settings
from ...crypto import random_token
from ...db import get_db
from ...deps import current_user
from ...models.auth_tokens import VerificationToken
from ...models.org import Organization
from ...models.user import User
from ...security import create_token, hash_password, verify_password
from ...services import email as email_svc
from ...services.audit import record

router = APIRouter(prefix="/auth", tags=["auth"])

VERIFY_TTL = timedelta(days=2)
RESET_TTL = timedelta(hours=1)


class SignupIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    org_name: str = Field(min_length=2, max_length=120)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MeOut(BaseModel):
    id: int
    email: str
    name: str
    role: str
    org_id: int | None
    email_verified: bool


class ForgotIn(BaseModel):
    email: EmailStr


class ResetIn(BaseModel):
    token: str
    password: str = Field(min_length=8)


class VerifyIn(BaseModel):
    token: str


def _issue_token(db: Session, user: User, kind: str, ttl: timedelta) -> str:
    tok = VerificationToken(
        user_id=user.id, kind=kind, token=random_token(32),
        expires_at=datetime.utcnow() + ttl,
    )
    db.add(tok)
    db.flush()
    return tok.token


@router.post("/signup", response_model=TokenOut)
def signup(payload: SignupIn, db: Session = Depends(get_db)) -> TokenOut:
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(409, "Email already registered")
    slug_base = payload.org_name.lower().replace(" ", "-")[:120]
    slug = slug_base
    n = 1
    while db.query(Organization).filter_by(slug=slug).first():
        n += 1
        slug = f"{slug_base}-{n}"
    org = Organization(name=payload.org_name, slug=slug)
    db.add(org)
    db.flush()
    user = User(email=payload.email, password_hash=hash_password(payload.password),
                org_id=org.id, role="owner")
    db.add(user)
    db.flush()

    # Send verification email
    token = _issue_token(db, user, "email_verify", VERIFY_TTL)
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    try:
        email_svc.send_verification(to=user.email, link=link)
    except Exception:  # noqa: BLE001
        pass  # don't fail signup on email outage

    record(db, org_id=org.id, user_id=user.id, action="user.signup",
           entity="user", entity_id=user.id)
    db.commit()
    return TokenOut(access_token=create_token(str(user.id), {"org_id": org.id}))


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    if user.totp_enabled:
        # Don't issue a token yet — client must call /auth/2fa/login with code.
        return JSONResponse(
            status_code=200,
            content={"requires_2fa": True, "message": "Submit code via /auth/2fa/login"},
        )
    return TokenOut(access_token=create_token(str(user.id), {"org_id": user.org_id}))


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(current_user)) -> MeOut:
    return MeOut(
        id=user.id, email=user.email, name=user.name, role=user.role,
        org_id=user.org_id, email_verified=user.email_verified,
    )


@router.post("/verify-email")
def verify_email(payload: VerifyIn, db: Session = Depends(get_db)):
    tok = db.query(VerificationToken).filter_by(
        token=payload.token, kind="email_verify", used_at=None,
    ).first()
    if not tok or tok.expires_at < datetime.utcnow():
        raise HTTPException(400, "Token invalid or expired")
    user = db.get(User, tok.user_id)
    if user:
        user.email_verified = True
    tok.used_at = datetime.utcnow()
    db.commit()
    return {"ok": True}


@router.post("/forgot-password")
def forgot_password(payload: ForgotIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=payload.email).first()
    # Always 200 — don't leak whether email exists.
    if user:
        token = _issue_token(db, user, "password_reset", RESET_TTL)
        link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        try:
            email_svc.send_password_reset(to=user.email, link=link)
        except Exception:  # noqa: BLE001
            pass
        db.commit()
    return {"ok": True}


@router.post("/reset-password")
def reset_password(payload: ResetIn, db: Session = Depends(get_db)):
    tok = db.query(VerificationToken).filter_by(
        token=payload.token, kind="password_reset", used_at=None,
    ).first()
    if not tok or tok.expires_at < datetime.utcnow():
        raise HTTPException(400, "Token invalid or expired")
    user = db.get(User, tok.user_id)
    if not user:
        raise HTTPException(404, "User not found")
    user.password_hash = hash_password(payload.password)
    tok.used_at = datetime.utcnow()
    record(db, org_id=user.org_id, user_id=user.id, action="user.password_reset",
           entity="user", entity_id=user.id)
    db.commit()
    return {"ok": True}
