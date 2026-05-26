"""Sign-up / sign-in. Owner of a new org is auto-created on signup."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user
from ...models.org import Organization
from ...models.user import User
from ...security import create_token, hash_password, verify_password
from ...services.audit import record

router = APIRouter(prefix="/auth", tags=["auth"])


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
    record(db, org_id=org.id, user_id=user.id, action="user.signup", entity="user", entity_id=user.id)
    db.commit()
    return TokenOut(access_token=create_token(str(user.id), {"org_id": org.id}))


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenOut(access_token=create_token(str(user.id), {"org_id": user.org_id}))


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(current_user)) -> MeOut:
    return MeOut(id=user.id, email=user.email, name=user.name, role=user.role, org_id=user.org_id)
