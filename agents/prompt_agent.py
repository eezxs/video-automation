"""Prompt Agent — builds model-specific prompts from scene manifests with smart routing."""

import logging
from pathlib import Path

log = logging.getLogger("prompt_agent")


class PromptAgent:
    def __init__(self, registry_path: str | Path = "config/prompts"):
        self.registry_path = Path(registry_path)
        self.registry_path.mkdir(parents=True, exist_ok=True)

    def build_image_prompt(self, scene: dict) -> str:
        desc = scene.get("visual_description", "")
        tone = scene.get("emotional_tone", "neutral")
        return f"{desc}, {tone} mood, cinematic lighting, 8K, 9:16 vertical"

    def build_voice_prompt(self, scene: dict) -> str:
        return scene.get("voiceover_text", "")

    def build_video_prompt(self, scene: dict) -> str:
        desc = scene.get("visual_description", "")
        return f"{desc}, smooth motion, high quality, short form video"

    def build_publish_metadata(self, script: dict) -> dict:
        hook = script.get("hook", "")
        body = script.get("body", [])
        hashtags = script.get("hashtags", [])
        return {
            "title": hook[:60],
            "description": f"{hook}\n\n{' '.join(body[:2])}\n\n{' '.join(hashtags)}",
            "tags": hashtags,
            "category": "22",
        }

    def route(self, task_type: str, complexity: str = "medium") -> str:
        mapping = {
            "creative": {"low": "gpt-4o-mini", "medium": "gpt-4o-mini", "high": "gpt-4o"},
            "analytical": {"low": "gpt-4o-mini", "medium": "gpt-4o-mini", "high": "gpt-4o"},
            "formatting": {"low": "gpt-4o-mini", "medium": "gpt-4o-mini", "high": "gpt-4o-mini"},
        }
        return mapping.get(task_type, {}).get(complexity, "gpt-4o-mini")

    def select_temperature(self, task_type: str) -> float:
        return {"creative": 0.7, "analytical": 0.2, "formatting": 0.0}.get(task_type, 0.5)

    def estimate_complexity(self, prompt: str) -> str:
        length = len(prompt)
        if length < 100:
            return "low"
        elif length < 500:
            return "medium"
        return "high"
