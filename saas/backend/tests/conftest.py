"""Pytest fixtures: in-memory SQLite DB, FastAPI TestClient."""
from __future__ import annotations

import os
import pathlib
import sys

os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-tests-only-32b")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000")
os.environ.setdefault("RATE_LIMIT_DEFAULT", "10000/minute")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import db as app_db
from app import models  # noqa: F401
from app.db import Base
from app.main import app


@pytest.fixture()
def engine():
    """Fresh in-memory SQLite per test (StaticPool keeps it within the test)."""
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(eng)
    return eng


@pytest.fixture()
def db(engine, monkeypatch):
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    # Patch on the *module* — services do `from .. import db as _db; _db.SessionLocal()`
    monkeypatch.setattr(app_db, "SessionLocal", SessionLocal)
    monkeypatch.setattr(app_db, "engine", engine)

    def _get_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    from app.db import get_db
    app.dependency_overrides[get_db] = _get_db
    try:
        with SessionLocal() as s:
            yield s
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture()
def client(db):
    return TestClient(app)


@pytest.fixture()
def auth_client(client):
    r = client.post("/v1/auth/signup", json={
        "email": "owner@example.com",
        "password": "password1234",
        "org_name": "Test Org",
    })
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client
