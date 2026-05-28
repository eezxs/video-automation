"""Publishing Agent — uploads videos to YouTube, TikTok, Instagram."""

import logging

from shared.config import Config

log = logging.getLogger("publishing_agent")


class PublishingAgent:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self._youtube = None
        self._tiktok = None
        self._instagram = None

    def publish_all(self, video_path: str, script: dict) -> dict[str, str | None]:
        env = self.config.get("env", {})
        hook = script.get("hook", "")
        body = script.get("body", [])
        hashtags = script.get("hashtags", [])

        title = hook[:60]
        desc = f"{hook}\n\n{' '.join(body[:2])}\n\n{' '.join(hashtags)}"

        results = {}

        if env.get("platform_youtube", True):
            from shared.oauth import YouTubePublisher
            pub = YouTubePublisher.from_env(env)
            results["youtube"] = pub.upload(video_path, title, desc, hashtags)

        if env.get("platform_tiktok", True):
            from shared.oauth import TikTokPublisher
            pub = TikTokPublisher.from_env(env)
            results["tiktok"] = pub.upload(video_path, title, hashtags)

        if env.get("platform_instagram", True):
            from shared.oauth import InstagramPublisher
            pub = InstagramPublisher.from_env(env)
            results["instagram"] = pub.upload(video_path, title, hashtags)

        return results
