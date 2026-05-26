"""Media upload + serving."""
from __future__ import annotations

import os

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ...config import settings
from ...db import get_db
from ...deps import require_role
from ...models.post import MediaAsset
from ...models.user import User
from ...services import media as media_svc
from ...services.audit import record

router = APIRouter(tags=["media"])


@router.post("/v1/media/upload")
async def upload(
    file: UploadFile = File(...),
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    try:
        url, meta = media_svc.save(
            fileobj=file.file, mime=file.content_type or "application/octet-stream",
            original_name=file.filename or "",
        )
    except (ValueError, RuntimeError) as e:
        raise HTTPException(400, str(e)) from e
    asset = MediaAsset(
        org_id=user.org_id,
        kind="video" if (file.content_type or "").startswith("video/") else "image",
        url=url, meta=meta,
    )
    db.add(asset)
    db.flush()
    record(db, org_id=user.org_id, user_id=user.id, action="media.upload",
           entity="media", entity_id=asset.id, data={"mime": file.content_type})
    db.commit()
    return {"id": asset.id, "url": asset.url, "kind": asset.kind}


@router.get("/media/{key}")
def serve(key: str):
    """Local-storage fallback. In prod use S3 with public URLs (no proxying)."""
    if "/" in key or ".." in key:
        raise HTTPException(404, "Not found")
    path = os.path.join(settings.MEDIA_LOCAL_DIR, key)
    if not os.path.isfile(path):
        raise HTTPException(404, "Not found")
    return FileResponse(path)
