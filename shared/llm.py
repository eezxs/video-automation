"""Unified LLM client factory — GitHub Models primary, Ollama fallback."""

import logging
from typing import Any

from shared.config import Config
from shared.errors import PermanentError
from shared.github_models import GitHubModel, is_github_models_available
from shared.ollama_client import OllamaModel, is_ollama_available

log = logging.getLogger("llm")


class LLMFactory:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self._github_model = None
        self._ollama_model = None

    def get_model(self, model_name: str = "gpt-4o-mini") -> Any:
        env = self.config.get("env", {})
        token = env.get("github_token", "")

        if token and is_github_models_available(token):
            return self._get_github(model_name)

        if self._ollama_model is None:
            ollama_base = env.get("ollama_base_url", "http://127.0.0.1:11434")
            ollama_model = env.get("ollama_model", "qwen3:8b")

            if is_ollama_available(ollama_base):
                log.info(f"Falling back to Ollama ({ollama_model})")
                self._ollama_model = OllamaModel(ollama_model, ollama_base)
            else:
                raise PermanentError(
                    "No GitHub token configured and Ollama not available. "
                    "Set GITHUB_TOKEN or start Ollama."
                )

        return self._ollama_model

    def _get_github(self, model_name: str) -> Any:
        env = self.config.get("env", {})
        token = env.get("github_token", "")
        gh_model = env.get("github_model", model_name)
        if self._github_model is None:
            self._github_model = GitHubModel(gh_model, token)
        return self._github_model
