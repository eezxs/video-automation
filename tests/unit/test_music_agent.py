from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from agents.music_agent import MusicAgent


@pytest.fixture
def agent():
    with patch("agents.music_agent.Config") as MockConfig, \
         patch("agents.music_agent.Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {}
        cfg.agent_config.return_value = {"model": "facebook/musicgen-small"}
        mock_storage = MockStorage.return_value
        mock_storage.base = Path("/tmp/data")
        mock_storage.copy.return_value = "/tmp/data/audio/music_calm_30s.wav"
        yield MusicAgent(MockConfig(), MockStorage())


class TestMusicAgent:
    def test_get_prompt_known_style(self, agent):
        assert "energetic" in agent._get_prompt("energetic")
        assert "calm" in agent._get_prompt("calm")
        assert "cinematic" in agent._get_prompt("cinematic")

    def test_get_prompt_unknown_style_falls_back(self, agent):
        prompt = agent._get_prompt("unknown_style")
        assert "ambient" in prompt or "calm" in prompt

    def test_musicgen_generate_fails_gracefully(self, agent):
        with patch.object(agent, "_musicgen_generate", return_value=None), \
             patch.object(agent, "_pixabay_fallback", return_value=None), \
             patch.object(agent, "_tone_fallback", return_value=None):
            result = agent.generate("calm", 30)
            assert result is None

    def test_musicgen_not_available_in_test_env(self, agent):
        """MusicGen not installed in test env — verify graceful fallback."""
        result = agent._musicgen_generate("calm", 30)
        assert result is None

    def test_pixabay_fallback_no_key(self, agent):
        agent.config.get.return_value = {}
        result = agent._pixabay_fallback("calm", 30)
        assert result is None

    def test_pixabay_fallback_success(self, agent):
        agent.config.get.return_value = {"pixabay_api_key": "test_key"}
        mock_resp = MagicMock()
        mock_resp.read.return_value = b'{"hits": [{"preview_url": "https://example.com/music.wav"}]}'

        with patch("urllib.request.urlopen", return_value=mock_resp), \
             patch("urllib.request.urlretrieve"):
            result = agent._pixabay_fallback("calm", 30)
            assert result is not None
            assert "pixabay" in result

    def test_generate_prefers_musicgen(self, agent):
        with patch.object(agent, "_musicgen_generate", return_value="/tmp/musicgen.wav"):
            result = agent.generate("calm", 30)
            assert result == "/tmp/musicgen.wav"

    def test_generate_falls_back_to_pixabay(self, agent):
        with patch.object(agent, "_musicgen_generate", return_value=None), \
             patch.object(agent, "_pixabay_fallback", return_value="/tmp/pixabay.wav"):
            result = agent.generate("calm", 30)
            assert result == "/tmp/pixabay.wav"
