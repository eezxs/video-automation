"""Video Agent — generates scene images and talking avatar video."""

import logging
import os
import subprocess as sp

from shared.comfyui import ComfyUIClient
from shared.config import Config
from shared.storage import Storage

log = logging.getLogger("video_agent")


class VideoAgent:
    def __init__(self, config: Config | None = None, storage: Storage | None = None):
        self.config = config or Config()
        self.storage = storage or Storage()
        self.comfyui_url = "http://127.0.0.1:8188"

    def generate_image(self, prompt: str, scene_num: int, run_id: str) -> str | None:
        if self._comfyui_available():
            return self._comfyui_generate(prompt, scene_num, run_id)
        return self._fallback_image(prompt, scene_num, run_id)

    def _comfyui_available(self) -> bool:
        try:
            import requests
            r = requests.get(f"{self.comfyui_url}/system/stats", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    def _comfyui_generate(self, prompt: str, scene_num: int, run_id: str) -> str | None:
        log.info(f"Scene {scene_num}: Queued on ComfyUI: {prompt[:60]}...")
        client = ComfyUIClient(self.comfyui_url)
        filename = f"scene_{scene_num:02d}_{run_id}.png"
        output_dir = self.storage.base / "images"
        return client.generate_image(prompt, str(output_dir), filename)

    def _fallback_image(self, prompt: str, scene_num: int, run_id: str) -> str:
        from PIL import Image, ImageDraw

        img = Image.new("RGB", (1080, 1920), (20, 20, 30))
        draw = ImageDraw.Draw(img)
        for y in range(1920):
            r = int(20 + (y / 1920) * 40)
            g = int(20 + (y / 1920) * 30)
            b = int(30 + (y / 1920) * 50)
            draw.rectangle([(0, y), (1080, y)], fill=(r, g, b))
        filename = f"scene_{scene_num:02d}_{run_id}.png"
        import io
        buf = io.BytesIO()
        img.save(buf, "PNG")
        path = self.storage.write("images", filename, buf.getvalue())
        log.info(f"Scene {scene_num}: Fallback image")
        return path

    def add_text_overlay(self, image_path: str, text: str) -> str:
        from PIL import Image, ImageDraw, ImageFont

        img = Image.open(image_path)
        draw = ImageDraw.Draw(img)
        draw.rectangle([(0, 1600), (1080, 1920)], fill=(0, 0, 0, 180))
        font_size = 60
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()
        words = text.split()
        lines, current = [], ""
        for w in words:
            test = f"{current} {w}" if current else w
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] < 1000:
                current = test
            else:
                lines.append(current)
                current = w
        if current:
            lines.append(current)
        y_pos = 1650
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            w = bbox[2] - bbox[0]
            draw.text(((1080 - w) / 2, y_pos), line, fill="white", font=font)
            y_pos += font_size + 10
        img.save(image_path)
        return image_path

    def generate_avatar_video(self, avatar_image: str, audio_path: str, output_path: str) -> str | None:
        log.info("Wav2Lip: lip-syncing avatar")
        lip_path = output_path.replace(".mp4", "_lip.mp4")
        try:
            sp.run([
                "python", "/content/Wav2Lip/inference.py",
                "--checkpoint_path", "/content/Wav2Lip/checkpoints/wav2lip_gan.pth",
                "--face", avatar_image, "--audio", audio_path,
                "--outfile", lip_path, "--resize_factor", "2",
            ], capture_output=True, check=True, timeout=300)
        except Exception as e:
            log.warning(f"Wav2Lip failed: {e}")
            return None

        if not os.path.exists(lip_path):
            return None

        log.info("LivePortrait: adding head motion")
        final_path = output_path
        try:
            sp.run([
                "python", "/content/LivePortrait/inference.py",
                "--source", avatar_image, "--driving", lip_path,
                "--output", final_path, "--scale", "2.3",
            ], capture_output=True, check=True, timeout=300)
        except Exception as e:
            log.warning(f"LivePortrait failed: {e}, using Wav2Lip only")
            import shutil
            shutil.copy(lip_path, final_path)
        return final_path
