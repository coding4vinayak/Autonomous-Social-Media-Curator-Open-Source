"""Generic OAuth start/callback handler — works for any adapter implementing oauth_*."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ...config import settings
from ...db import get_db
from ...deps import require_role
from ...models.account import SocialAccount
from ...models.user import User
from ...platforms import REGISTRY
from ...services import oauth as oauth_svc

router = APIRouter(prefix="/oauth", tags=["oauth"])


def _redirect_uri(platform: str) -> str:
    return f"{settings.API_URL}/v1/oauth/{platform}/callback"


@router.get("/{platform}/start")
def start(
    platform: str,
    user: User = Depends(require_role("editor")),
):
    adapter = REGISTRY.get(platform)
    if not adapter:
        raise HTTPException(404, f"Unknown platform '{platform}'")
    state = oauth_svc.issue_state(org_id=user.org_id, user_id=user.id, platform=platform)
    try:
        url = adapter.oauth_start_url(redirect_uri=_redirect_uri(platform), state=state)
    except NotImplementedError as e:
        raise HTTPException(400, f"{platform} does not support OAuth — connect with credentials directly") from e
    return RedirectResponse(url)


@router.get("/{platform}/callback")
def callback(
    platform: str,
    code: str,
    state: str,
    request: Request,
    db: Session = Depends(get_db),
):
    adapter = REGISTRY.get(platform)
    if not adapter:
        raise HTTPException(404, f"Unknown platform '{platform}'")
    ctx = oauth_svc.consume_state(state)
    if not ctx or ctx["platform"] != platform:
        raise HTTPException(400, "Invalid or expired state")
    creds = adapter.oauth_callback(code=code, redirect_uri=_redirect_uri(platform))
    acct = SocialAccount(
        org_id=ctx["org_id"],
        platform=platform,
        handle=creds.get("handle") or creds.get("username") or "connected",
    )
    acct.set_credentials(creds)
    db.add(acct)
    db.commit()
    return RedirectResponse(f"{settings.FRONTEND_URL}/accounts?connected={platform}")
