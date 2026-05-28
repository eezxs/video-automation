"""Script Agent — generates video scripts from trending topics."""

import json
import logging

from shared.config import Config
from shared.errors import PermanentError, RetryableError
from shared.feedback import FeedbackStore
from shared.llm import LLMFactory

log = logging.getLogger("script_agent")


class ScriptAgent:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self._model = None
        self.cfg = self.config.agent_config("script_agent")

    def _get_model(self):
        if self._model is None:
            self._model = LLMFactory(self.config).get_model("gemini-2.0-flash")
        return self._model

    def generate_script(self, topic: str, angle: str) -> dict:
        env = self.config.get("env", {})
        niche = env.get("niche", "General")
        audience = env.get("target_audience", "General")
        style = env.get("content_style", "ai_video")
        lang = env.get("content_language", "en")
        voice = env.get("voice_style", "natural")

        feedback_hint = FeedbackStore().build_optimization_hint()
        feedback_section = f"\nOptimization feedback from past videos:\n{feedback_hint}\n" if feedback_hint else ""

        prompt = f"""You are a viral short-form video scriptwriter.

Generate a {style} video script for:
- Niche: {niche}
- Audience: {audience}
- Topic: {topic}
- Angle: {angle}
- Language: {lang}
- Voice: {voice}
{feedback_section}
RULES:
- Hook grabs attention in first 3 seconds
- Grade 5-7 reading level
- Keep sentences short and punchy
- End with specific CTA

Return ONLY valid JSON:
{{
  "hook": "powerful opening line",
  "hook_variations": ["alt1", "alt2", "alt3"],
  "body": ["paragraph1", "paragraph2"],
  "cta": "specific call to action",
  "scenes": [
    {{
      "scene_number": 1,
      "voiceover_text": "text spoken",
      "visual_description": "detailed visual scene",
      "text_overlay": "text on screen",
      "duration_seconds": 5,
      "emotional_tone": "energetic"
    }}
  ],
  "hashtags": ["#tag1", "#tag2"],
  "estimated_duration_seconds": 45
}}"""

        try:
            resp = self._get_model().generate_content(prompt)
        except Exception as e:
            raise RetryableError(f"Gemini API call failed: {e}")

        text = resp.text
        text = self._extract_json(text)

        try:
            script = json.loads(text)
        except json.JSONDecodeError as e:
            raise PermanentError(f"Invalid JSON from Gemini: {e}")

        script["topic"] = topic
        script["content_angle"] = angle
        self._quality_check(script)
        log.info(f"Script generated: {script.get('hook', '')[:50]}...")
        return script

    def _quality_check(self, script: dict):
        from shared.errors import QualityGateError
        hook = script.get("hook", "")
        if len(hook) < 10:
            raise QualityGateError(f"Hook too short ({len(hook)} chars, min 10)")
        scenes = script.get("scenes", [])
        if not scenes:
            raise QualityGateError("Script has no scenes")
        for s in scenes:
            if not s.get("voiceover_text"):
                raise QualityGateError(f"Scene {s.get('scene_number', '?')} missing voiceover_text")
            if not s.get("visual_description"):
                raise QualityGateError(f"Scene {s.get('scene_number', '?')} missing visual_description")

    def _extract_json(self, text: str) -> str:
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        return text.strip()
