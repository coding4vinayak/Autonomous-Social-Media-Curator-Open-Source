"""Common FastAPI dependencies (current user + tenant scoping)."""
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from .db import get_db
from .models.user import User
from .security import decode_token


def current_user(
    authorization: str = Header(default=""),
    db: Session = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    try:
        payload = decode_token(authorization.split(" ", 1)[1])
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Invalid token: {e}")
    user = db.get(User, int(payload["sub"]))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user


def current_org_id(user: User = Depends(current_user)) -> int:
    if not user.org_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User has no organisation")
    return user.org_id
