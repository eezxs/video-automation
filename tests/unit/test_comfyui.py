from unittest.mock import patch

import pytest

from shared.comfyui import ComfyUIClient, ComfyUIError


@pytest.fixture
def client():
    return ComfyUIClient(base_url="http://mock-comfy:8188")


class TestComfyUIClient:
    def test_ping_ok(self, client):
        with patch.object(client, "_req", return_value={"status": "ok"}):
            assert client.ping() is True

    def test_ping_fail(self, client):
        with patch.object(client, "_req", side_effect=ComfyUIError("fail")):
            assert client.ping() is False

    def test_build_flux_workflow_has_required_nodes(self, client):
        wf = client._build_flux_workflow("test prompt")
        assert "3" in wf
        assert wf["3"]["class_type"] == "KSampler"
        assert wf["4"]["class_type"] == "CheckpointLoaderSimple"
        assert wf["8"]["class_type"] == "VAEDecode"
        assert wf["9"]["class_type"] == "SaveImage"

    def test_build_wan_workflow_has_required_nodes(self, client):
        wf = client._build_wan_workflow("test video")
        assert "5" in wf
        assert wf["5"]["class_type"] == "KSampler"
        assert wf["1"]["class_type"] == "CheckpointLoaderSimple"
        assert wf["7"]["class_type"] == "SaveVideo"

    def test_generate_image_polls_queue(self, client, tmp_path):
        mock_prompt_resp = {"prompt_id": "abc123"}
        mock_queue_running = {"queue_running": [["abc123", 1]], "queue_pending": []}
        mock_queue_done = {"queue_running": [], "queue_pending": []}
        mock_history = {
            "abc123": {
                "outputs": {
                    "9": {
                        "images": [{"filename": "flux_output_0001.png", "subfolder": ""}],
                    }
                }
            }
        }
        calls = [mock_prompt_resp, mock_queue_running, mock_queue_done, mock_history]
        with patch.object(client, "_req", side_effect=calls), \
             patch("urllib.request.urlretrieve", return_value=None):
            result = client.generate_image("test", tmp_path, "out.png")
            assert result is not None
            assert "out.png" in result

    def test_generate_video_polls_queue(self, client, tmp_path):
        mock_prompt_resp = {"prompt_id": "vid123"}
        mock_queue_done = {"queue_running": [], "queue_pending": []}
        mock_history = {
            "vid123": {
                "outputs": {
                    "7": {
                        "videos": [{"filename": "wan_output_0001.mp4", "subfolder": ""}],
                    }
                }
            }
        }
        calls = [mock_prompt_resp, mock_queue_done, mock_history]
        with patch.object(client, "_req", side_effect=calls), \
             patch("urllib.request.urlretrieve", return_value=None):
            result = client.generate_video("test video", tmp_path, "out.mp4")
            assert result is not None
            assert "out.mp4" in result

    def test_generate_no_output_found(self, client, tmp_path):
        mock_prompt_resp = {"prompt_id": "empty"}
        mock_queue_done = {"queue_running": [], "queue_pending": []}
        with patch.object(client, "_req", side_effect=[mock_prompt_resp, mock_queue_done, {"empty": {"outputs": {}}}]):
            result = client.generate_image("test", tmp_path, "none.png")
            assert result is None

    def test_generate_api_error(self, client, tmp_path):
        with patch.object(client, "_req", side_effect=ComfyUIError("API down")):
            result = client.generate_image("test", tmp_path, "err.png")
            assert result is None

    def test_http_error_on_prompt(self, client):
        with patch.object(client, "_req", side_effect=ComfyUIError("HTTP 500")):
            with pytest.raises(ComfyUIError):
                client._req("POST", "/prompt", {})

    def test_timeout_expired(self, client, tmp_path):
        mock_prompt_resp = {"prompt_id": "slow"}
        mock_queue_busy = {"queue_running": [["slow", 1]], "queue_pending": []}
        mock_empty_history = {"slow": {"outputs": {}}}
        with patch.object(client, "_req", side_effect=[mock_prompt_resp, mock_queue_busy, mock_empty_history]):
            result = client.generate_image("test", tmp_path, "slow.png", timeout=1)
            assert result is None

    def test_flux_workflow_accepts_custom_params(self, client):
        wf = client._build_flux_workflow("custom", width=512, height=512, steps=10, cfg=4.0)
        ksampler = wf["3"]["inputs"]
        assert ksampler["steps"] == 10
        assert ksampler["cfg"] == 4.0
        latent = wf["5"]["inputs"]
        assert latent["width"] == 512
        assert latent["height"] == 512

    def test_wan_workflow_accepts_custom_params(self, client):
        wf = client._build_wan_workflow("custom vid", frames=40, steps=15)
        ksampler = wf["5"]["inputs"]
        assert ksampler["steps"] == 15
        assert wf["2"]["inputs"]["length"] == 40
