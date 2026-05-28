"""Research Agent — discovers trending topics via Gemini API."""

import json
import logging

from shared.cache import Cache
from shared.config import Config
from shared.errors import PermanentError, RetryableError
from shared.feedback import FeedbackStore
from shared.llm import LLMFactory

log = logging.getLogger("research_agent")


class ResearchAgent:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self.cache = Cache(ttl_seconds=14400)
        self._model = None
        self.cfg = self.config.agent_config("research_agent")

    def _get_model(self):
        if self._model is None:
            self._model = LLMFactory(self.config).get_model("gemini-2.0-flash")
        return self._model

    def discover_trends(self, niche: str | None = None, audience: str | None = None) -> list[dict]:
        env = self.config.get("env", {})
        niche = niche or env.get("niche", "General")
        audience = audience or env.get("target_audience", "General")

        cache_key = {"niche": niche, "audience": audience}
        cached = self.cache.get(cache_key)
        if cached:
            log.info("Returning cached trends")
            return cached

        feedback_hint = FeedbackStore().build_optimization_hint()
        feedback_section = f"\nOptimization feedback from past videos:\n{feedback_hint}\n" if feedback_hint else ""

        prompt = f"""You are a social media trend analyst. Find trending topics in the niche
"{niche}" for target audience "{audience}".
{feedback_section}
Return a JSON list of top 5 topics with:
- title: string
- relevance_score: 0-10
- engagement_velocity: "low" | "medium" | "high"
- competition_level: "low" | "medium" | "high"
- lifecycle_stage: "emerging" | "growing" | "peaking" | "declining"
- content_angles: [3 unique angles]

Respond with ONLY valid JSON."""

        try:
            resp = self._get_model().generate_content(prompt)
        except Exception as e:
            raise RetryableError(f"Gemini API call failed: {e}")

        text = resp.text
        text = self._extract_json(text)

        try:
            trends = json.loads(text)
        except json.JSONDecodeError as e:
            raise PermanentError(f"Invalid JSON from Gemini: {e}\nText: {text[:200]}")

        trends = trends.get("trends", trends) if isinstance(trends, dict) else trends
        trends = self._quality_check(trends)
        self.cache.set(cache_key, trends)
        log.info(f"Found {len(trends)} trending topics")
        return trends

    def _quality_check(self, trends: list[dict]) -> list[dict]:
        from shared.errors import QualityGateError
        threshold = self.cfg.get("relevance_threshold", 7.0)
        filtered = [t for t in trends if t.get("relevance_score", 0) >= threshold]
        if not filtered:
            raise QualityGateError(
                f"No topics passed relevance threshold {threshold}. "
                f"Highest was {max((t.get('relevance_score', 0) for t in trends), default=0)}"
            )
        return filtered

    def _extract_json(self, text: str) -> str:
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        return text.strip()
