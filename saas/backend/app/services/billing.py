"""Stripe Checkout + webhook helpers."""
from __future__ import annotations

import logging

import stripe
from sqlalchemy.orm import Session

from ..config import settings
from ..models.billing import Subscription
from ..models.org import Organization

log = logging.getLogger("billing")

if settings.STRIPE_SECRET_KEY:
    stripe.api_key = settings.STRIPE_SECRET_KEY


PRICE_BY_PLAN = {
    "starter": "STRIPE_PRICE_STARTER",
    "pro": "STRIPE_PRICE_PRO",
    "agency": "STRIPE_PRICE_AGENCY",
}


def create_checkout(db: Session, org: Organization, plan: str, customer_email: str) -> str:
    if not settings.STRIPE_SECRET_KEY:
        raise RuntimeError("Stripe not configured")
    price_env = PRICE_BY_PLAN.get(plan)
    if not price_env:
        raise ValueError(f"Unknown plan {plan}")
    price_id = getattr(settings, price_env)
    if not price_id:
        raise RuntimeError(f"{price_env} not set")
    sub = db.query(Subscription).filter_by(org_id=org.id).first()
    customer = sub.stripe_customer_id if sub else ""
    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=f"{settings.FRONTEND_URL}/billing?ok=1",
        cancel_url=f"{settings.FRONTEND_URL}/billing?cancelled=1",
        customer=customer or None,
        customer_email=customer_email if not customer else None,
        client_reference_id=str(org.id),
        allow_promotion_codes=True,
    )
    return session.url


def verify_event(payload: bytes, sig: str) -> dict:
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise RuntimeError("Stripe webhook secret not configured")
    return stripe.Webhook.construct_event(
        payload=payload, sig_header=sig, secret=settings.STRIPE_WEBHOOK_SECRET
    )


def handle_event(db: Session, event: dict) -> None:
    """Persist subscription state changes."""
    etype = event.get("type", "")
    obj = event["data"]["object"]
    org_id = int(obj.get("client_reference_id") or obj.get("metadata", {}).get("org_id") or 0) or None
    if not org_id and obj.get("customer"):
        sub = db.query(Subscription).filter_by(stripe_customer_id=obj["customer"]).first()
        if sub:
            org_id = sub.org_id
    if not org_id:
        log.info("stripe event without org_id: %s", etype)
        return
    sub = db.query(Subscription).filter_by(org_id=org_id).first()
    if not sub:
        sub = Subscription(org_id=org_id)
        db.add(sub)
    if etype in ("checkout.session.completed", "customer.subscription.created", "customer.subscription.updated"):
        sub.stripe_customer_id = obj.get("customer", sub.stripe_customer_id)
        sub.stripe_subscription_id = obj.get("subscription") or obj.get("id", sub.stripe_subscription_id)
        items = (obj.get("items") or {}).get("data") or []
        if items:
            price = (items[0].get("price") or {}).get("id", "")
            for plan, env_name in PRICE_BY_PLAN.items():
                if getattr(settings, env_name) == price:
                    sub.plan = plan
                    break
        sub.status = obj.get("status", "active")
    elif etype == "customer.subscription.deleted":
        sub.status = "canceled"
        sub.plan = "free"
    db.commit()
