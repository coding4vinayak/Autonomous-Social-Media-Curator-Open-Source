"""Sign-up / sign-in. Owner of a new org is auto-created on signup."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from ...db import get_db
from ...models.org import Organization
from ...models.user import User
from ...security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupIn(BaseModel):
    email: EmailStr
    password: str
    org_name: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/signup", response_model=TokenOut)
def signup(payload: SignupIn, db: Session = Depends(get_db)) -> TokenOut:
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(409, "Email already registered")
    org = Organization(name=payload.org_name, slug=payload.org_name.lower().replace(" ", "-"))
    db.add(org)
    db.flush()
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        org_id=org.id,
        role="owner",
    )
    db.add(user)
    db.commit()
    return TokenOut(access_token=create_token(str(user.id), {"org_id": org.id}))


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenOut(access_token=create_token(str(user.id), {"org_id": user.org_id}))
