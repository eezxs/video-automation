"""Scene Planning Agent — converts script into scene manifest."""

import logging

from shared.errors import QualityGateError

log = logging.getLogger("scene_planning_agent")


class ScenePlanningAgent:
    def __init__(self):
        self.cfg = {}

    def build_manifest(self, script: dict) -> dict:
        scenes = script.get("scenes", [])
        if not scenes:
            raise QualityGateError("Script has no scenes")

        manifest = {
            "total_duration": sum(s.get("duration_seconds", 5) for s in scenes),
            "scene_count": len(scenes),
            "scenes": [],
            "has_transitions": False,
            "transitions": [],
        }

        for s in scenes:
            entry = {
                "scene_number": s.get("scene_number", 1),
                "duration_seconds": s.get("duration_seconds", 5),
                "visual_description": s.get("visual_description", ""),
                "text_overlay": s.get("text_overlay", ""),
                "voiceover_text": s.get("voiceover_text", ""),
                "emotional_tone": s.get("emotional_tone", "neutral"),
                "transition": s.get("transition", "cut"),
                "camera_motion": s.get("camera_motion", "static"),
            }
            manifest["scenes"].append(entry)
            if entry["transition"] != "cut":
                manifest["has_transitions"] = True
                manifest["transitions"].append(entry["transition"])

        log.info(f"Scene manifest: {manifest['scene_count']} scenes, {manifest['total_duration']}s")
        return manifest
