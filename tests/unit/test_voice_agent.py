import sys
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def agent():
    mock_np = MagicMock()
    mock_np.zeros.return_value.tobytes.return_value = b""

    mock_edge = MagicMock()
    mock_edge.Communicate.return_value.save.return_value = b"data"

    modules = {
        "numpy": mock_np,
        "edge_tts": mock_edge,
        "edge_tts.Communicate": mock_edge.Communicate,
    }

    with patch("agents.voice_agent.Config") as MockConfig, \
         patch("agents.voice_agent.Storage") as MockStorage, \
         patch.dict(sys.modules, modules):
        cfg = MockConfig.return_value
        cfg.get.return_value = {"voice_gender": "male"}
        from agents.voice_agent import VoiceAgent
        agent = VoiceAgent(MockConfig())
        agent.kokoro_available = False
        return agent


class TestVoiceAgent:
    def test_synthesize_edge_fallback(self, agent):
        result = agent.synthesize("Hello world", 1, "run123")
        assert result is not None

    def test_synthesize_kokoro_path(self, agent):
        agent.kokoro_available = True
        with patch.object(agent, "_kokoro_synth", return_value="/tmp/kokoro.wav"):
            result = agent.synthesize("Hello world", 1, "run123")
            assert result == "/tmp/kokoro.wav"

    def test_synthesize_edge_returns_path(self, agent):
        with patch.object(agent.storage, "write", return_value="/tmp/edge.wav"):
            result = agent.synthesize("Hello world", 1, "run123")
            assert result == "/tmp/edge.wav"
