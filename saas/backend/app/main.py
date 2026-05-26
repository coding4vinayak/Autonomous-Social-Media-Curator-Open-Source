"""FastAPI entrypoint — production wiring."""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from sqlalchemy import text

from . import models  # noqa: F401  -- register all models
from .api.v1 import (
    accounts,
    ai,
    analytics,
    api_keys,
    approvals,
    auth,
    billing,
    bio,
    calendar,
    imports,
    inbox,
    media,
    oauth,
    orgs,
    posts,
    queue,
    reports,
    rss,
    team,
    two_factor,
    webhooks,
    webhooks_admin,
)
from .config import settings
from .db import SessionLocal
from .logging_config import configure_logging
from .middleware import RequestContextMiddleware, SecurityHeadersMiddleware
from .platforms.base import AdapterError, TransientAdapterError

configure_logging()
log = logging.getLogger("api")

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT_DEFAULT])

app = FastAPI(title="Social Scheduler API", version="1.0.0", docs_url="/docs", redoc_url=None)
app.state.limiter = limiter

app.add_middleware(SlowAPIMiddleware)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)


@app.exception_handler(RateLimitExceeded)
async def _ratelimit_handler(request: Request, exc: RateLimitExceeded):  # noqa: ANN001
    return JSONResponse({"detail": "rate limit exceeded"}, status_code=429)


@app.exception_handler(AdapterError)
async def _adapter_handler(request: Request, exc: AdapterError):  # noqa: ANN001
    code = 502 if isinstance(exc, TransientAdapterError) else 400
    return JSONResponse({"detail": str(exc)}, status_code=code)


@app.get("/health")
def health() -> dict:
    db_ok, redis_ok = False, False
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:  # noqa: BLE001
        pass
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        redis_ok = bool(r.ping())
    except Exception:  # noqa: BLE001
        pass
    status = "ok" if db_ok and redis_ok else "degraded"
    return {"status": status, "db": db_ok, "redis": redis_ok, "env": settings.APP_ENV}


@app.get("/health/ready")
def ready() -> dict:
    return {"ready": True}


@app.get("/status")
def public_status() -> dict:
    """Public status page data — no auth required."""
    components: dict[str, dict] = {}

    # API
    components["api"] = {"status": "operational"}

    # Database
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        components["database"] = {"status": "operational"}
    except Exception:  # noqa: BLE001
        components["database"] = {"status": "down"}

    # Redis
    try:
        import redis as _redis
        r = _redis.from_url(settings.REDIS_URL, socket_connect_timeout=3)
        r.ping()
        components["redis"] = {"status": "operational"}
    except Exception:  # noqa: BLE001
        components["redis"] = {"status": "down"}

    # Worker heartbeat: we check if Celery has written a recent heartbeat key.
    # Workers write `worker:heartbeat` with TTL 120s on every beat tick.
    try:
        import redis as _redis
        r = _redis.from_url(settings.REDIS_URL, socket_connect_timeout=3)
        hb = r.get("worker:heartbeat")
        components["worker"] = {"status": "operational" if hb else "degraded"}
    except Exception:  # noqa: BLE001
        components["worker"] = {"status": "unknown"}

    all_ok = all(c["status"] == "operational" for c in components.values())
    any_down = any(c["status"] == "down" for c in components.values())
    overall = "operational" if all_ok else ("major_outage" if any_down else "degraded")

    return {"status": overall, "components": components}


# v1-prefixed routers
for r in (
    auth, accounts, posts, calendar, queue, inbox, analytics,
    ai, billing, webhooks, approvals, oauth, team, api_keys,
    rss, imports, orgs, reports, webhooks_admin, two_factor,
):
    app.include_router(r.router, prefix="/v1")

# bio + media include their own paths (mix of /v1 admin and unauthenticated public)
app.include_router(bio.router)
app.include_router(media.router)
