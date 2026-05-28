"""GitHub Models client — OpenAI-compatible inference API (free with GitHub token)."""

import json
import logging
import urllib.error
import urllib.request

log = logging.getLogger("github_models")

API_BASE = "https://models.inference.ai.azure.com"
DEFAULT_MODEL = "gpt-4o-mini"


class GitHubModelsError(Exception):
    pass


class GitHubModelsResponse:
    def __init__(self, text: str):
        self.text = text


class GitHubModel:
    def __init__(self, model_name: str = DEFAULT_MODEL, token: str = "", base_url: str = API_BASE):
        self.model_name = model_name
        self.token = token
        self.base_url = base_url.rstrip("/")

    def generate_content(self, prompt: str) -> GitHubModelsResponse:
        body = json.dumps({
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 4096,
        }).encode()
        url = f"{self.base_url}/chat/completions"
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise GitHubModelsError(f"HTTP {e.code}: {e.reason}")
        except urllib.error.URLError as e:
            raise GitHubModelsError(f"Connection failed: {e.reason}")
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return GitHubModelsResponse(text)


def is_github_models_available(token: str = "") -> bool:
    if not token:
        return False
    try:
        body = json.dumps({
            "model": DEFAULT_MODEL,
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 1,
        }).encode()
        req = urllib.request.Request(f"{API_BASE}/chat/completions", data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False
