"""Bulk CSV import of scheduled posts.

CSV columns: body,scheduled_at,account_ids
- account_ids is `;`-separated integers
- scheduled_at is ISO-8601 (UTC)
"""
from __future__ import annotations

import csv
import io
from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import require_role
from ...models.account import SocialAccount
from ...models.post import Post, PostTarget
from ...models.user import User
from ...services.audit import record

router = APIRouter(prefix="/imports", tags=["imports"])

MAX_ROWS = 1000


@router.post("/csv")
async def import_csv(
    file: UploadFile = File(...),
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    raw = (await file.read()).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    if not reader.fieldnames or "body" not in reader.fieldnames:
        raise HTTPException(400, "CSV must have a 'body' column")

    valid_account_ids = {
        a.id for a in db.query(SocialAccount.id).filter_by(org_id=user.org_id).all()
    }

    created = 0
    errors: list[dict] = []
    for i, row in enumerate(reader, start=2):  # row 2 is first data row
        if i - 1 > MAX_ROWS:
            errors.append({"row": i, "error": "limit reached"})
            break
        body = (row.get("body") or "").strip()
        if not body:
            continue
        try:
            sched = datetime.fromisoformat(row["scheduled_at"]) if row.get("scheduled_at") else None
        except ValueError:
            errors.append({"row": i, "error": "invalid scheduled_at"})
            continue
        ids = [
            int(x) for x in (row.get("account_ids") or "").split(";")
            if x.strip().isdigit()
        ]
        ids = [a for a in ids if a in valid_account_ids]
        if not ids:
            errors.append({"row": i, "error": "no valid account_ids"})
            continue
        post = Post(
            org_id=user.org_id, author_id=user.id, body=body,
            status="scheduled" if sched else "draft", category="import", tags=["csv"],
        )
        db.add(post)
        db.flush()
        for aid in ids:
            db.add(PostTarget(
                post_id=post.id, account_id=aid, body=body, scheduled_at=sched,
                status="scheduled" if sched else "draft",
            ))
        created += 1
    record(db, org_id=user.org_id, user_id=user.id, action="import.csv",
           entity="post", data={"created": created, "errors": len(errors)})
    db.commit()
    return {"created": created, "errors": errors}
