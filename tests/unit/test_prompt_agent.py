import tempfile

import pytest


@pytest.fixture
def agent():
    from agents.prompt_agent import PromptAgent
    with tempfile.TemporaryDirectory() as tmp:
        yield PromptAgent(tmp)


class TestPromptAgent:
    def test_build_image_prompt(self, agent):
        scene = {
            "scene_number": 1,
            "visual_description": "A futuristic city at night",
            "emotional_tone": "mysterious",
        }
        prompt = agent.build_image_prompt(scene)
        assert "futuristic city" in prompt
        assert "mysterious" in prompt
        assert "9:16" in prompt

    def test_build_image_prompt_minimal(self, agent):
        scene = {"scene_number": 3, "visual_description": "Abstract art"}
        prompt = agent.build_image_prompt(scene)
        assert "Abstract art" in prompt

    def test_build_voice_prompt(self, agent):
        scene = {"voiceover_text": "Hello world"}
        assert agent.build_voice_prompt(scene) == "Hello world"

    def test_build_video_prompt(self, agent):
        scene = {"visual_description": "Robot dancing"}
        prompt = agent.build_video_prompt(scene)
        assert "Robot dancing" in prompt

    def test_build_publish_metadata(self, agent):
        script = {
            "hook": "Best AI tools 2026",
            "body": ["Tool one", "Tool two"],
            "hashtags": ["#AI", "#Tools"],
        }
        meta = agent.build_publish_metadata(script)
        assert meta["title"] == "Best AI tools 2026"
        assert "#AI" in meta["description"]
        assert "#Tools" in meta["tags"]
