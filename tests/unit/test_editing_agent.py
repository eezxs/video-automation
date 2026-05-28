from unittest.mock import patch

import pytest


@pytest.fixture
def agent():
    with patch("agents.editing_agent.Config") as MockConfig, \
         patch("agents.editing_agent.Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {}
        cfg.agent_config.return_value = {}
        from agents.editing_agent import EditingAgent
        yield EditingAgent(MockConfig(), MockStorage())


class TestEditingAgent:
    def test_composite_empty_scenes(self, agent):
        result = agent.composite([], [], None, [], [], "run123", "/tmp/final.mp4")
        assert result is None

    def test_composite_no_scene_videos(self, agent):
        images = [{"scene": 0, "path": ""}]
        audio = [{"scene": 0, "path": ""}]
        scenes = [{"scene_number": 0, "duration_seconds": 5}]
        result = agent.composite(images, audio, None, scenes, [], "run123", "/tmp/final.mp4")
        assert result is None

    def test_timestamp_conversion(self, agent):
        assert agent._ts_to_sec("00:01:30,500") == 90.5
        assert agent._ts_to_sec("01:00:00,000") == 3600.0

    def test_sec_to_ts(self, agent):
        assert agent._sec_to_ts(90.5) == "00:01:30,500"
        assert agent._sec_to_ts(3661.0) == "01:01:01,000"

    def test_offset_timestamp(self, agent):
        result = agent._offset_timestamp("00:00:10,000 --> 00:00:20,000", 5.0)
        assert "00:00:15,000" in result
        assert "00:00:25,000" in result
