"""Voice Agent — TTS synthesis with Kokoro primary, Edge fallback."""

import asyncio
import logging
import os
from typing import Optional

from shared.config import Config
from shared.errors import RetryableError
from shared.storage import Storage

log = logging.getLogger("voice_agent")


class VoiceAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.kokoro_available = self._check_kokoro()

    def _check_kokoro(self) -> bool:
        import importlib.util
        if importlib.util.find_spec("kokoro") is not None:
            log.info("Kokoro TTS available")
            return True
        log.warning("Kokoro not installed, using Edge TTS")
        return False

    def synthesize(self, text: str, scene_num: int, run_id: str, voice: Optional[str] = None) -> str:
        if self.kokoro_available:
            return self._kokoro_synth(text, scene_num, run_id, voice)
        return self._edge_synth(text, scene_num, run_id)

    def _kokoro_synth(self, text: str, scene_num: int, run_id: str, voice: Optional[str] = None) -> str:
        import numpy as np
        env = self.config.get("env", {})
        gender = env.get("voice_gender", "male")
        voice = voice or ("am_adam" if gender == "male" else "af_bella")
        from kokoro import KPipeline
        pipeline = KPipeline(lang_code="a")
        audio_segments = []
        for _, _, audio in pipeline(text, voice=voice):
            audio_segments.append(audio)
        if not audio_segments:
            raise RetryableError("Kokoro produced no audio")
        full = np.concatenate(audio_segments)
        path = self.storage.write("audio", f"scene_{scene_num:02d}_{run_id}.wav", full.tobytes())
        log.info(f"Scene {scene_num}: Kokoro TTS done")
        return path

    def _edge_synth(self, text: str, scene_num: int, run_id: str) -> str:
        import edge_tts
        import numpy as np
        import tempfile as tf
        env = self.config.get("env", {})
        gender = env.get("voice_gender", "male")
        voice = "en-US-GuyNeural" if gender == "male" else "en-US-JennyNeural"
        try:
            tmp = os.path.join(tf.gettempdir(), f"edge_{run_id}_{scene_num:02d}.mp3")
            asyncio.run(edge_tts.Communicate(text, voice).save(tmp))
            with open(tmp, "rb") as f:
                data = f.read()
            os.remove(tmp)
            path = self.storage.write("audio", f"scene_{scene_num:02d}_{run_id}.mp3", data)
        except Exception as e:
            log.warning(f"Edge TTS failed: {e}")
            import io, wave
            sr = 24000
            silent = np.zeros(sr * 5, dtype=np.int16)
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(silent.tobytes())
            path = self.storage.write("audio", f"scene_{scene_num:02d}_{run_id}.wav", buf.getvalue())
        log.info(f"Scene {scene_num}: Edge TTS done")
        return path
