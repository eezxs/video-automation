"""Cost-Per-Video tracking module."""

import json
import logging
from datetime import datetime
from pathlib import Path

log = logging.getLogger("cost_tracker")

MODEL_PRICING = {
    "gemini-2.0-flash": {"input_per_1k": 0.0, "output_per_1k": 0.0, "unit": "tokens", "tier": "free"},
    "gemini-2.0-flash-lite": {"input_per_1k": 0.0, "output_per_1k": 0.0, "unit": "tokens", "tier": "free"},
    "whisper-large-v3": {"per_second": 0.0, "unit": "seconds", "tier": "free"},
    "kokoro-tts": {"per_second": 0.0, "unit": "seconds", "tier": "free"},
    "edge-tts": {"per_second": 0.0, "unit": "seconds", "tier": "free"},
    "comfyui-flux": {"per_image": 0.0, "unit": "image", "tier": "free"},
    "comfyui-wan2.1": {"per_video": 0.0, "unit": "video", "tier": "free"},
    "wav2lip": {"per_video": 0.0, "unit": "video", "tier": "free"},
    "liveportrait": {"per_video": 0.0, "unit": "video", "tier": "free"},
    "ffmpeg": {"per_minute": 0.0, "unit": "minutes", "tier": "free"},
    "youtube-data-api": {"per_request": 0.0, "unit": "requests", "tier": "free"},
    "tiktok-business-api": {"per_request": 0.0, "unit": "requests", "tier": "free"},
    "instagram-graph-api": {"per_request": 0.0, "unit": "requests", "tier": "free"},
}


class CostTracker:
    def __init__(self, cost_dir: str | None = None):
        self.cost_dir = Path(cost_dir) if cost_dir else Path(__file__).parent.parent / ".costs"
        self.cost_dir.mkdir(parents=True, exist_ok=True)
        self._entries: list[dict] = []
        self._run_id: str | None = None

    def set_run(self, run_id: str):
        self._run_id = run_id

    def record(
        self,
        agent: str,
        model: str,
        video_id: str,
        input_units: float = 0,
        output_units: float = 0,
        duration_seconds: float = 0,
        extra: dict | None = None,
    ):
        pricing = MODEL_PRICING.get(model, {})
        input_cost = input_units * (pricing.get("input_per_1k", 0) / 1000)
        output_cost = output_units * (pricing.get("output_per_1k", 0) / 1000)
        duration_cost = duration_seconds * (pricing.get("per_second", 0) or pricing.get("per_minute", 0) / 60 or 0)
        total = round(input_cost + output_cost + duration_cost, 6)

        entry = {
            "timestamp": datetime.now().isoformat(),
            "run_id": self._run_id or "unknown",
            "agent": agent,
            "model": model,
            "video_id": video_id,
            "input_units": input_units,
            "output_units": output_units,
            "duration_seconds": duration_seconds,
            "cost": total,
            "tier": pricing.get("tier", "unknown"),
            "extra": extra or {},
        }
        self._entries.append(entry)
        log.debug(f"Cost: ${total:.6f} — {agent} / {model}")

    def record_pipeline(self, agent: str, model: str, video_id: str, duration_seconds: float = 0):
        self.record(agent, model, video_id, duration_seconds=duration_seconds)

    def total_cost(self, video_id: str | None = None) -> float:
        entries = self._entries
        if video_id:
            entries = [e for e in entries if e["video_id"] == video_id]
        return round(sum(e["cost"] for e in entries), 6)

    def breakdown(self, video_id: str | None = None) -> dict:
        entries = self._entries
        if video_id:
            entries = [e for e in entries if e["video_id"] == video_id]
        by_agent: dict[str, float] = {}
        by_model: dict[str, float] = {}
        total = 0.0
        for e in entries:
            by_agent[e["agent"]] = round(by_agent.get(e["agent"], 0) + e["cost"], 6)
            by_model[e["model"]] = round(by_model.get(e["model"], 0) + e["cost"], 6)
            total += e["cost"]
        return {
            "total": round(total, 6),
            "by_agent": dict(sorted(by_agent.items(), key=lambda x: -x[1])),
            "by_model": dict(sorted(by_model.items(), key=lambda x: -x[1])),
            "entry_count": len(entries),
        }

    def summary(self) -> dict:
        entries = self._entries
        total = sum(e["cost"] for e in entries)
        by_run: dict[str, float] = {}
        for e in entries:
            by_run[e["run_id"]] = round(by_run.get(e["run_id"], 0) + e["cost"], 6)
        return {
            "total_cost": round(total, 6),
            "total_entries": len(entries),
            "runs": len(by_run),
            "by_run": by_run,
            "avg_cost_per_run": round(total / len(by_run), 6) if by_run else 0,
        }

    def save(self):
        path = self.cost_dir / f"costs_{self._run_id or 'unknown'}.json"
        with open(path, "w") as f:
            json.dump({"entries": self._entries, "breakdown": self.breakdown()}, f, indent=2)
        log.info(f"Cost report saved: {path}")

    def load(self, run_id: str) -> list[dict]:
        path = self.cost_dir / f"costs_{run_id}.json"
        if not path.exists():
            return []
        with open(path) as f:
            data = json.load(f)
        self._entries = data.get("entries", [])
        return self._entries

    def clear(self):
        self._entries.clear()
