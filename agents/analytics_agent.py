"""Analytics Agent — fetches video metrics from YouTube, TikTok, Instagram."""

import json
import logging
from datetime import datetime

from shared.config import Config
from shared.errors import PermanentError, RetryableError
from shared.storage import Storage

log = logging.getLogger("analytics_agent")


class AnalyticsAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.cfg = self.config.agent_config("analytics")

    def fetch_metrics(
        self, video_id: str, platform: str, platform_video_id: str, interval_hours: int = 24
    ) -> dict:
        if platform == "youtube":
            return self._fetch_youtube(platform_video_id, interval_hours)
        elif platform == "tiktok":
            return self._fetch_tiktok(platform_video_id, interval_hours)
        elif platform == "instagram":
            return self._fetch_instagram(platform_video_id, interval_hours)
        else:
            raise ValueError(f"Unknown platform: {platform}")

    def fetch_all(self, video_platform_ids: list[dict]) -> dict:
        results = {}
        for entry in video_platform_ids:
            vid = entry["video_id"]
            platform = entry["platform"]
            pid = entry["platform_video_id"]
            for interval in self.cfg.get("fetch_intervals_hours", [1, 24, 168]):
                cache_key = f"{pid}_{platform}_{interval}h"
                cached = self._load_cached(cache_key)
                if cached:
                    log.info(f"Using cached analytics for {cache_key}")
                    results[cache_key] = cached
                    continue
                try:
                    metrics = self.fetch_metrics(vid, platform, pid, interval)
                    metrics["interval_hours"] = interval
                    self._save(cache_key, metrics)
                    results[cache_key] = metrics
                except Exception as e:
                    log.warning(f"Analytics fetch failed for {cache_key}: {e}")
                    results[cache_key] = {"error": str(e), "platform": platform, "platform_video_id": pid}
        return results

    def _fetch_youtube(self, video_id: str, interval_hours: int) -> dict:
        env = self.config.get("env", {})
        api_key = env.get("youtube_api_key")
        if not api_key:
            raise PermanentError("YOUTUBE_API_KEY not configured")

        try:
            import urllib.parse
            import urllib.request

            url = (
                "https://www.googleapis.com/youtube/v3/videos"
                f"?part=statistics&id={video_id}&key={api_key}"
            )
            with urllib.request.urlopen(url, timeout=15) as resp:
                data = json.loads(resp.read().decode())
            items = data.get("items", [])
            if not items:
                raise PermanentError(f"YouTube video {video_id} not found")

            stats = items[0].get("statistics", {})
            return {
                "platform_video_id": video_id,
                "platform": "youtube",
                "views": int(stats.get("viewCount", 0)),
                "likes": int(stats.get("likeCount", 0)),
                "comments": int(stats.get("commentCount", 0)),
                "shares": 0,
                "average_view_duration_seconds": 0.0,
                "completion_rate": 0.0,
                "watch_time_hours": 0.0,
                "collected_at": datetime.now().isoformat(),
            }
        except PermanentError:
            raise
        except Exception as e:
            raise RetryableError(f"YouTube API error: {e}")

    def _fetch_tiktok(self, video_id: str, interval_hours: int) -> dict:
        token = self.config.get("env", {}).get("tiktok_access_token")
        if not token:
            raise PermanentError("TIKTOK_ACCESS_TOKEN not configured")

        try:
            import urllib.parse
            import urllib.request

            url = "https://open.tiktokapis.com/v2/video/query/"
            body = json.dumps({
                "filters": {"video_ids": [video_id]},
                "fields": ["id", "views", "likes", "comments_count", "shares_count"],
            }).encode()
            req = urllib.request.Request(
                url, data=body,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
            videos = data.get("data", {}).get("videos", [])
            if not videos:
                raise PermanentError(f"TikTok video {video_id} not found")
            v = videos[0]
            return {
                "platform_video_id": video_id,
                "platform": "tiktok",
                "views": int(v.get("views", 0)),
                "likes": int(v.get("likes", 0)),
                "comments": int(v.get("comments_count", 0)),
                "shares": int(v.get("shares_count", 0)),
                "average_view_duration_seconds": 0.0,
                "completion_rate": 0.0,
                "watch_time_hours": 0.0,
                "collected_at": datetime.now().isoformat(),
            }
        except PermanentError:
            raise
        except Exception as e:
            raise RetryableError(f"TikTok API error: {e}")

    def _fetch_instagram(self, video_id: str, interval_hours: int) -> dict:
        token = self.config.get("env", {}).get("instagram_access_token")
        if not token:
            raise PermanentError("INSTAGRAM_ACCESS_TOKEN not configured")

        try:
            import urllib.parse
            import urllib.request

            url = (
                f"https://graph.facebook.com/v18.0/{video_id}"
                f"?fields=id,like_count,comments_count,play_count,shares&access_token={token}"
            )
            with urllib.request.urlopen(url, timeout=15) as resp:
                data = json.loads(resp.read().decode())
            return {
                "platform_video_id": video_id,
                "platform": "instagram",
                "views": int(data.get("play_count", 0)),
                "likes": int(data.get("like_count", 0)),
                "comments": int(data.get("comments_count", 0)),
                "shares": int(data.get("shares", 0)),
                "average_view_duration_seconds": 0.0,
                "completion_rate": 0.0,
                "watch_time_hours": 0.0,
                "collected_at": datetime.now().isoformat(),
            }
        except PermanentError:
            raise
        except Exception as e:
            raise RetryableError(f"Instagram API error: {e}")

    def _load_cached(self, key: str) -> dict | None:
        path = f"analytics/{key}.json"
        raw = self.storage.read(path)
        if raw is None:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return None

    def _save(self, key: str, data: dict):
        self.storage.write("analytics", f"{key}.json", json.dumps(data, indent=2).encode())
