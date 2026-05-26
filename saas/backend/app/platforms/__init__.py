"""Platform registry. Importing this module populates REGISTRY."""
from .base import BaseAdapter
from .bluesky import BlueskyAdapter
from .discord import DiscordAdapter
from .facebook import FacebookAdapter
from .instagram import InstagramAdapter
from .linkedin import LinkedInAdapter
from .mastodon import MastodonAdapter
from .pinterest import PinterestAdapter
from .reddit import RedditAdapter
from .slack import SlackAdapter
from .telegram import TelegramAdapter
from .threads import ThreadsAdapter
from .tiktok import TikTokAdapter
from .twitter import TwitterAdapter
from .webhook import WebhookAdapter
from .youtube import YouTubeAdapter

REGISTRY: dict[str, BaseAdapter] = {}

for cls in (
    TwitterAdapter, LinkedInAdapter, FacebookAdapter, InstagramAdapter,
    ThreadsAdapter, TikTokAdapter, YouTubeAdapter, PinterestAdapter,
    RedditAdapter, MastodonAdapter, BlueskyAdapter, DiscordAdapter,
    SlackAdapter, TelegramAdapter, WebhookAdapter,
):
    REGISTRY[cls.key] = cls()  # type: ignore[abstract]
