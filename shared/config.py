"""Centralized configuration loader.
Merges YAML config files with environment variables.
"""
import os
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).parent.parent / "config" / "agents.yaml"


class Config:
    _instance = None
    _data: dict = {}

    def __new__(cls, path: str | Path = DEFAULT_CONFIG_PATH):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load(path)
        return cls._instance

    def _load(self, path: str | Path):
        with open(path) as f:
            self._data = yaml.safe_load(f)
        env_vars = self._load_env()
        existing_env = self._data.get("env", {})
        existing_env.update({k: v for k, v in env_vars.items() if v})
        self._data["env"] = existing_env

    def _load_env(self) -> dict:
        return {
            "github_token": os.environ.get("GITHUB_TOKEN", ""),
            "github_model": os.environ.get("GITHUB_MODEL", "gpt-4o-mini"),
            "youtube_api_key": os.environ.get("YOUTUBE_API_KEY", ""),
            "youtube_client_id": os.environ.get("YOUTUBE_CLIENT_ID", ""),
            "youtube_client_secret": os.environ.get("YOUTUBE_CLIENT_SECRET", ""),
            "youtube_refresh_token": os.environ.get("YOUTUBE_REFRESH_TOKEN", ""),
            "tiktok_access_token": os.environ.get("TIKTOK_ACCESS_TOKEN", ""),
            "instagram_access_token": os.environ.get("INSTAGRAM_ACCESS_TOKEN", ""),
            "instagram_user_id": os.environ.get("INSTAGRAM_USER_ID", ""),
            "pixabay_api_key": os.environ.get("PIXABAY_API_KEY", ""),
            "colab_ngrock_token": os.environ.get("COLAB_NGROCK_TOKEN", ""),
            "niche": os.environ.get("NICHE", "Health & Fitness"),
            "target_audience": os.environ.get("TARGET_AUDIENCE", ""),
            "videos_per_day": int(os.environ.get("VIDEOS_PER_DAY", "1")),
            "voice_gender": os.environ.get("VOICE_GENDER", "male"),
            "voice_style": os.environ.get("VOICE_STYLE", "natural"),
            "content_style": os.environ.get("CONTENT_STYLE", "ai_video"),
            "platform_youtube": os.environ.get("PLATFORM_YOUTUBE", "true").lower() == "true",
            "platform_tiktok": os.environ.get("PLATFORM_TIKTOK", "false").lower() == "true",
            "platform_instagram": os.environ.get("PLATFORM_INSTAGRAM", "false").lower() == "true",
            "telegram_bot_token": os.environ.get("TELEGRAM_BOT_TOKEN", ""),
            "telegram_chat_id": os.environ.get("TELEGRAM_CHAT_ID", ""),
            "discord_webhook_url": os.environ.get("DISCORD_WEBHOOK_URL", ""),
        }

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def agent_config(self, name: str) -> dict:
        return self._data.get(name, {})

    @property
    def data(self) -> dict:
        return self._data
