from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def agent():
    from agents.research_agent import ResearchAgent
    with patch("agents.research_agent.Config") as MockConfig:
        cfg = MockConfig.return_value
        cfg.get.return_value = {}
        cfg.agent_config.return_value = {}
        yield ResearchAgent()


class TestResearchAgent:
    def test_extract_json_code_block(self, agent):
        text = "```json\n{\"trends\": [{\"title\": \"AI\"}]}\n```"
        result = agent._extract_json(text)
        assert result == "{\"trends\": [{\"title\": \"AI\"}]}"

    def test_extract_json_plain(self, agent):
        text = "[{\"title\": \"AI\"}]"
        result = agent._extract_json(text)
        assert result == text

    def test_extract_json_backtick_only(self, agent):
        text = "```\n{\"title\": \"AI\"}\n```"
        result = agent._extract_json(text)
        assert result == "{\"title\": \"AI\"}"

    def test_discover_trends_cached(self, agent):
        with patch.object(agent.cache, "get", return_value=[{"title": "cached"}]):
            result = agent.discover_trends("Tech", "Engineers")
            assert result == [{"title": "cached"}]

    def test_discover_trends_api_success(self, agent):
        mock_response = MagicMock()
        mock_response.text = "```json\n{\"trends\": [{\"title\": \"AI in Healthcare\", \"relevance_score\": 8.5, \"engagement_velocity\": 9.0, \"competition_level\": \"medium\", \"lifecycle_stage\": \"growing\"}]}\n```"

        mock_model = MagicMock()
        mock_model.generate_content.return_value = mock_response

        with patch.object(agent, "_get_model", return_value=mock_model):
            with patch.object(agent.cache, "set"):
                result = agent.discover_trends("Tech", "Engineers")
                assert len(result) == 1
                assert result[0]["title"] == "AI in Healthcare"

    def test_discover_trends_missing_api_key(self, agent):
        agent.config.get.return_value = {}
        with patch("shared.llm.is_ollama_available", return_value=False):
            with pytest.raises(Exception):
                agent._get_model()
