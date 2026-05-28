"""Pipeline Orchestrator — runs the full content pipeline end-to-end."""

import json
import logging
import os
import tempfile as tf
from datetime import datetime

from shared.config import Config
from shared.cost_tracker import CostTracker
from shared.errors import PipelineError, QualityGateError
from shared.storage import Storage

from .analytics_agent import AnalyticsAgent
from .editing_agent import EditingAgent
from .notification_agent import NotificationAgent
from .optimization_agent import OptimizationAgent
from .prompt_agent import PromptAgent
from .publishing_agent import PublishingAgent
from .research_agent import ResearchAgent
from .scene_planning_agent import ScenePlanningAgent
from .script_agent import ScriptAgent
from .subtitle_agent import SubtitleAgent
from .video_agent import VideoAgent
from .voice_agent import VoiceAgent

log = logging.getLogger("orchestrator")


class Orchestrator:
    def __init__(self, config: Config | None = None, storage: Storage | None = None, cost_tracker: CostTracker | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.cost_tracker = cost_tracker or CostTracker()
        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.cost_tracker.set_run(self.run_id)
        self.results = {}

    def run(self) -> dict:
        log.info(f"=== Pipeline Run: {self.run_id} ===")
        env = self.config.get("env", {})

        self.results["run_id"] = self.run_id
        self.results["date"] = datetime.now().isoformat()
        self.results["status"] = "running"

        # Phase 2: Content Pipeline
        research = ResearchAgent(self.config)
        script_agent = ScriptAgent(self.config)
        scene_planner = ScenePlanningAgent()
        prompt_agent = PromptAgent()

        # Phase 3: Production Pipeline
        video_agent = VideoAgent(self.config, self.storage)
        voice_agent = VoiceAgent(self.config, self.storage)
        subtitle_agent = SubtitleAgent(self.storage)
        editing_agent = EditingAgent(self.config, self.storage)

        # Phase 4: Publishing
        publisher = PublishingAgent(self.config)

        try:
            # Step 1: Research
            log.info("Step 1: Research")
            start = datetime.now()
            trends = research.discover_trends()
            best_topic = max(trends, key=lambda t: t.get("relevance_score", 0))
            best_angle = (best_topic.get("content_angles") or ["general"])[0]
            self.results["topic"] = best_topic["title"]
            log.info(f"Topic: {best_topic['title']}")
            video_id = best_topic["title"][:40]
            self.cost_tracker.record_pipeline("research_agent", "gemini-2.0-flash", video_id, (datetime.now() - start).total_seconds())

            # Step 2: Script
            log.info("Step 2: Script Generation")
            start = datetime.now()
            script = script_agent.generate_script(best_topic["title"], best_angle)
            self.cost_tracker.record_pipeline("script_agent", "gemini-2.0-flash", video_id, (datetime.now() - start).total_seconds())
            self._save("script", f"script_{self.run_id}.json", json.dumps(script, indent=2))
            self.results["script"] = {
                "hook": script["hook"],
                "scenes": len(script["scenes"]),
                "duration": script["estimated_duration_seconds"],
                "hashtags": script["hashtags"],
            }

            # Step 3: Scene planning
            log.info("Step 3: Scene Planning")
            scene_planner.build_manifest(script)

            # Step 4: Prompts
            log.info("Step 4: Prompt Building")
            image_prompts = {}
            for s in script["scenes"]:
                sn = s["scene_number"]
                image_prompts[sn] = prompt_agent.build_image_prompt(s)

            # Step 5: Image generation
            log.info("Step 5: Image Generation")
            scene_images = []
            img_start = datetime.now()
            for s in script["scenes"]:
                sn = s["scene_number"]
                img_path = video_agent.generate_image(image_prompts[sn], sn, self.run_id)
                if img_path:
                    if s.get("text_overlay"):
                        img_path = video_agent.add_text_overlay(img_path, s["text_overlay"])
                    scene_images.append({"scene": sn, "path": img_path})
            self.results["images_generated"] = len(scene_images)
            self.cost_tracker.record_pipeline("video_agent", "comfyui-flux", video_id, (datetime.now() - img_start).total_seconds())

            # Step 6: Voice generation
            log.info("Step 6: Voice Generation")
            audio_files = []
            voice_start = datetime.now()
            for s in script["scenes"]:
                sn = s["scene_number"]
                audio_path = voice_agent.synthesize(s["voiceover_text"], sn, self.run_id)
                audio_files.append({"scene": sn, "path": audio_path})
            self.results["audio_generated"] = len(audio_files)
            self.cost_tracker.record_pipeline("voice_agent", "edge-tts", video_id, (datetime.now() - voice_start).total_seconds())

            # Step 7: Music generation
            log.info("Step 7: Music Generation")
            from .music_agent import MusicAgent

            music_agent = MusicAgent(self.config, self.storage)
            style = env.get("music_style", "calm")
            music_path = music_agent.generate(style, int(script.get("estimated_duration_seconds", 30)))
            self.results["music_generated"] = music_path is not None
            self.cost_tracker.record_pipeline("music_agent", "musicgen-small", video_id)

            # Step 8: Talking Avatar (if applicable)
            if env.get("content_style") == "talking_avatar":
                log.info("Step 7: Talking Avatar")
                combined_path = self._combine_audio(audio_files)
                avatar_image = scene_images[0]["path"] if scene_images else None
                if avatar_image:
                    avatar_video = os.path.join(tf.gettempdir(), f"avatar_{self.run_id}.mp4")
                    result = video_agent.generate_avatar_video(avatar_image, combined_path, avatar_video)
                    if result:
                        edit_dir = os.path.join(tf.gettempdir(), f"edit_{self.run_id}")
                        os.makedirs(edit_dir, exist_ok=True)
                        import shutil as su
                        su.copy(result, os.path.join(edit_dir, "scene_01.mp4"))

            # Step 8: Subtitles
            log.info("Step 8: Subtitle Generation")
            subtitle_files = []
            for af in audio_files:
                try:
                    srt_path, _ = subtitle_agent.process_audio(af["path"], af["scene"], self.run_id)
                    subtitle_files.append({"scene": af["scene"], "srt": srt_path})
                except Exception as e:
                    log.warning(f"Subtitle scene {af['scene']} failed: {e}")
            self.results["subtitles_generated"] = len(subtitle_files)

            # Step 10: Final composite
            log.info("Step 10: Video Editing")
            edit_start = datetime.now()
            final_video = os.path.join(tf.gettempdir(), f"final_{self.run_id}.mp4")
            result_path = editing_agent.composite(
                scene_images, audio_files, music_path,
                script["scenes"], subtitle_files,
                self.run_id, final_video,
                content_style=env.get("content_style", "ai_video"),
            )

            self.cost_tracker.record_pipeline("editing_agent", "ffmpeg", video_id, (datetime.now() - edit_start).total_seconds())
            if result_path and os.path.exists(result_path):
                self.storage.copy(result_path, "final", f"video_{self.run_id}.mp4")
                self.results["video_file"] = result_path
                log.info(f"Video: {result_path}")
            else:
                log.error("Video compositing failed")
                self.results["status"] = "failed"
                return self.results

            # Step 11: Publishing
            log.info("Step 10: Publishing")
            publish_results = publisher.publish_all(result_path, script)
            self.results["publish_results"] = publish_results

            # Phase 5: Analytics & Optimization (post-publish)
            log.info("Step 12: Analytics & Optimization")
            try:
                analytics = AnalyticsAgent(self.config, self.storage)
                platform_ids = [
                    {"video_id": self.results.get("topic", ""), "platform": plat, "platform_video_id": url.split("/")[-1]}
                    for plat, url in (publish_results or {}).items()
                ]
                if platform_ids:
                    self.cost_tracker.record_pipeline("analytics_agent", "youtube-data-api", video_id)
                    analytics.fetch_all(platform_ids)

                optimizer = OptimizationAgent(self.config, self.storage)
                opt_result = optimizer.analyze()
                if opt_result.get("recommendations"):
                    log.info(f"Optimization: {len(opt_result['recommendations'])} recommendations produced")
                    self._save("logs", f"optimization_{self.run_id}.json", json.dumps(opt_result, indent=2))
            except Exception as e:
                log.warning(f"Analytics/Optimization step failed (non-blocking): {e}")

            self.cost_tracker.save()
            cost_breakdown = self.cost_tracker.breakdown(video_id)
            self.results["cost"] = cost_breakdown
            log.info(f"Cost: ${cost_breakdown['total']:.4f} — {cost_breakdown['by_agent']}")

            self.results["status"] = "completed"
            log.info("=== Pipeline Complete ===")

            notifier = NotificationAgent(self.config)
            notifier.send_pipeline_complete(self.results)

        except (PipelineError, QualityGateError, Exception) as e:
            log.error(f"Pipeline failed: {e}")
            self.results["status"] = "failed"
            self.results["error"] = str(e)
            try:
                NotificationAgent(self.config).send_failure(self.run_id, str(e))
            except Exception:
                pass

        return self.results

    def _save(self, subdir: str, filename: str, content: str):
        self.storage.write(subdir, filename, content.encode())

    def _combine_audio(self, audio_files: list[dict]) -> str:
        import numpy as np
        import soundfile as sf
        segments = []
        for af in audio_files:
            data, sr = sf.read(af["path"])
            segments.append(data)
        combined = np.concatenate(segments) if segments else np.array([])
        path = os.path.join(tf.gettempdir(), f"combined_{self.run_id}.wav")
        sf.write(path, combined, 24000)
        return path


def main():
    """CLI entry point: run the full pipeline."""
    import json
    orch = Orchestrator()
    result = orch.run()
    print(json.dumps(result, indent=2, default=str))
    return 0 if result.get("status") == "completed" else 1
