"""Ollama REST API client for local LLM inference (Qwen3, Llama, etc.)."""

import json
import logging
import urllib.error
import urllib.request

log = logging.getLogger("ollama_client")

OLLAMA_BASE = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen3:8b"


class OllamaError(Exception):
    pass


class OllamaModel:
    """Wraps an Ollama model to match Gemini's generate_content interface."""

    def __init__(self, model_name: str = DEFAULT_MODEL, base_url: str = OLLAMA_BASE):
        self.model_name = model_name
        self.base_url = base_url.rstrip("/")

    def generate_content(self, prompt: str) -> "OllamaResponse":
        body = json.dumps({"model": self.model_name, "prompt": prompt, "stream": False}).encode()
        url = f"{self.base_url}/api/generate"
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise OllamaError(f"HTTP {e.code}: {e.reason}")
        except urllib.error.URLError as e:
            raise OllamaError(f"Connection failed: {e.reason}")
        return OllamaResponse(data.get("response", ""))


class OllamaResponse:
    """Duck-typed response to match google.generativeai's response interface."""

    def __init__(self, text: str):
        self.text = text


def is_ollama_available(base_url: str = OLLAMA_BASE) -> bool:
    try:
        req = urllib.request.Request(f"{base_url.rstrip('/')}/api/tags")
        with urllib.request.urlopen(req, timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False
