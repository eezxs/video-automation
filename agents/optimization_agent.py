"""Optimization Agent — correlates video features with performance metrics, closes feedback loop."""

import json
import logging
import math
from datetime import datetime
from pathlib import Path

from shared.config import Config
from shared.feedback import FeedbackStore
from shared.storage import Storage

log = logging.getLogger("optimization_agent")


class OptimizationAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.cfg = self.config.agent_config("optimization")
        self._recommendations = []

    def analyze(self, video_ids: list[str] | None = None) -> dict:
        analytics = self._load_all_analytics(video_ids)
        if len(analytics) < self.cfg.get("min_data_points", 7):
            return {
                "status": "insufficient_data",
                "data_points": len(analytics),
                "required": self.cfg.get("min_data_points", 7),
                "recommendations": [],
            }

        features = self._extract_features(analytics)
        correlations = self._compute_correlations(features)
        recommendations = self._generate_recommendations(correlations)
        self._recommendations = recommendations

        result = {
            "status": "completed",
            "data_points": len(analytics),
            "analyzed_at": datetime.now().isoformat(),
            "correlations": correlations,
            "recommendations": recommendations,
        }

        self._save_result(result)

        if recommendations:
            FeedbackStore().write_insights(recommendations)

        if self.cfg.get("auto_apply", True) and recommendations:
            self._auto_apply(recommendations)

        return result

    def _load_all_analytics(self, video_ids: list[str] | None) -> list[dict]:
        analytics = []
        base = Path(self.storage.base) / "analytics"
        if not base.exists():
            return analytics
        for f in base.iterdir():
            if f.suffix == ".json":
                try:
                    data = json.loads(f.read_text())
                    if "error" not in data:
                        analytics.append(data)
                except (json.JSONDecodeError, Exception):
                    continue
        return analytics

    def _extract_features(self, analytics: list[dict]) -> list[dict]:
        enriched = []
        for entry in analytics:
            pid = entry.get("platform_video_id", "")
            script_data = self._load_script_data(pid)
            enriched.append({
                **entry,
                "hook_length": script_data.get("hook_length", 0),
                "scene_count": script_data.get("scenes", 3),
                "hashtag_count": script_data.get("hashtag_count", 0),
                "duration_seconds": script_data.get("duration", 30),
                "content_style": script_data.get("content_style", "ai_video"),
            })
        return enriched

    def _load_script_data(self, video_id: str) -> dict:
        base = Path(self.storage.base) / "scripts"
        if not base.exists():
            return {}
        for f in base.iterdir():
            if f.suffix == ".json" and video_id in f.name:
                try:
                    return json.loads(f.read_text())
                except json.JSONDecodeError:
                    pass
        return {}

    def _compute_correlations(self, features: list[dict]) -> dict:
        if len(features) < 3:
            return {}

        def pearson_r(xs: list[float], ys: list[float]) -> float:
            n = len(xs)
            if n < 3:
                return 0.0
            sum_x = sum(xs)
            sum_y = sum(ys)
            sum_xy = sum(a * b for a, b in zip(xs, ys))
            sum_x2 = sum(a * a for a in xs)
            sum_y2 = sum(b * b for b in ys)
            num = n * sum_xy - sum_x * sum_y
            den = math.sqrt((n * sum_x2 - sum_x * sum_x) * (n * sum_y2 - sum_y * sum_y))
            if den == 0:
                return 0.0
            r = num / den
            return max(-1.0, min(1.0, r))

        views = [f.get("views", 0) for f in features]
        completion = [f.get("completion_rate", 0) for f in features]

        feature_cols = ["hook_length", "scene_count", "hashtag_count", "duration_seconds"]
        correlations = {}
        for col in feature_cols:
            vals = [f.get(col, 0) for f in features]
            r_views = pearson_r(vals, views)
            r_completion = pearson_r(vals, completion)
            correlations[col] = {
                "r_with_views": round(r_views, 4),
                "r_with_completion": round(r_completion, 4),
                "direction": "positive" if r_views > 0 else "negative",
            }

        correlations["sample_size"] = len(features)
        return correlations

    def _generate_recommendations(self, correlations: dict) -> list[dict]:
        recs = []
        for feature, stats in correlations.items():
            if feature == "sample_size":
                continue
            r = stats.get("r_with_views", 0)
            if abs(r) >= 0.3:
                recs.append({
                    "feature": feature,
                    "correlation": r,
                    "direction": stats["direction"],
                    "suggested_action": (
                        f"{'Increase' if r > 0 else 'Decrease'} {feature} "
                        f"(correlation: {r:.2f})"
                    ),
                    "confidence": "high" if abs(r) >= 0.6 else "medium",
                })

        return recs

    def _auto_apply(self, recommendations: list[dict]):
        try:
            config_path = Path(__file__).parent.parent / "config" / "agents.yaml"
            if not config_path.exists():
                log.warning("agents.yaml not found, cannot auto-apply")
                return

            import yaml

            with open(config_path) as f:
                raw = yaml.safe_load(f)

            changed = False
            for rec in recommendations:
                feature = rec["feature"]
                action = rec["suggested_action"].lower()
                if feature == "scene_count" and "increase" in action:
                    current = raw.get("scene_planning_agent", {}).get("max_scenes", 8)
                    raw.setdefault("scene_planning_agent", {})["max_scenes"] = min(current + 1, 12)
                    changed = True
                elif feature == "hashtag_count" and "increase" in action:
                    log.info("Hashtag count optimization noted (applied at script time)")
                    changed = True
                elif feature == "hook_length" and "decrease" in action:
                    log.info("Hook length optimization noted (applied at script time)")
                    changed = True

            if changed:
                with open(config_path, "w") as f:
                    yaml.dump(raw, f, default_flow_style=False)
                log.info("Auto-applied optimization recommendations to agents.yaml")
        except Exception as e:
            log.warning(f"Auto-apply failed: {e}")

    def _save_result(self, result: dict):
        key = f"optimization_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.storage.write("logs", f"{key}.json", json.dumps(result, indent=2).encode())

    @property
    def recommendations(self) -> list[dict]:
        return self._recommendations
