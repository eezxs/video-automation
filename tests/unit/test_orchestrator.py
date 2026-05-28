import sys
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def o():
    with patch.dict(sys.modules, {"whisper": MagicMock()}):
        import agents.orchestrator as mod
    return mod


@pytest.fixture
def orchestrator(o):
    with patch.object(o, "Config") as MockConfig, \
         patch.object(o, "Storage") as MockStorage:
        cfg = MockConfig.return_value
        cfg.get.return_value = {"niche": "Tech", "target_audience": "Engineers", "content_style": "ai_video"}
        cfg.agent_config.return_value = {}
        inst = o.Orchestrator(MockConfig(), MockStorage())
        yield inst


class TestOrchestrator:
    def test_run_complete(self, orchestrator, o):
        with patch.object(o, "ResearchAgent") as MockResearch:
            research = MockResearch.return_value
            research.discover_trends.return_value = [
                {"title": "AI", "relevance_score": 9.0, "content_angles": ["angle1"]}
            ]

            with patch.object(o, "ScriptAgent") as MockScript:
                script = MockScript.return_value
                script.generate_script.return_value = {
                    "hook": "Test hook",
                    "body": ["Body"],
                    "body_paragraphs": ["Body"],
                    "cta": "Subscribe",
                    "estimated_duration_seconds": 30.0,
                    "hashtags": ["#AI"],
                    "scenes": [
                        {"scene_number": 1, "duration_seconds": 5.0,
                         "visual_description": "Scene 1", "voiceover_text": "Text",
                         "emotional_tone": "neutral", "text_overlay": "Overlay"}
                    ],
                }

                with patch.object(o, "ScenePlanningAgent") as MockScene:
                    scene = MockScene.return_value
                    scene.build_manifest.return_value = {"scenes": []}

                    with patch.object(o, "PromptAgent") as MockPrompt:
                        prompt = MockPrompt.return_value
                        prompt.build_image_prompt.return_value = "A prompt"

                        with patch.object(o, "VideoAgent") as MockVideo:
                            video = MockVideo.return_value
                            video.generate_image.return_value = "/tmp/img.png"

                            with patch.object(o, "VoiceAgent") as MockVoice:
                                voice = MockVoice.return_value
                                voice.synthesize.return_value = "/tmp/audio.wav"

                                with patch.object(o, "SubtitleAgent") as MockSub:
                                    sub = MockSub.return_value
                                    sub.process_audio.return_value = ("/tmp/sub.srt", {"segments": []})

                                    with patch.object(o, "EditingAgent") as MockEdit:
                                        edit = MockEdit.return_value
                                        edit.composite.return_value = "/tmp/final.mp4"

                                        with patch.object(o, "PublishingAgent") as MockPub:
                                            pub = MockPub.return_value
                                            pub.publish_all.return_value = {
                                                "youtube": "https://youtube.com/watch?v=abc"
                                            }

                                            with patch.object(o, "AnalyticsAgent") as MockAnalytics, \
                                                 patch.object(o, "OptimizationAgent") as MockOptimize:
                                                optimizer = MockOptimize.return_value
                                                optimizer.analyze.return_value = {
                                                    "status": "completed", "recommendations": []
                                                }

                                                import os.path
                                                with patch.object(orchestrator.storage, "copy", return_value="/tmp/copied.mp4"), \
                                                     patch.object(os.path, "exists", return_value=True):
                                                    result = orchestrator.run()
                                                    assert result["status"] == "completed"
                                                    assert result["topic"] == "AI"

    def test_run_pipeline_error(self, orchestrator, o):
        from shared.errors import PipelineError

        with patch.object(o, "ResearchAgent") as MockResearch:
            research = MockResearch.return_value
            research.discover_trends.side_effect = PipelineError("Research failed")

            result = orchestrator.run()
            assert result["status"] == "failed"
            assert "error" in result

    def test_run_id_generation(self, orchestrator):
        assert orchestrator.run_id is not None
        assert len(orchestrator.run_id) > 0
