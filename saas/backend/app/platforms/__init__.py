"""Platform registry. Importing this module populates REGISTRY."""
from .base import BaseAdapter
from .twitter import TwitterAdapter
from .linkedin import LinkedInAdapter
from .facebook import FacebookAdapter
from .instagram import InstagramAdapter
from .threads import ThreadsAdapter
from .tiktok import TikTokAdapter
from .youtube import YouTubeAdapter
from .pinterest import PinterestAdapter
from .reddit import RedditAdapter
from .mastodon import MastodonAdapter
from .bluesky import BlueskyAdapter
from .discord import DiscordAdapter
from .slack import SlackAdapter
from .telegram import TelegramAdapter
from .webhook import WebhookAdapter

REGISTRY: dict[str, BaseAdapter] = {}

for cls in (
    TwitterAdapter, LinkedInAdapter, FacebookAdapter, InstagramAdapter,
    ThreadsAdapter, TikTokAdapter, YouTubeAdapter, PinterestAdapter,
    RedditAdapter, MastodonAdapter, BlueskyAdapter, DiscordAdapter,
    SlackAdapter, TelegramAdapter, WebhookAdapter,
):
    REGISTRY[cls.key] = cls()  # type: ignore[abstract]
