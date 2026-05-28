"""Subtitle Agent — word-level SRT generation via Whisper large-v3."""

import logging

from shared.errors import RetryableError
from shared.storage import Storage

log = logging.getLogger("subtitle_agent")


class SubtitleAgent:
    def __init__(self, storage: Storage | None = None):
        self.storage = storage or Storage()
        self._model = None

    def _get_model(self):
        if self._model is None:
            import whisper
            log.info("Loading Whisper large-v3...")
            self._model = whisper.load_model("large-v3")
            log.info("Whisper large-v3 loaded")
        return self._model

    def transcribe(self, audio_path: str) -> dict:
        model = self._get_model()
        result = model.transcribe(audio_path, word_timestamps=True)
        return result

    def generate_srt(self, segments: list[dict]) -> str:
        srt = ""
        for i, seg in enumerate(segments, 1):
            srt += f"{i}\n{self._fmt(seg['start'])} --> {self._fmt(seg['end'])}\n{seg['text'].strip()}\n\n"
        return srt

    def _fmt(self, seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    def process_audio(self, audio_path: str, scene_num: int, run_id: str) -> tuple[str, dict]:
        try:
            result = self.transcribe(audio_path)
        except Exception as e:
            raise RetryableError(f"Whisper transcription failed: {e}")
        srt_content = self.generate_srt(result["segments"])
        srt_path = self.storage.write("subtitles", f"scene_{scene_num:02d}_{run_id}.srt", srt_content.encode())
        return srt_path, result
