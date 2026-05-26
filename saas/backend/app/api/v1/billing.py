"""Stripe-backed billing. Skeleton: checkout session + subscription read."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...config import settings
from ...db import get_db
from ...deps import current_org_id
from ...models.billing import Subscription

router = APIRouter(prefix="/billing", tags=["billing"])


class CheckoutIn(BaseModel):
    plan: str  # starter | pro | agency


@router.get("/me")
def my_subscription(org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    sub = db.query(Subscription).filter_by(org_id=org_id).first()
    return sub or {"plan": "free", "status": "active"}


@router.post("/checkout")
def checkout(payload: CheckoutIn, org_id: int = Depends(current_org_id)):
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(503, "Stripe not configured")
    # Implementation: stripe.checkout.Session.create(...) → return url.
    # Skeleton returns a stub URL so the FE flow is testable.
    return {"checkout_url": f"{settings.API_URL}/billing/stub/{payload.plan}/{org_id}"}
