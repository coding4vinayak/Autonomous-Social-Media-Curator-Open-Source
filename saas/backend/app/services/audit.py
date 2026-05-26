"""Audit logging helper."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from ..models.audit import AuditLog


def record(
    db: Session,
    *,
    org_id: int | None,
    user_id: int | None,
    action: str,
    entity: str,
    entity_id: int | None = None,
    ip: str = "",
    data: dict[str, Any] | None = None,
) -> AuditLog:
    row = AuditLog(
        org_id=org_id,
        user_id=user_id,
        action=action,
        entity=entity,
        entity_id=entity_id,
        ip=ip,
        data=data or {},
    )
    db.add(row)
    return row
