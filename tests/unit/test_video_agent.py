from unittest.mock import patch

import pytest


@pytest.fixture
def agent():
    with patch("agents.video_agent.Config") as MockConfig, \
         patch("agents.video_agent.Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {}
        cfg.agent_config.return_value = {}
        from agents.video_agent import VideoAgent
        yield VideoAgent(MockConfig(), MockStorage())


class TestVideoAgent:
    def test_generate_image_comfyui(self, agent):
        with patch.object(agent, "_comfyui_available", return_value=True):
            with patch.object(agent, "_comfyui_generate", return_value="/tmp/comfy.png"):
                result = agent.generate_image("A futuristic city", 1, "run123")
                assert result == "/tmp/comfy.png"

    def test_generate_image_fallback(self, agent):
        with patch.object(agent, "_comfyui_available", return_value=False):
            with patch.object(agent, "_fallback_image", return_value="/tmp/fallback.png"):
                result = agent.generate_image("test", 1, "run123")
                assert result == "/tmp/fallback.png"

    def test_comfyui_generate_calls_client(self, agent):
        with patch("agents.video_agent.ComfyUIClient") as MockClient:
            mock_instance = MockClient.return_value
            mock_instance.generate_image.return_value = "/data/images/scene_01_run123.png"
            result = agent._comfyui_generate("test prompt", 1, "run123")
            mock_instance.generate_image.assert_called_once()
            assert result == "/data/images/scene_01_run123.png"

    def test_add_text_overlay(self, agent, tmp_path):
        from PIL import Image
        img_path = str(tmp_path / "test.png")
        Image.new("RGB", (1080, 1920), (0, 0, 0)).save(img_path)
        result = agent.add_text_overlay(img_path, "Hello World")
        assert result == img_path

    def test_generate_avatar_video_no_wav2lip(self, agent):
        result = agent.generate_avatar_video("/tmp/img.png", "/tmp/audio.wav", "/tmp/out.mp4")
        assert result is None
