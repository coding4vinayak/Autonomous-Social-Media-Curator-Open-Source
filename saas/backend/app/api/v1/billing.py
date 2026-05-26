"""Stripe Checkout + signed webhook."""
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.billing import Subscription
from ...models.org import Organization
from ...models.user import User
from ...services import billing as billing_svc

router = APIRouter(prefix="/billing", tags=["billing"])


class CheckoutIn(BaseModel):
    plan: str  # starter | pro | agency


@router.get("/me")
def my_subscription(user: User = Depends(current_user), db: Session = Depends(get_db)):
    sub = db.query(Subscription).filter_by(org_id=user.org_id).first()
    if sub:
        return {"plan": sub.plan, "status": sub.status, "period_end": sub.period_end}
    return {"plan": "free", "status": "active", "period_end": None}


@router.post("/checkout")
def checkout(
    payload: CheckoutIn,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    org = db.get(Organization, user.org_id)
    try:
        url = billing_svc.create_checkout(db, org, payload.plan, customer_email=user.email)
    except (RuntimeError, ValueError) as e:
        raise HTTPException(503, str(e)) from e
    return {"checkout_url": url}


@router.post("/webhook", include_in_schema=False)
async def webhook(
    request: Request,
    stripe_signature: str = Header(default="", alias="Stripe-Signature"),
    db: Session = Depends(get_db),
):
    payload = await request.body()
    try:
        event = billing_svc.verify_event(payload, stripe_signature)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(400, f"invalid stripe signature: {e}") from e
    billing_svc.handle_event(db, event)
    return {"received": True}
