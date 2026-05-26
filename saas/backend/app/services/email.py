"""Pluggable email service.

- ``console`` backend just prints (default in dev/test).
- ``smtp`` backend sends via SMTP with TLS.
- ``resend`` backend uses Resend HTTP API (https://resend.com).

Templates are simple f-strings to keep things dependency-free.
"""
from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage
from typing import Literal

import httpx

from ..config import settings

log = logging.getLogger("email")

EmailBackend = Literal["console", "smtp", "resend"]


def send(*, to: str, subject: str, html: str, text: str | None = None) -> None:
    backend: EmailBackend = settings.EMAIL_BACKEND  # type: ignore[assignment]
    if backend == "console":
        log.info("[email console] to=%s subject=%s\n%s", to, subject, text or html)
        return
    if backend == "smtp":
        _send_smtp(to=to, subject=subject, html=html, text=text or "")
        return
    if backend == "resend":
        _send_resend(to=to, subject=subject, html=html, text=text or "")
        return
    raise ValueError(f"Unknown EMAIL_BACKEND: {backend}")


def _send_smtp(*, to: str, subject: str, html: str, text: str) -> None:
    msg = EmailMessage()
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
        if settings.SMTP_TLS:
            s.starttls()
        if settings.SMTP_USER:
            s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        s.send_message(msg)


def _send_resend(*, to: str, subject: str, html: str, text: str) -> None:
    if not settings.RESEND_API_KEY:
        raise RuntimeError("RESEND_API_KEY not set")
    with httpx.Client(timeout=15) as c:
        r = c.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            json={"from": settings.EMAIL_FROM, "to": [to], "subject": subject, "html": html, "text": text},
        )
        r.raise_for_status()


# ---- Templates ------------------------------------------------------- #
def send_verification(*, to: str, link: str) -> None:
    send(
        to=to,
        subject="Verify your email",
        html=f'<p>Welcome! Please verify your email by clicking <a href="{link}">this link</a>.</p>',
        text=f"Verify your email: {link}",
    )


def send_password_reset(*, to: str, link: str) -> None:
    send(
        to=to,
        subject="Reset your password",
        html=f'<p>You requested a password reset. <a href="{link}">Reset link</a> (valid 1 hour).</p>',
        text=f"Reset your password: {link}",
    )


def send_invitation(*, to: str, inviter: str, org: str, link: str) -> None:
    send(
        to=to,
        subject=f"{inviter} invited you to {org}",
        html=(
            f"<p>{inviter} invited you to join <strong>{org}</strong> on Social Scheduler.</p>"
            f'<p><a href="{link}">Accept invite</a></p>'
        ),
        text=f"{inviter} invited you to {org}. Accept: {link}",
    )
