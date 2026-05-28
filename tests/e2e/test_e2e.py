"""E2E tests: full pipeline, desktop bridge, error recovery."""

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


def _make_config(tmpdir: str) -> Path:
    cfg = {
        "research_agent": {"enabled": True, "max_topics": 5, "relevance_threshold": 0.0},
        "script_agent": {"enabled": True, "temperature": 0.7, "hook_variations": 3},
        "music_generation": {"enabled": True, "model": "facebook/musicgen-small"},
        "analytics": {"enabled": True, "fetch_intervals_hours": [1, 24]},
        "optimization": {"enabled": True, "min_data_points": 3},
        "notification": {"enabled": True},
        "publishing": {"enabled": True, "platforms": {"youtube": {"enable": True}}},
    }
    path = Path(tmpdir) / "e2e_agents.yaml"
    import yaml
    with open(path, "w") as f:
        yaml.dump(cfg, f)
    return path


def _mock_llm():
    """Return a mock LLM model that returns valid trend/script responses."""
    mock_trend = MagicMock()
    mock_trend.text = json.dumps({
        "trends": [{"title": "E2E Test Topic", "relevance_score": 9.0,
                     "engagement_velocity": "high", "competition_level": "low",
                     "lifecycle_stage": "growing", "content_angles": ["E2E angle"]}]
    })
    mock_script = MagicMock()
    mock_script.text = json.dumps({
        "hook": "E2E test hook",
        "body": ["Point 1", "Point 2"],
        "body_paragraphs": ["Point 1", "Point 2"],
        "cta": "Subscribe",
        "estimated_duration_seconds": 15.0,
        "hashtags": ["#E2E", "#Test"],
        "scenes": [{"scene_number": 1, "duration_seconds": 10.0,
                    "visual_description": "E2E visual",
                    "voiceover_text": "E2E voiceover",
                    "emotional_tone": "neutral", "text_overlay": "E2E", "transition": "cut"}],
    })
    call_count = [0]
    def side_effect(*a, **kw):
        call_count[0] += 1
        return mock_trend if call_count[0] == 1 else mock_script
    mock_model = MagicMock()
    mock_model.generate_content.side_effect = side_effect
    return mock_model


class TestE2EPipeline:
    """E2E: pipeline produces correct output with all agents working."""

    def test_e2e_full_pipeline(self):
        tmp = tempfile.mkdtemp()
        from agents.orchestrator import Orchestrator
        from shared.config import Config
        from shared.cost_tracker import CostTracker
        from shared.llm import LLMFactory
        from shared.storage import Storage

        config = Config(_make_config(tmp))
        storage = Storage(tempfile.mkdtemp())
        tracker = CostTracker(cost_dir=tempfile.mkdtemp())

        with patch.object(LLMFactory, "get_model", return_value=_mock_llm()), \
             patch("agents.video_agent.VideoAgent._comfyui_available", return_value=False), \
             patch("agents.video_agent.VideoAgent._fallback_image", return_value="/tmp/e2e_fallback.png"), \
             patch("agents.video_agent.VideoAgent.add_text_overlay", side_effect=lambda p, t: p), \
             patch("agents.voice_agent.VoiceAgent._check_kokoro", return_value=False), \
             patch("agents.voice_agent.VoiceAgent._edge_synth"), \
             patch("agents.subtitle_agent.SubtitleAgent.transcribe", return_value={
                 "segments": [{"start": 0.0, "end": 5.0, "text": "E2E test"}]}), \
             patch("agents.subtitle_agent.SubtitleAgent.generate_srt", return_value="dummy"), \
             patch("agents.editing_agent.EditingAgent._create_scene_clip"), \
             patch("agents.editing_agent.EditingAgent._finalize", return_value="/tmp/e2e_final.mp4"), \
             patch.object(Storage, "copy", return_value="/tmp/e2e_final.mp4"), \
             patch("os.path.exists", return_value=True):
            orchestrator = Orchestrator(config, storage, tracker)
            result = orchestrator.run()

        assert result["status"] == "completed"
        assert result["topic"] == "E2E Test Topic"
        assert result.get("images_generated", 0) >= 1
        assert result.get("audio_generated", 0) >= 1
        assert "publish_results" in result
        assert "cost" in result
        assert result["cost"]["total"] == 0.0

    def test_e2e_pipeline_with_cost_tracking_all_agents(self):
        """Every pipeline step is recorded in cost tracker."""
        tmp = tempfile.mkdtemp()
        from agents.orchestrator import Orchestrator
        from shared.config import Config
        from shared.cost_tracker import CostTracker
        from shared.llm import LLMFactory
        from shared.storage import Storage

        config = Config(_make_config(tmp))
        storage = Storage(tempfile.mkdtemp())
        tracker = CostTracker(cost_dir=tempfile.mkdtemp())

        with patch.object(LLMFactory, "get_model", return_value=_mock_llm()), \
             patch("agents.video_agent.VideoAgent._comfyui_available", return_value=False), \
             patch("agents.video_agent.VideoAgent._fallback_image", return_value="/tmp/e2e_fb.png"), \
             patch("agents.video_agent.VideoAgent.add_text_overlay", side_effect=lambda p, t: p), \
             patch("agents.voice_agent.VoiceAgent._check_kokoro", return_value=False), \
             patch("agents.voice_agent.VoiceAgent._edge_synth"), \
             patch("agents.subtitle_agent.SubtitleAgent.transcribe", return_value={
                 "segments": [{"start": 0.0, "end": 5.0, "text": "E2E"}]}), \
             patch("agents.subtitle_agent.SubtitleAgent.generate_srt", return_value="dummy"), \
             patch("agents.editing_agent.EditingAgent._create_scene_clip"), \
             patch("agents.editing_agent.EditingAgent._finalize", return_value="/tmp/e2e_final.mp4"), \
             patch.object(Storage, "copy", return_value="/tmp/e2e_final.mp4"), \
             patch("os.path.exists", return_value=True):
            orchestrator = Orchestrator(config, storage, tracker)
            result = orchestrator.run()

        cost = result["cost"]
        assert cost["entry_count"] >= 5
        agents_seen = set(cost["by_agent"].keys())
        assert "research_agent" in agents_seen
        assert "script_agent" in agents_seen
        assert "video_agent" in agents_seen
        assert "voice_agent" in agents_seen
        assert "editing_agent" in agents_seen

    def test_e2e_pipeline_error_recovery(self):
        """Pipeline handles agent failure and returns failed status."""
        tmp = tempfile.mkdtemp()
        from agents.orchestrator import Orchestrator
        from shared.config import Config
        from shared.storage import Storage

        config = Config(_make_config(tmp))
        storage = Storage(tempfile.mkdtemp())

        with patch("agents.research_agent.ResearchAgent.discover_trends",
                   side_effect=Exception("E2E simulated failure")), \
             patch("agents.notification_agent.NotificationAgent.send_failure"):
            orchestrator = Orchestrator(config, storage)
            result = orchestrator.run()

        assert result["status"] == "failed"
        assert "error" in result
        assert "E2E simulated failure" in result["error"]


