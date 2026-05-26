"""Common FastAPI dependencies — auth, tenant scope, RBAC."""
from __future__ import annotations

from collections.abc import Iterable

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from .db import get_db
from .models.user import User
from .security import decode_token

# Role hierarchy. Higher index = more permission.
ROLES = ("viewer", "approver", "editor", "admin", "owner")


def _rank(role: str) -> int:
    try:
        return ROLES.index(role)
    except ValueError:
        return -1


def current_user(
    authorization: str = Header(default=""),
    db: Session = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    try:
        payload = decode_token(authorization.split(" ", 1)[1])
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Invalid token: {e}") from e
    user = db.get(User, int(payload["sub"]))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user


def current_org_id(user: User = Depends(current_user)) -> int:
    if not user.org_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User has no organisation")
    return user.org_id


def require_role(min_role: str):
    """Dependency factory: rejects users below `min_role`."""
    threshold = _rank(min_role)
    if threshold < 0:
        raise ValueError(f"Unknown role: {min_role}")

    def _dep(user: User = Depends(current_user)) -> User:
        if _rank(user.role) < threshold:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Requires role >= {min_role}")
        return user

    return _dep


def require_any_role(roles: Iterable[str]):
    allowed = set(roles)

    def _dep(user: User = Depends(current_user)) -> User:
        if user.role not in allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Requires one of: {sorted(allowed)}")
        return user

    return _dep
