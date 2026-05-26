"""Pluggable media storage. Local FS for dev/test, S3 for prod."""
from __future__ import annotations

import logging
import os
import uuid
from typing import IO

from ..config import settings

log = logging.getLogger("media")

ALLOWED_MIME = {
    "image/jpeg", "image/png", "image/gif", "image/webp",
    "video/mp4", "video/webm", "video/quicktime",
}
MAX_BYTES = 50 * 1024 * 1024  # 50 MB


def _ext_for(mime: str, fallback: str) -> str:
    return {
        "image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "image/webp": "webp",
        "video/mp4": "mp4", "video/webm": "webm", "video/quicktime": "mov",
    }.get(mime, fallback or "bin")


def save(*, fileobj: IO[bytes], mime: str, original_name: str = "") -> tuple[str, dict]:
    """Returns (public_url, metadata)."""
    if mime not in ALLOWED_MIME:
        raise ValueError(f"Unsupported media type: {mime}")
    ext = _ext_for(mime, original_name.rsplit(".", 1)[-1] if "." in original_name else "")
    key = f"{uuid.uuid4().hex}.{ext}"

    if settings.MEDIA_BACKEND == "s3":
        return _save_s3(fileobj, key, mime), {"backend": "s3"}
    return _save_local(fileobj, key, mime), {"backend": "local"}


def _save_local(fileobj: IO[bytes], key: str, mime: str) -> str:
    base = settings.MEDIA_LOCAL_DIR
    os.makedirs(base, exist_ok=True)
    path = os.path.join(base, key)
    written = 0
    with open(path, "wb") as out:
        while True:
            chunk = fileobj.read(64 * 1024)
            if not chunk:
                break
            written += len(chunk)
            if written > MAX_BYTES:
                out.close()
                os.unlink(path)
                raise ValueError("File too large")
            out.write(chunk)
    return f"{settings.API_URL}/media/{key}"


def _save_s3(fileobj: IO[bytes], key: str, mime: str) -> str:
    try:
        import boto3  # type: ignore
    except ImportError as e:
        raise RuntimeError("boto3 not installed") from e
    s3 = boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT or None,
        aws_access_key_id=settings.S3_ACCESS_KEY or None,
        aws_secret_access_key=settings.S3_SECRET_KEY or None,
        region_name=settings.S3_REGION or None,
    )
    s3.upload_fileobj(
        fileobj, settings.S3_BUCKET, key,
        ExtraArgs={"ContentType": mime, "ACL": "public-read"},
    )
    if settings.S3_PUBLIC_BASE:
        return f"{settings.S3_PUBLIC_BASE.rstrip('/')}/{key}"
    return f"https://{settings.S3_BUCKET}.s3.amazonaws.com/{key}"
