"""CLI bridge for Tauri Desktop — runs pipeline, returns JSON results."""

import json
import os
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent


def cmd_run_pipeline() -> dict:
    """Run a full pipeline and return status + results."""
    sys.path.insert(0, str(PROJECT_DIR))
    from agents.orchestrator import Orchestrator
    from shared.config import Config
    from shared.cost_tracker import CostTracker
    from shared.storage import Storage

    config = Config()
    storage = Storage()
    tracker = CostTracker()
    orchestrator = Orchestrator(config, storage, tracker)
    result = orchestrator.run()
    return result


def cmd_get_latest_results() -> dict:
    """Read the latest pipeline result from data/logs."""
    logs_dir = PROJECT_DIR / "data" / "logs"
    if not logs_dir.exists():
        return {"status": "no_data", "message": "No pipeline runs found"}

    latest = sorted(logs_dir.glob("*.json"), reverse=True)
    if not latest:
        return {"status": "no_data", "message": "No pipeline runs found"}
    try:
        return json.loads(latest[0].read_text())
    except Exception as e:
        return {"status": "error", "message": str(e)}


def cmd_get_content_items() -> list[dict]:
    """List generated videos from data/videos."""
    videos_dir = PROJECT_DIR / "data" / "videos"
    if not videos_dir.exists():
        return []
    items = []
    for f in sorted(videos_dir.glob("*.mp4")):
        items.append({
            "id": f.stem,
            "title": f.stem.replace("_", " ").title(),
            "status": "published" if any(p.exists() for p in [
                PROJECT_DIR / "data" / "final" / f.name
            ]) else "draft",
            "path": str(f),
            "createdAt": _iso_time(f),
            "duration": 0,
            "scenes": [],
            "hook": "",
            "hashtags": [],
            "platforms": [],
            "script": "",
        })
    return items


def cmd_get_cost_report() -> dict:
    """Read the latest cost report from .costs/."""
    costs_dir = PROJECT_DIR / ".costs"
    if not costs_dir.exists():
        return {"totalCost": 0, "byAgent": [], "averagePerVideo": 0}
    reports = sorted(costs_dir.glob("*.json"), reverse=True)
    if not reports:
        return {"totalCost": 0, "byAgent": [], "averagePerVideo": 0}
    try:
        data = json.loads(reports[0].read_text())
        return {
            "totalCost": data.get("total", 0),
            "byAgent": [
                {"agent": k, "cost": v.get("cost", 0), "model": v.get("model", "")}
                for k, v in data.get("by_agent", {}).items()
            ],
            "averagePerVideo": data.get("total", 0),
        }
    except Exception:
        return {"totalCost": 0, "byAgent": [], "averagePerVideo": 0}


def cmd_save_config() -> dict:
    """Save Desktop config from stdin to agents.yaml."""
    try:
        config_data = json.loads(sys.stdin.read())
    except json.JSONDecodeError as e:
        return {"status": "error", "message": f"Invalid JSON: {e}"}

    config_path = PROJECT_DIR / "config" / "agents.yaml"
    existing = {}
    if config_path.exists():
        import yaml
        existing = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}

    env = existing.get("env", {})
    env.update({
        "niche": config_data.get("niche", env.get("niche", "")),
        "target_audience": config_data.get("target_audience", env.get("target_audience", "")),
        "videos_per_day": config_data.get("videos_per_day", env.get("videos_per_day", 1)),
        "content_style": config_data.get("content_style", env.get("content_style", "ai_video")),
        "content_language": config_data.get("content_language", env.get("content_language", "en")),
        "voice_gender": config_data.get("voice_gender", env.get("voice_gender", "male")),
        "voice_style": config_data.get("voice_style", env.get("voice_style", "natural")),
        "target_countries": config_data.get("target_countries", env.get("target_countries", ["US", "GB", "CA", "AU"])),
        "gemini_api_key": config_data.get("gemini_api_key", env.get("gemini_api_key", "")),
        "youtube_api_key": config_data.get("youtube_api_key", env.get("youtube_api_key", "")),
        "tiktok_access_token": config_data.get("tiktok_access_token", env.get("tiktok_access_token", "")),
        "instagram_access_token": config_data.get("instagram_access_token", env.get("instagram_access_token", "")),
    })
    existing["env"] = env

    import yaml
    config_path.write_text(yaml.dump(existing, default_flow_style=False), encoding="utf-8")
    return {"status": "ok", "path": str(config_path)}


def _iso_time(path: Path) -> str:
    from datetime import datetime
    mtime = os.path.getmtime(path)
    return datetime.fromtimestamp(mtime).isoformat()


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "run_pipeline"
    handlers = {
        "run_pipeline": cmd_run_pipeline,
        "get_latest_results": cmd_get_latest_results,
        "get_content_items": cmd_get_content_items,
        "get_cost_report": cmd_get_cost_report,
        "save_config": cmd_save_config,
    }
    handler = handlers.get(command)
    if not handler:
        print(json.dumps({"status": "error", "message": f"Unknown command: {command}"}))
        sys.exit(1)

    result = handler()
    print(json.dumps(result, default=str))


if __name__ == "__main__":
    main()
