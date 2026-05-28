import sys
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture(autouse=True)
def mock_whisper():
    mock = MagicMock()
    mock.load_model.return_value.transcribe.return_value = {
        "segments": [{"start": 0.0, "end": 2.0, "text": "Hello world"}]
    }
    with patch.dict(sys.modules, {"whisper": mock}):
        yield mock


@pytest.fixture
def agent():
    with patch("agents.subtitle_agent.Storage") as MockStorage:
        from agents.subtitle_agent import SubtitleAgent
        agent = SubtitleAgent(MockStorage())
        return agent


class TestSubtitleAgent:
    def test_process_audio(self, agent):
        with patch.object(agent.storage, "write", return_value="/tmp/sub.srt"):
            srt_path, result = agent.process_audio("/tmp/audio.wav", 1, "run123")
            assert srt_path == "/tmp/sub.srt"
            assert "segments" in result

    def test_transcribe(self, agent):
        result = agent.transcribe("/tmp/audio.wav")
        assert len(result["segments"]) == 1
        assert result["segments"][0]["text"] == "Hello world"

    def test_generate_srt(self, agent):
        segments = [{"start": 0.0, "end": 2.5, "text": "Hello world"}]
        srt = agent.generate_srt(segments)
        assert "00:00:00,000" in srt
        assert "00:00:02,500" in srt
        assert "Hello world" in srt

    def test_generate_srt_multiple(self, agent):
        segments = [
            {"start": 0.0, "end": 2.0, "text": "First"},
            {"start": 2.0, "end": 4.5, "text": "Second"},
        ]
        srt = agent.generate_srt(segments)
        assert srt.count("\n\n") == 2
        assert "First" in srt
        assert "Second" in srt

    def test_fmt(self, agent):
        assert agent._fmt(3661.5) == "01:01:01,500"

    def test_fmt_zero(self, agent):
        assert agent._fmt(0) == "00:00:00,000"
