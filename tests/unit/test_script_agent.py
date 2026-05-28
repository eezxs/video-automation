from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def agent():
    with patch("agents.script_agent.Config") as MockConfig:
        cfg = MockConfig.return_value
        cfg.get.return_value = {"github_token": "test", "niche": "Tech", "target_audience": "Engineers", "content_style": "ai_video", "content_language": "en", "voice_style": "natural"}
        cfg.agent_config.return_value = {"temperature": 0.7, "hook_variations": 3}
        from agents.script_agent import ScriptAgent
        yield ScriptAgent()


class TestScriptAgent:
    def test_generate_script_structure(self, agent):
        mock_response = MagicMock()
        mock_response.text = """```json
{
  "hook": "What if AI could diagnose you?",
  "body": ["AI is transforming healthcare."],
  "cta": "Subscribe!",
  "estimated_duration_seconds": 30.0,
  "hashtags": ["#AI", "#Health"],
  "scenes": [
    {
      "scene_number": 1,
      "duration_seconds": 5.0,
      "visual_description": "AI scan",
      "voiceover_text": "AI can diagnose."
    }
  ]
}
```"""
        mock_model = MagicMock()
        mock_model.generate_content.return_value = mock_response
        with patch.object(agent, "_get_model", return_value=mock_model):
            result = agent.generate_script("AI in Healthcare", "How AI is transforming diagnosis")
            assert result["hook"] == "What if AI could diagnose you?"
            assert len(result["scenes"]) == 1
            assert result["hashtags"] == ["#AI", "#Health"]
            assert result["topic"] == "AI in Healthcare"
            assert result["content_angle"] == "How AI is transforming diagnosis"

    def test_extract_json_code_block(self, agent):
        text = "```json\n{\"key\": \"value\"}\n```"
        assert agent._extract_json(text) == '{"key": "value"}'

    def test_extract_json_plain(self, agent):
        text = '{"key": "value"}'
        assert agent._extract_json(text) == text

    def test_extract_json_generic_backtick(self, agent):
        text = "```\nplain text\n```"
        assert agent._extract_json(text) == "plain text"
