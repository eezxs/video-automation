import pytest

from shared.errors import QualityGateError


@pytest.fixture
def agent():
    from agents.scene_planning_agent import ScenePlanningAgent
    return ScenePlanningAgent()


class TestScenePlanningAgent:
    def test_build_manifest(self, agent, sample_script):
        manifest = agent.build_manifest(sample_script)
        assert "scenes" in manifest
        assert len(manifest["scenes"]) == 3
        assert manifest["scenes"][0]["scene_number"] == 1
        assert manifest["scenes"][-1]["scene_number"] == 3
        assert manifest["total_duration"] == 15.0
        assert manifest["scene_count"] == 3

    def test_manifest_has_all_scene_fields(self, agent, sample_script):
        manifest = agent.build_manifest(sample_script)
        for scene in manifest["scenes"]:
            assert "scene_number" in scene
            assert "duration_seconds" in scene
            assert "visual_description" in scene
            assert "voiceover_text" in scene

    def test_build_manifest_empty_scenes(self, agent):
        script = {"hook": "test", "scenes": []}
        with pytest.raises(QualityGateError, match="Script has no scenes"):
            agent.build_manifest(script)

    def test_build_manifest_no_scenes_key(self, agent):
        script = {"hook": "test"}
        with pytest.raises(QualityGateError, match="Script has no scenes"):
            agent.build_manifest(script)

    def test_manifest_tracks_transitions(self, agent, sample_script):
        manifest = agent.build_manifest(sample_script)
        assert manifest["has_transitions"] is True
        assert "fade" in manifest["transitions"]
