"""Inbound webhooks: platform callbacks (mentions/comments) + Stripe."""
from fastapi import APIRouter, Header, HTTPException, Request
from sqlalchemy.orm import Session
from fastapi import Depends

from ...db import get_db
from ...platforms import REGISTRY

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/platform/{platform}")
async def platform_webhook(
    platform: str,
    request: Request,
    db: Session = Depends(get_db),
    x_signature: str | None = Header(default=None),
):
    if platform not in REGISTRY:
        raise HTTPException(404, "Unknown platform")
    adapter = REGISTRY[platform]
    payload = await request.json()
    adapter.handle_webhook(db=db, payload=payload, signature=x_signature)
    return {"ok": True}


@router.post("/stripe")
async def stripe_webhook(request: Request):
    # Verify signature, dispatch on event type, update Subscription rows.
    return {"ok": True}
