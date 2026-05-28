from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def agent():
    from agents.optimization_agent import OptimizationAgent
    with patch("agents.optimization_agent.Config") as MockConfig, \
         patch("agents.optimization_agent.Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {"min_data_points": 3, "auto_apply": False}
        cfg.agent_config.return_value = {"min_data_points": 3, "auto_apply": False}
        yield OptimizationAgent(MockConfig(), MockStorage())


class TestOptimizationAgent:
    def test_analyze_insufficient_data(self, agent):
        result = agent.analyze()
        assert result["status"] == "insufficient_data"

    def test_analyze_with_data(self, agent):
        agent._load_all_analytics = MagicMock(return_value=[
            {"platform_video_id": "v1", "platform": "youtube", "views": 1000, "completion_rate": 0.5},
            {"platform_video_id": "v2", "platform": "youtube", "views": 2000, "completion_rate": 0.7},
            {"platform_video_id": "v3", "platform": "youtube", "views": 500, "completion_rate": 0.3},
        ])
        agent._load_script_data = MagicMock(return_value={
            "hook_length": 10, "scenes": 4, "hashtag_count": 5, "duration": 30,
        })
        result = agent.analyze()
        assert result["status"] == "completed"
        assert "correlations" in result
        assert "recommendations" in result

    def test_pearson_r_perfect_positive(self, agent):
        xs = [1, 2, 3, 4, 5]
        ys = [2, 4, 6, 8, 10]
        r = agent._compute_correlations([
            {"views": y, "completion_rate": 0.5, "hook_length": x,
             "scene_count": 3, "hashtag_count": 3, "duration_seconds": 30}
            for x, y in zip(xs, ys)
        ])
        assert abs(r.get("hook_length", {}).get("r_with_views", 0) - 1.0) < 0.01

    def test_pearson_r_no_correlation(self, agent):
        xs = [1, 2, 3, 4, 5]
        ys = [3, 3, 3, 3, 3]
        r = agent._compute_correlations([
            {"views": y, "completion_rate": 0.5, "hook_length": x,
             "scene_count": 3, "hashtag_count": 3, "duration_seconds": 30}
            for x, y in zip(xs, ys)
        ])
        assert abs(r.get("hook_length", {}).get("r_with_views", 1)) < 0.01

    def test_generate_recommendations(self, agent):
        corr = {
            "hook_length": {"r_with_views": 0.8, "r_with_completion": 0.5, "direction": "positive"},
            "hashtag_count": {"r_with_views": -0.4, "r_with_completion": -0.2, "direction": "negative"},
        }
        recs = agent._generate_recommendations(corr)
        assert len(recs) == 2
        assert any(r["feature"] == "hook_length" for r in recs)
        assert any(r["feature"] == "hashtag_count" for r in recs)

    def test_generate_recommendations_weak_corr(self, agent):
        corr = {
            "hook_length": {"r_with_views": 0.1, "r_with_completion": 0.0, "direction": "positive"},
        }
        recs = agent._generate_recommendations(corr)
        assert len(recs) == 0
