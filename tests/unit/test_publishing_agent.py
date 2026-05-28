"""Tests for PublishingAgent — verifies OAuth publisher wiring."""

from unittest.mock import patch

import pytest


@pytest.fixture
def agent():
    with patch("agents.publishing_agent.Config") as MockConfig:
        cfg = MockConfig.return_value
        cfg.get.return_value = {
            "youtube_client_id": "yt_client_id",
            "youtube_client_secret": "yt_client_secret",
            "youtube_refresh_token": "yt_refresh_token",
            "tiktok_access_token": "tt_token",
            "instagram_access_token": "ig_token",
            "instagram_user_id": "ig_user_id",
            "platform_youtube": True,
            "platform_tiktok": True,
            "platform_instagram": True,
        }
        from agents.publishing_agent import PublishingAgent
        yield PublishingAgent(MockConfig())


class TestPublishingAgent:
    def test_publish_all_calls_real_publishers(self, agent):
        """With all credentials present, publishers are constructed and called."""
        script = {"hook": "Test Video", "body": ["Body text"], "hashtags": ["#test"]}
        results = agent.publish_all("/tmp/video.mp4", script)
        assert "youtube" in results
        assert "tiktok" in results
        assert "instagram" in results

    def test_publish_youtube_disabled(self, agent):
        """Disabled platforms are excluded from results."""
        agent.config.get.return_value = {
            "youtube_client_id": "", "youtube_client_secret": "", "youtube_refresh_token": "",
            "tiktok_access_token": "token", "instagram_access_token": "token", "instagram_user_id": "uid",
            "platform_youtube": False, "platform_tiktok": True, "platform_instagram": True,
        }
        script = {"hook": "Test", "body": ["Body"], "hashtags": []}
        results = agent.publish_all("/tmp/video.mp4", script)
        assert "youtube" not in results
        assert "tiktok" in results
        assert "instagram" in results

    def test_publish_all_platforms_disabled(self, agent):
        """All platforms disabled returns empty dict."""
        agent.config.get.return_value = {
            "platform_youtube": False, "platform_tiktok": False, "platform_instagram": False,
        }
        script = {"hook": "Test", "body": [], "hashtags": []}
        results = agent.publish_all("/tmp/video.mp4", script)
        assert results == {}

    def test_publish_without_credentials_returns_none(self, agent):
        """Missing credentials → publishers return None (not crash)."""
        agent.config.get.return_value = {
            "youtube_client_id": "", "youtube_client_secret": "", "youtube_refresh_token": "",
            "tiktok_access_token": "", "instagram_access_token": "", "instagram_user_id": "",
            "platform_youtube": True, "platform_tiktok": True, "platform_instagram": True,
        }
        script = {"hook": "Test", "body": ["Body"], "hashtags": []}
        results = agent.publish_all("/tmp/video.mp4", script)
        assert results["youtube"] is None
        assert results["tiktok"] is None
        assert results["instagram"] is None

    def test_publish_nonexistent_video_path(self, agent):
        """Non-existent video path → upload returns None."""
        with patch("os.path.exists", return_value=False):
            script = {"hook": "Test", "body": ["Body"], "hashtags": []}
            results = agent.publish_all("/tmp/nonexistent.mp4", script)
            assert results["youtube"] is None

    def test_publish_with_partial_credentials(self, agent):
        """Partial credentials: YouTube needs 3 keys, TikTok needs 1, IG needs 2."""
        agent.config.get.return_value = {
            "youtube_client_id": "ok", "youtube_client_secret": "", "youtube_refresh_token": "",
            "tiktok_access_token": "ok", "instagram_access_token": "ok", "instagram_user_id": "",
            "platform_youtube": True, "platform_tiktok": True, "platform_instagram": True,
        }
        script = {"hook": "Test", "body": ["Body"], "hashtags": []}
        with patch.object(agent, "_youtube", None), \
             patch.object(agent, "_tiktok", None), \
             patch.object(agent, "_instagram", None):
            results = agent.publish_all("/tmp/video.mp4", script)
            assert results["youtube"] is None
            assert results["tiktok"] is None
            assert results["instagram"] is None
