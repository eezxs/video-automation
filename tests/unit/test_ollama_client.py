from unittest.mock import MagicMock, patch

import pytest

from shared.ollama_client import OllamaError, OllamaModel, OllamaResponse, is_ollama_available


class TestOllamaClient:
    def test_generate_content_returns_text(self):
        mock_data = b'{"response": "Hello, world!"}'
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_resp = MagicMock()
            mock_resp.__enter__.return_value.read.return_value = mock_data
            mock_urlopen.return_value = mock_resp

            model = OllamaModel("qwen3:8b", "http://localhost:11434")
            resp = model.generate_content("Hi")
            assert isinstance(resp, OllamaResponse)
            assert resp.text == "Hello, world!"

    def test_generate_content_http_error(self):
        with patch("urllib.request.urlopen") as mock_urlopen:
            from urllib.error import HTTPError
            mock_urlopen.side_effect = HTTPError("/api/generate", 500, "Internal Server Error", {}, None)

            model = OllamaModel("qwen3:8b")
            with pytest.raises(OllamaError, match="HTTP 500"):
                model.generate_content("Hi")

    def test_generate_content_connection_error(self):
        with patch("urllib.request.urlopen") as mock_urlopen:
            from urllib.error import URLError
            mock_urlopen.side_effect = URLError("Connection refused")

            model = OllamaModel("qwen3:8b")
            with pytest.raises(OllamaError, match="Connection failed"):
                model.generate_content("Hi")

    def test_is_ollama_available_true(self):
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_resp = MagicMock()
            mock_resp.status = 200
            mock_urlopen.return_value.__enter__.return_value = mock_resp
            assert is_ollama_available() is True

    def test_is_ollama_available_false(self):
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = Exception("Timeout")
            assert is_ollama_available() is False

    def test_custom_base_url(self):
        mock_data = b'{"response": "ok"}'
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_resp = MagicMock()
            mock_resp.__enter__.return_value.read.return_value = mock_data
            mock_urlopen.return_value = mock_resp

            model = OllamaModel("llama3", "http://custom:11434")
            model.generate_content("test")
            call_url = mock_urlopen.call_args[0][0].full_url
            assert "custom:11434" in call_url

    def test_default_model_name(self):
        model = OllamaModel()
        assert model.model_name == "qwen3:8b"

    def test_ollama_response_duck_type(self):
        resp = OllamaResponse("text")
        assert resp.text == "text"
