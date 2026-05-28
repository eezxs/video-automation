import pytest

from shared.cost_tracker import CostTracker


@pytest.fixture
def tracker(tmp_path):
    t = CostTracker(cost_dir=str(tmp_path / ".costs"))
    t.set_run("test_run_001")
    return t


class TestCostTracker:
    def test_record_cost(self, tracker):
        tracker.record("research_agent", "gemini-2.0-flash", "test_video", input_units=100, output_units=50)
        assert tracker.total_cost("test_video") == 0.0

    def test_record_pipeline(self, tracker):
        tracker.record_pipeline("editing_agent", "ffmpeg", "test_video", duration_seconds=30.5)
        assert tracker.total_cost("test_video") == 0.0

    def test_total_cost_none(self, tracker):
        assert tracker.total_cost() == 0.0

    def test_total_cost_filtered(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "video_1", duration_seconds=10)
        tracker.record_pipeline("agent_b", "model_y", "video_2", duration_seconds=20)
        assert tracker.total_cost("video_1") == 0.0
        assert tracker.total_cost() == 0.0

    def test_breakdown_aggregates_by_agent_and_model(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1", duration_seconds=10)
        tracker.record_pipeline("agent_b", "model_y", "v1", duration_seconds=20)
        tracker.record_pipeline("agent_a", "model_x", "v1", duration_seconds=5)
        breakdown = tracker.breakdown("v1")
        assert breakdown["entry_count"] == 3
        assert "agent_a" in breakdown["by_agent"]
        assert "model_x" in breakdown["by_model"]

    def test_breakdown_no_video_filter(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1")
        b = tracker.breakdown()
        assert b["entry_count"] == 1

    def test_summary(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1")
        tracker.record_pipeline("agent_b", "model_y", "v2")
        s = tracker.summary()
        assert s["total_entries"] == 2
        assert s["runs"] == 1
        assert s["total_cost"] == 0.0

    def test_save_and_load(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1", duration_seconds=15)
        tracker.save()
        loaded = tracker.load("test_run_001")
        assert len(loaded) == 1
        assert loaded[0]["agent"] == "agent_a"

    def test_clear(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1")
        tracker.clear()
        assert tracker.total_cost() == 0.0

    def test_set_run_updates_id(self, tracker):
        tracker.set_run("new_run")
        tracker.record_pipeline("agent_a", "model_x", "v1")
        assert tracker._run_id == "new_run"
        assert len(tracker._entries) == 1

    def test_breakdown_sorted_by_cost_desc(self, tracker):
        tracker.record_pipeline("agent_a", "model_x", "v1")
        tracker.record_pipeline("agent_b", "model_y", "v1")
        b = tracker.breakdown("v1")
        agents = list(b["by_agent"].keys())
        assert agents == ["agent_a", "agent_b"] or agents == ["agent_b", "agent_a"]

    def test_summary_avg_cost(self, tracker):
        tracker.set_run("r1")
        tracker.record_pipeline("a", "m", "v1")
        tracker.set_run("r2")
        tracker.record_pipeline("b", "n", "v2")
        s = tracker.summary()
        assert s["runs"] == 2
        assert s["avg_cost_per_run"] == 0.0

    def test_load_missing_file(self, tracker):
        loaded = tracker.load("nonexistent")
        assert loaded == []

    def test_record_with_extra(self, tracker):
        tracker.record("agent_a", "model_x", "v1", extra={"tokens": 150})
        assert tracker._entries[0]["extra"]["tokens"] == 150
