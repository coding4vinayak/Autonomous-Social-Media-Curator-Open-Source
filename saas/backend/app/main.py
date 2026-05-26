"""FastAPI entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import Base, engine
from . import models  # noqa: F401  -- register models on metadata
from .api.v1 import (
    auth,
    accounts,
    posts,
    calendar,
    queue,
    inbox,
    analytics,
    ai,
    billing,
    webhooks,
)

app = FastAPI(title="Social SaaS API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    # In production use Alembic; for skeleton dev convenience auto-create.
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict:
    return {"ok": True, "env": settings.APP_ENV}


for r in (auth, accounts, posts, calendar, queue, inbox, analytics, ai, billing, webhooks):
    app.include_router(r.router, prefix="/v1")
