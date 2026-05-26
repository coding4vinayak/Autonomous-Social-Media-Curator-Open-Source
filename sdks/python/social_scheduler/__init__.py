"""Official Python SDK for the Social Scheduler API.

Quickstart::

    from social_scheduler import SocialScheduler

    sdk = SocialScheduler(base_url="https://api.example.com", token="sk_xxx")
    sdk.posts.create(body="Hello", targets=[{"account_id": 1}])
"""
from .client import APIError, SocialScheduler
from .webhook import verify_webhook

__all__ = ["APIError", "SocialScheduler", "verify_webhook"]
__version__ = "1.0.0"
