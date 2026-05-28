from unittest.mock import MagicMock, patch

import pytest

from shared.errors import PermanentError
from shared.llm import LLMFactory


class TestLLMFactory:
    def test_get_model_with_github_token(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {"github_token": "gh_test"}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=True), \
             patch("shared.llm.GitHubModel") as MockGH:
            mock_model = MagicMock()
            MockGH.return_value = mock_model
            model = factory.get_model("gpt-4o-mini")
            MockGH.assert_called_once_with("gpt-4o-mini", "gh_test")
            assert model == mock_model

    def test_get_model_caches_github(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {"github_token": "gh_test"}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=True), \
             patch("shared.llm.GitHubModel") as MockGH:
            MockGH.return_value = MagicMock()
            m1 = factory.get_model()
            m2 = factory.get_model()
            MockGH.assert_called_once()
            assert m1 is m2

    def test_get_model_uses_env_model_name(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {"github_token": "gh_test", "github_model": "gpt-4o"}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=True), \
             patch("shared.llm.GitHubModel") as MockGH:
            MockGH.return_value = MagicMock()
            factory.get_model()
            MockGH.assert_called_once_with("gpt-4o", "gh_test")

    def test_get_model_fallback_to_ollama(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=False), \
             patch("shared.llm.is_ollama_available", return_value=True), \
             patch("shared.llm.OllamaModel") as MockOllama:
            mock_ollama = MagicMock()
            MockOllama.return_value = mock_ollama
            model = factory.get_model()
            MockOllama.assert_called_once_with("qwen3:8b", "http://127.0.0.1:11434")
            assert model == mock_ollama

    def test_get_model_no_token_no_ollama(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=False), \
             patch("shared.llm.is_ollama_available", return_value=False):
            with pytest.raises(PermanentError, match="No GitHub token"):
                factory.get_model()

    def test_get_model_ollama_not_available_fallback(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=False), \
             patch("shared.llm.is_ollama_available", return_value=False):
            with pytest.raises(PermanentError):
                factory.get_model()

    def test_get_model_with_custom_ollama_config(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {
            "ollama_base_url": "http://custom:8080",
            "ollama_model": "llama3:70b",
        }
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=False), \
             patch("shared.llm.is_ollama_available", return_value=True), \
             patch("shared.llm.OllamaModel") as MockOllama:
            mock_ollama = MagicMock()
            MockOllama.return_value = mock_ollama
            factory.get_model()
            MockOllama.assert_called_once_with("llama3:70b", "http://custom:8080")

    def test_factory_reuses_ollama_model(self):
        mock_config = MagicMock()
        mock_config.get.return_value = {}
        factory = LLMFactory(mock_config)

        with patch("shared.llm.is_github_models_available", return_value=False), \
             patch("shared.llm.is_ollama_available", return_value=True), \
             patch("shared.llm.OllamaModel") as MockOllama:
            MockOllama.return_value = MagicMock()
            m1 = factory.get_model()
            m2 = factory.get_model()
            MockOllama.assert_called_once()
            assert m1 is m2
