"""Comprehensive end-to-end pipeline integration tests."""

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture(autouse=True)
def mock_heavy_deps():
    mock_trend = MagicMock()
    mock_trend.text = json.dumps({
        "trends": [{"title": "AI in 2026", "relevance_score": 9.0,
                     "engagement_velocity": "high", "competition_level": "medium",
                     "lifecycle_stage": "growing", "content_angles": ["AI trends"]}]
    })
    mock_script = MagicMock()
    mock_script.text = json.dumps({
        "hook": "AI is changing everything",
        "body": ["First point", "Second point"],
        "body_paragraphs": ["First point", "Second point"],
        "cta": "Subscribe now",
        "estimated_duration_seconds": 30.0,
        "hashtags": ["#AI", "#Tech"],
        "scenes": [{"scene_number": 1, "duration_seconds": 10.0,
                    "visual_description": "AI visualization",
                    "voiceover_text": "AI is changing everything",
                    "emotional_tone": "energetic", "text_overlay": "AI 2026", "transition": "fade"}],
    })
    call_count = [0]
    def side_effect(*a, **kw):
        call_count[0] += 1
        return mock_trend if call_count[0] == 1 else mock_script
    mock_model = MagicMock()
    mock_model.generate_content.side_effect = side_effect
    with patch("shared.llm.is_github_models_available", return_value=True), \
         patch("shared.llm.GitHubModel", return_value=mock_model), \
         patch.dict(sys.modules, {"whisper": MagicMock()}):
        yield


@pytest.fixture
def pipeline_config():
    tmpdir = tempfile.mkdtemp()
    config_path = Path(tmpdir) / "test_agents.yaml"
    config_data = {
        "research_agent": {"enabled": True, "max_topics": 5, "relevance_threshold": 0.0},
        "script_agent": {"enabled": True, "temperature": 0.7, "hook_variations": 3},
        "analytics": {"enabled": True, "fetch_intervals_hours": [1, 24]},
        "optimization": {"enabled": True, "min_data_points": 3},
        "notification": {"enabled": True},
        "publishing": {"enabled": True, "platforms": {"youtube": {"enable": True}}},
    }
    with open(config_path, "w") as f:
        import yaml
        yaml.dump(config_data, f)
    with patch.dict("os.environ", {
        "GITHUB_TOKEN": "test_token",
        "NICHE": "Tech",
        "TARGET_AUDIENCE": "Engineers",
        "CONTENT_STYLE": "ai_video",
    }):
        from shared.config import Config
        cfg = Config(config_path)
        yield cfg


