from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def agent():
    from agents.analytics_agent import AnalyticsAgent
    with patch("agents.analytics_agent.Config") as MockConfig, \
         patch("agents.analytics_agent.Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {"youtube_api_key": "test_key", "tiktok_access_token": "test_token", "instagram_access_token": "test_token"}
        cfg.agent_config.return_value = {"fetch_intervals_hours": [1, 24]}
        yield AnalyticsAgent(MockConfig(), MockStorage())


class TestAnalyticsAgent:
    def test_fetch_metrics_unknown_platform(self, agent):
        with pytest.raises(ValueError, match="Unknown platform: unknown"):
            agent.fetch_metrics("vid1", "unknown", "pid1")

    def test_fetch_youtube_no_key(self, agent):
        agent.config.get.return_value = {}
        with pytest.raises(Exception, match="YOUTUBE_API_KEY not configured"):
            agent._fetch_youtube("test_id", 24)

    def test_fetch_tiktok_no_token(self, agent):
        agent.config.get.return_value = {}
        with pytest.raises(Exception, match="TIKTOK_ACCESS_TOKEN not configured"):
            agent._fetch_tiktok("test_id", 24)

    def test_fetch_instagram_no_token(self, agent):
        agent.config.get.return_value = {}
        with pytest.raises(Exception, match="INSTAGRAM_ACCESS_TOKEN not configured"):
            agent._fetch_instagram("test_id", 24)

    def test_fetch_all_cached(self, agent):
        agent._load_cached = MagicMock(return_value={"views": 100})
        result = agent.fetch_all([
            {"video_id": "v1", "platform": "youtube", "platform_video_id": "yt1"}
        ])
        assert "yt1_youtube_1h" in result
        assert "yt1_youtube_24h" in result