class TestE2EDesktopBridge:
    """E2E: desktop bridge script returns valid JSON for all commands."""

    def test_bridge_get_cost_report(self):
        from scripts.desktop_bridge import cmd_get_cost_report
        result = cmd_get_cost_report()
        assert "totalCost" in result
        assert "byAgent" in result
        assert "averagePerVideo" in result

    def test_bridge_get_content_items(self):
        from scripts.desktop_bridge import cmd_get_content_items
        result = cmd_get_content_items()
        assert isinstance(result, list)

    def test_bridge_save_config(self):
        from scripts.desktop_bridge import cmd_save_config
        config_data = '{"niche": "E2E Test", "target_audience": "Testers"}'
        old_stdin = sys.stdin
        try:
            sys.stdin = MagicMock()
            sys.stdin.read.return_value = config_data
            result = cmd_save_config()
            assert result["status"] == "ok"
        finally:
            sys.stdin = old_stdin

    def test_bridge_unknown_command(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "scripts.desktop_bridge", "unknown_cmd"],
            capture_output=True, text=True, timeout=10,
        )
        out = json.loads(result.stdout)
        assert out["status"] == "error"


class TestE2EErrorScenarios:
    """E2E: error propagation and edge cases."""

    def test_e2e_missing_api_key(self):
        from shared.errors import PermanentError
        cfg_data = {"env": {}, "research_agent": {"enabled": True}}
        from shared.config import Config
        from shared.ollama_client import is_ollama_available
        with patch.object(Config, "_load_env", return_value={}), \
             patch("shared.llm.is_ollama_available", return_value=False):
            cfg = Config()
            cfg._data = cfg_data
            from shared.llm import LLMFactory
            with pytest.raises(PermanentError):
                LLMFactory(cfg).get_model()

    def test_e2e_empty_content_items(self):
        """No data directory yet — bridge returns empty list."""
        from scripts.desktop_bridge import cmd_get_content_items
        result = cmd_get_content_items()
        assert result == []

    def test_e2e_pipeline_unique_run_ids(self):
        import time

        from agents.orchestrator import Orchestrator
        from shared.storage import Storage

        tmp = tempfile.mkdtemp()
        from shared.config import Config
        cfg = Config(_make_config(tmp))

        o1 = Orchestrator(cfg, Storage(tempfile.mkdtemp()))
        time.sleep(1.1)
        o2 = Orchestrator(cfg, Storage(tempfile.mkdtemp()))
        assert o1.run_id != o2.run_id