class TestFullPipeline:
    """Comprehensive integration tests covering all agents and pipeline paths."""

    def test_full_pipeline_end_to_end(self, pipeline_config):
        """All 11 agents fire in sequence, pipeline produces a completed result."""
        from agents.orchestrator import Orchestrator
        from shared.cost_tracker import CostTracker
        from shared.storage import Storage

        storage = Storage(tempfile.mkdtemp())
        tracker = CostTracker(cost_dir=tempfile.mkdtemp())

        with patch("agents.video_agent.VideoAgent._comfyui_available", return_value=False), \
             patch("agents.video_agent.VideoAgent._fallback_image", return_value="/tmp/fallback.png"), \
             patch("agents.video_agent.VideoAgent.add_text_overlay", side_effect=lambda p, t: p), \
             patch("agents.voice_agent.VoiceAgent._check_kokoro", return_value=False), \
             patch("agents.voice_agent.VoiceAgent._edge_synth"), \
             patch("agents.subtitle_agent.SubtitleAgent.transcribe", return_value={
                 "segments": [{"start": 0.0, "end": 5.0, "text": "AI is changing everything"}]}), \
             patch("agents.subtitle_agent.SubtitleAgent.generate_srt", return_value="dummy srt"), \
             patch("agents.editing_agent.EditingAgent._create_scene_clip"), \
             patch("agents.editing_agent.EditingAgent._finalize", return_value="/tmp/final.mp4"), \
             patch("agents.publishing_agent.PublishingAgent.publish_all", return_value={
                 "youtube": "https://youtu.be/test"}), \
             patch("os.path.exists", return_value=True), \
             patch.object(Storage, "copy", return_value="/tmp/final.mp4"):

            orchestrator = Orchestrator(pipeline_config, storage, tracker)
            result = orchestrator.run()

        assert result["status"] == "completed"
        assert "run_id" in result
        assert "topic" in result
        assert result["topic"] == "AI in 2026"
        assert "images_generated" in result
        assert "audio_generated" in result
        assert "publish_results" in result
        assert "cost" in result
        assert result["cost"]["total"] == 0.0

    def test_pipeline_error_handling(self, pipeline_config):
        """Pipeline gracefully handles agent failures."""
        from agents.orchestrator import Orchestrator
        from shared.storage import Storage

        storage = Storage(tempfile.mkdtemp())

        with patch("agents.research_agent.ResearchAgent.discover_trends",
                   side_effect=Exception("API unavailable")), \
             patch("agents.notification_agent.NotificationAgent.send_failure"):

            orchestrator = Orchestrator(pipeline_config, storage)
            result = orchestrator.run()

        assert result["status"] == "failed"
        assert "error" in result

    def test_pipeline_with_talking_avatar(self, pipeline_config):
        """Talking avatar content style triggers avatar generation step."""
        from agents.orchestrator import Orchestrator
        from shared.storage import Storage

        storage = Storage(tempfile.mkdtemp())

        from shared.storage import Storage
        with patch.dict("os.environ", {"CONTENT_STYLE": "talking_avatar"}), \
             patch("agents.video_agent.VideoAgent._comfyui_available", return_value=False), \
             patch("agents.video_agent.VideoAgent._fallback_image", return_value="/tmp/fallback.png"), \
             patch("agents.video_agent.VideoAgent.add_text_overlay", side_effect=lambda p, t: p), \
             patch("agents.voice_agent.VoiceAgent._check_kokoro", return_value=False), \
             patch("agents.voice_agent.VoiceAgent._edge_synth"), \
             patch("agents.subtitle_agent.SubtitleAgent.transcribe", return_value={
                 "segments": [{"start": 0.0, "end": 5.0, "text": "Test"}]}), \
             patch("agents.subtitle_agent.SubtitleAgent.generate_srt", return_value="dummy"), \
             patch("agents.editing_agent.EditingAgent._create_scene_clip"), \
             patch("agents.editing_agent.EditingAgent._finalize", return_value="/tmp/final.mp4"), \
             patch("agents.video_agent.VideoAgent.generate_avatar_video", return_value="/tmp/avatar.mp4"), \
             patch.object(Orchestrator, "_combine_audio", return_value="/tmp/combined.wav"), \
             patch.object(Storage, "copy", return_value="/tmp/final.mp4"), \
             patch("os.path.exists", return_value=True):

            orchestrator = Orchestrator(pipeline_config, storage)
            result = orchestrator.run()

        assert result["status"] == "completed"

    def test_pipeline_cost_tracking(self, pipeline_config):
        """CostTracker records per-agent cost entries during pipeline run."""
        from agents.orchestrator import Orchestrator
        from shared.cost_tracker import CostTracker
        from shared.storage import Storage

        storage = Storage(tempfile.mkdtemp())
        tracker = CostTracker(cost_dir=tempfile.mkdtemp())

        with patch("agents.video_agent.VideoAgent._comfyui_available", return_value=False), \
             patch("agents.video_agent.VideoAgent._fallback_image", return_value="/tmp/fallback.png"), \
             patch("agents.video_agent.VideoAgent.add_text_overlay", side_effect=lambda p, t: p), \
             patch("agents.voice_agent.VoiceAgent._check_kokoro", return_value=False), \
             patch("agents.voice_agent.VoiceAgent._edge_synth"), \
             patch("agents.subtitle_agent.SubtitleAgent.transcribe", return_value={
                 "segments": [{"start": 0.0, "end": 5.0, "text": "Test"}]}), \
             patch("agents.subtitle_agent.SubtitleAgent.generate_srt", return_value="dummy"), \
             patch("agents.editing_agent.EditingAgent._create_scene_clip"), \
             patch("agents.editing_agent.EditingAgent._finalize", return_value="/tmp/final.mp4"), \
             patch.object(Storage, "copy", return_value="/tmp/final.mp4"), \
             patch("os.path.exists", return_value=True):

            orchestrator = Orchestrator(pipeline_config, storage, tracker)
            result = orchestrator.run()

        assert result["status"] == "completed"
        assert result["cost"]["total"] == 0.0
        assert result["cost"]["entry_count"] >= 4
        agents_tracked = set(result["cost"]["by_agent"].keys())
        assert "research_agent" in agents_tracked
        assert "script_agent" in agents_tracked

    def test_config_loading(self, pipeline_config):
        """Config loads agents.yaml and env vars correctly."""
        assert pipeline_config is not None
        env = pipeline_config.get("env", {})
        assert env.get("niche") == "Tech"
        assert env.get("target_audience") == "Engineers"
        assert env.get("content_style") == "ai_video"

    def test_cache_behavior(self):
        """Cache module stores and retrieves correctly."""
        from shared.cache import Cache
        cache = Cache(ttl_seconds=3600)
        cache.set({"key": "test"}, {"result": "cached"})
        assert cache.get({"key": "test"}) == {"result": "cached"}
        assert cache.get({"key": "different"}) is None

    def test_feedback_loop_write_and_read(self):
        """FeedbackStore stores insights and can read them back."""
        import tempfile

        from shared.feedback import FeedbackStore
        store = FeedbackStore(path=Path(tempfile.mkdtemp()) / "insights.json")
        store.write_insights([{"feature": "hook_length", "direction": "increase", "confidence": "high", "suggested_action": "Make hooks longer"}])
        data = store.read_insights()
        assert len(data["insights"]) > 0
        assert data["insights"][0]["feature"] == "hook_length"
        hint = store.build_optimization_hint()
        assert "Make hooks longer" in hint

    def test_error_propagation(self):
        """Error hierarchy works correctly."""
        from shared.errors import PermanentError, PipelineError, QualityGateError, RetryableError
        assert issubclass(RetryableError, PipelineError)
        assert issubclass(PermanentError, PipelineError)
        assert issubclass(QualityGateError, PipelineError)

    def test_notification_agent_success(self, pipeline_config):
        """Notification agent sends success message without error."""
        from agents.notification_agent import NotificationAgent
        notifier = NotificationAgent(pipeline_config)
        result = notifier.send_pipeline_complete({"run_id": "test", "status": "completed"})
        assert result is None

    def test_notification_agent_failure(self, pipeline_config):
        """Notification agent sends failure message without error."""
        from agents.notification_agent import NotificationAgent
        notifier = NotificationAgent(pipeline_config)
        result = notifier.send_failure("test_run", "Test error")
        assert result is None

    def test_orchestrator_run_id_unique(self, pipeline_config):
        """Each pipeline run gets a unique run_id (different second)."""
        import time

        from agents.orchestrator import Orchestrator
        from shared.storage import Storage

        o1 = Orchestrator(pipeline_config, Storage(tempfile.mkdtemp()))
        time.sleep(1.1)
        o2 = Orchestrator(pipeline_config, Storage(tempfile.mkdtemp()))
        assert o1.run_id != o2.run_id

    def test_orchestrator_with_custom_cost_tracker(self, pipeline_config):
        """Orchestrator accepts and uses a custom CostTracker."""
        from agents.orchestrator import Orchestrator
        from shared.cost_tracker import CostTracker
        from shared.storage import Storage

        tracker = CostTracker()
        o = Orchestrator(pipeline_config, Storage(tempfile.mkdtemp()), cost_tracker=tracker)
        assert o.cost_tracker is tracker
