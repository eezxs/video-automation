"""Editing Agent — FFmpeg-based video compositing engine."""

import logging
import os
import shutil
import subprocess as sp
import tempfile as tf

from shared.config import Config
from shared.storage import Storage

log = logging.getLogger("editing_agent")


class EditingAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.fps = 24
        self.width = 1080
        self.height = 1920

    def _temp_dir(self, run_id: str) -> str:
        base = tf.gettempdir()
        path = os.path.join(base, f"edit_{run_id}")
        os.makedirs(path, exist_ok=True)
        return path

    def composite(
        self,
        scene_images: list[dict],
        audio_files: list[dict],
        music_path: str | None,
        script_scenes: list[dict],
        subtitle_files: list[dict],
        run_id: str,
        output_path: str,
        content_style: str = "ai_video",
    ) -> str | None:
        temp_dir = self._temp_dir(run_id)

        if content_style == "talking_avatar":
            avatar_check = os.path.join(temp_dir, "scene_01.mp4")
            if os.path.exists(avatar_check):
                log.info("Talking avatar: using pre-rendered video")
                return self._finalize(avatar_check, music_path, subtitle_files, output_path, temp_dir)

        scene_videos = []
        for si, ai in zip(scene_images, audio_files):
            img = si.get("path")
            aud = ai.get("path")
            if not img or not aud:
                continue
            dur = script_scenes[si["scene"] - 1]["duration_seconds"] if script_scenes else 5
            out = os.path.join(temp_dir, f"scene_{si['scene']:02d}.mp4")
            self._create_scene_clip(img, aud, dur, out)
            scene_videos.append(out)

        if not scene_videos:
            log.error("No scene videos generated")
            return None

        concat_file = os.path.join(temp_dir, "concat.txt")
        with open(concat_file, "w") as f:
            for sv in scene_videos:
                f.write(f"file '{sv}'\n")
        no_music = os.path.join(temp_dir, "no_music.mp4")
        sp.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", no_music],
               capture_output=True)

        return self._finalize(no_music, music_path, subtitle_files, output_path, temp_dir)

    def _create_scene_clip(self, image_path: str, audio_path: str, duration: float, output_path: str):
        sp.run([
            "ffmpeg", "-y", "-loop", "1", "-i", image_path, "-i", audio_path,
            "-c:v", "libx264", "-t", str(duration), "-pix_fmt", "yuv420p",
            "-vf", f"scale={self.width}:{self.height}:force_original_aspect_ratio=decrease,"
                   f"pad={self.width}:{self.height}:(ow-iw)/2:(oh-ih)/2",
            "-c:a", "aac", "-b:a", "192k", "-shortest", output_path,
        ], capture_output=True)

    def _finalize(self, video_path: str, music_path: str | None, subtitle_files: list[dict],
                  output_path: str, temp_dir: str) -> str | None:
        if music_path and os.path.exists(music_path):
            final = os.path.join(temp_dir, "with_music.mp4")
            sp.run([
                "ffmpeg", "-y", "-i", video_path, "-i", music_path,
                "-filter_complex", "[1:a]volume=0.15[music];[0:a][music]amix=inputs=2:duration=first[out]",
                "-map", "0:v", "-map", "[out]", "-c:v", "copy", final,
            ], capture_output=True)
            video_path = final

        if subtitle_files:
            combined_srt = os.path.join(temp_dir, "all_subtitles.srt")
            with open(combined_srt, "w", encoding="utf-8") as out:
                total_offset = 0
                counter = 1
                for sf in subtitle_files:
                    try:
                        with open(sf["srt"], "r", encoding="utf-8") as f:
                            content = f.read()
                        blocks = content.strip().split("\n\n")
                        for block in blocks:
                            lines = block.split("\n")
                            if len(lines) >= 3:
                                time_line = lines[1]
                                text = "\n".join(lines[2:])
                                new_times = self._offset_timestamp(time_line, total_offset)
                                out.write(f"{counter}\n{new_times}\n{text}\n\n")
                                counter += 1
                    except Exception:
                        pass
            out_path = output_path
            sp.run([
                "ffmpeg", "-y", "-i", video_path,
                "-vf", f"subtitles={combined_srt}:force_style='FontName=Arial,FontSize=24,"
                       f"PrimaryCol=&H00FFFFFF,OutlineCol=&H00000000,BorderStyle=1,Outline=1'",
                "-c:a", "copy", out_path,
            ], capture_output=True)
        else:
            shutil.copy(video_path, output_path)

        self._verify_output(output_path)
        return output_path

    def _offset_timestamp(self, time_line: str, offset: float) -> str:
        start_str, end_str = time_line.split(" --> ")
        return f"{self._sec_to_ts(self._ts_to_sec(start_str) + offset)} --> {self._sec_to_ts(self._ts_to_sec(end_str) + offset)}"

    def _ts_to_sec(self, ts: str) -> float:
        p = ts.replace(",", ".").split(":")
        return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2])

    def _sec_to_ts(self, s: float) -> str:
        return f"{int(s//3600):02d}:{int((s%3600)//60):02d}:{s%60:06.3f}".replace(".", ",")

    def _verify_output(self, filepath: str, min_size_bytes: int = 1024):
        from shared.errors import QualityGateError
        if not filepath or not os.path.exists(filepath):
            raise QualityGateError(f"Output file does not exist: {filepath}")
        actual = os.path.getsize(filepath)
        if actual < min_size_bytes:
            raise QualityGateError(f"Output file too small: {actual}B < {min_size_bytes}B")
