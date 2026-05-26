"""Official Python SDK for the Social Scheduler API.

Quickstart (sync)::

    from social_scheduler import SocialScheduler

    sdk = SocialScheduler(base_url="https://api.example.com", token="sk_xxx")
    sdk.posts.create(body="Hello", targets=[{"account_id": 1}])

Quickstart (async)::

    from social_scheduler import AsyncSocialScheduler

    async with AsyncSocialScheduler(base_url="...", token="sk_xxx") as sdk:
        await sdk.posts.create(body="Hello", targets=[{"account_id": 1}])
"""
from .async_client import AsyncSocialScheduler
from .client import APIError, SocialScheduler
from .webhook import verify_webhook

__all__ = ["APIError", "AsyncSocialScheduler", "SocialScheduler", "verify_webhook"]
__version__ = "1.1.0"
