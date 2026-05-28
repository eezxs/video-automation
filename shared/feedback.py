"""Feedback Store — shared storage for optimization insights.

Research Agent and Script Agent read from this store to adjust
their prompts based on what the Optimization Agent has learned.
"""

import json
import logging
from pathlib import Path

log = logging.getLogger("feedback")

FEEDBACK_FILE = Path(__file__).parent.parent / ".feedback" / "insights.json"


class FeedbackStore:
    def __init__(self, path: str | Path = FEEDBACK_FILE):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write_insights(self, recommendations: list[dict]):
        data = {
            "insights": recommendations,
            "applied_at": __import__("datetime").datetime.now().isoformat(),
        }
        with open(self.path, "w") as f:
            json.dump(data, f, indent=2)
        log.info(f"Feedback: {len(recommendations)} insights written")

    def read_insights(self) -> dict:
        if not self.path.exists():
            return {"insights": [], "applied_at": None}
        try:
            return json.loads(self.path.read_text())
        except (json.JSONDecodeError, Exception):
            return {"insights": [], "applied_at": None}

    def build_optimization_hint(self) -> str:
        data = self.read_insights()
        insights = data.get("insights", [])
        if not insights:
            return ""

        parts = ["Past performance data suggests:"]
        for r in insights:
            action = r.get("suggested_action", "")
            confidence = r.get("confidence", "low")
            if confidence == "high":
                parts.append(f"- {action}")
            else:
                parts.append(f"- Consider: {action}")
        return "\n".join(parts)
