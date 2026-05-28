"""Music Agent — generates background music via MusicGen with Pixabay fallback."""

import logging
import os
import urllib.request

from shared.config import Config
from shared.storage import Storage

log = logging.getLogger("music_agent")

PIXABAY_API = "https://pixabay.com/api/audio/"

MUSIC_STYLES = {
    "energetic": "energetic electronic beat high energy upbeat",
    "calm": "calm ambient piano peaceful relaxing",
    "cinematic": "cinematic orchestral epic dramatic",
    "happy": "happy upbeat cheerful positive ukulele",
    "sad": "sad emotional piano melancholic",
    "suspense": "suspense dark tense mysterious",
    "corporate": "corporate modern clean professional",
    "lofi": "lo-fi chill hop beats study relax",
}


class MusicAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.cfg = self.config.agent_config("music_generation")
        self._musicgen = None

    def generate(self, style: str = "calm", duration: int = 30) -> str | None:
        path = self._musicgen_generate(style, duration)
        if path:
            return path
        path = self._pixabay_fallback(style, duration)
        if path:
            return path
        path = self._tone_fallback(duration)
        if path:
            return path
        log.warning("No music generated")
        return None

    def _get_prompt(self, style: str) -> str:
        return MUSIC_STYLES.get(style, MUSIC_STYLES["calm"])

    def _musicgen_generate(self, style: str, duration: int) -> str | None:
        try:
            import torch
            from audiocraft.models import MusicGen

            model_name = self.cfg.get("model", "facebook/musicgen-small")
            device = "cuda" if torch.cuda.is_available() else "cpu"
            log.info(f"MusicGen loading {model_name} on {device}...")
            model = MusicGen.get_pretrained(model_name, device=device)
            model.set_generation_params(duration=duration)

            prompt = self._get_prompt(style)
            log.info(f"MusicGen generating: {prompt}")
            wav = model.generate([prompt], progress=True)

            import tempfile

            from audiocraft.data.audio import write_audio
            tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            write_audio(tmp.name, wav.cpu(), model.sample_rate)
            path = self.storage.copy(tmp.name, "audio", f"music_{style}_{duration}s.wav")
            os.unlink(tmp.name)
            log.info(f"MusicGen saved: {path}")
            return path
        except Exception as e:
            log.warning(f"MusicGen failed: {e}")
            return None

    def _pixabay_fallback(self, style: str, duration: int) -> str | None:
        env = self.config.get("env", {})
        key = env.get("pixabay_api_key", "")
        if not key:
            log.warning("Pixabay API key not configured")
            return None

        query = self._get_prompt(style).split()[:3]
        url = f"{PIXABAY_API}?key={key}&q={'+'.join(query)}&category=music&min_length={max(5, duration-10)}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            resp = urllib.request.urlopen(req, timeout=10)
            import json
            data = json.loads(resp.read())
            hits = data.get("hits", [])
            if not hits:
                return None
            download_url = hits[0].get("preview_url", "")
            if not download_url:
                return None

            out = self.storage.base / "audio" / f"music_{style}_{duration}s_pixabay.wav"
            urllib.request.urlretrieve(download_url, str(out))
            log.info(f"Pixabay music saved: {out}")
            return str(out)
        except Exception as e:
            log.warning(f"Pixabay music failed: {e}")
            return None

    def _tone_fallback(self, duration: int) -> str | None:
        import io, wave, struct, math, tempfile
        sr = 24000
        nframes = sr * duration
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            for i in range(nframes):
                t = i / sr
                val = int(8000 * math.sin(2 * math.pi * 220 * t) * math.exp(-2 * t / duration))
                wf.writeframes(struct.pack("<h", val))
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.write(buf.getvalue()); tmp.close()
        path = self.storage.copy(tmp.name, "audio", f"music_{duration}s_tone.wav")
        os.unlink(tmp.name)
        log.info(f"Tone music saved: {path}")
        return path
