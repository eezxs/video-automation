"""ComfyUI REST API client for FLUX (image) and Wan2.1 (video) generation."""

import json
import logging
import time
import urllib.error
import urllib.request
from pathlib import Path

log = logging.getLogger("comfyui")

COMFYUI_BASE = "http://127.0.0.1:8188"
POLL_INTERVAL = 2.0
DEFAULT_TIMEOUT = 300


class ComfyUIError(Exception):
    pass


class ComfyUIClient:
    def __init__(self, base_url: str = COMFYUI_BASE):
        self.base_url = base_url.rstrip("/")

    def _req(self, method: str, path: str, data: dict | None = None, timeout: int = 30):
        url = f"{self.base_url}{path}"
        body = json.dumps(data).encode() if data else None
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise ComfyUIError(f"HTTP {e.code}: {e.read().decode()[:200]}")
        except urllib.error.URLError as e:
            raise ComfyUIError(f"Connection failed: {e.reason}")

    def ping(self) -> bool:
        try:
            self._req("GET", "/system/stats", timeout=5)
            return True
        except ComfyUIError:
            return False

    def _build_flux_workflow(
        self,
        prompt_text: str,
        width: int = 1080,
        height: int = 1920,
        steps: int = 20,
        cfg: float = 7.0,
    ) -> dict:
        return {
            "3": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": int(time.time() * 1000) % 2**32,
                    "steps": steps,
                    "cfg": cfg,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                    "model": ["4", 0],
                    "positive": ["6", 0],
                    "negative": ["7", 0],
                    "latent_image": ["5", 0],
                },
            },
            "4": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {"ckpt_name": "flux1-schnell-fp8.safetensors"},
            },
            "5": {
                "class_type": "EmptyLatentImage",
                "inputs": {"width": width, "height": height, "batch_size": 1},
            },
            "6": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt_text, "clip": ["4", 1]},
            },
            "7": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": "text, watermark, ugly, blurry, low quality", "clip": ["4", 1]},
            },
            "8": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
            },
            "9": {
                "class_type": "SaveImage",
                "inputs": {"filename_prefix": "flux_output", "images": ["8", 0]},
            },
        }

    def _build_wan_workflow(
        self,
        prompt_text: str,
        width: int = 1080,
        height: int = 1920,
        frames: int = 81,
        steps: int = 30,
    ) -> dict:
        return {
            "1": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {"ckpt_name": "Wan2.1_fp8.safetensors"},
            },
            "2": {
                "class_type": "EmptySD3LatentVideo",
                "inputs": {
                    "width": width // 2,
                    "height": height // 2,
                    "length": frames,
                    "batch_size": 1,
                },
            },
            "3": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt_text, "clip": ["1", 1]},
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": "blurry, low quality, watermark", "clip": ["1", 1]},
            },
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": int(time.time() * 1000) % 2**32,
                    "steps": steps,
                    "cfg": 5.0,
                    "sampler_name": "euler",
                    "scheduler": "beta",
                    "denoise": 1.0,
                    "model": ["1", 0],
                    "positive": ["3", 0],
                    "negative": ["4", 0],
                    "latent_image": ["2", 0],
                },
            },
            "6": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["5", 0], "vae": ["1", 2]},
            },
            "7": {
                "class_type": "SaveVideo",
                "inputs": {"filename_prefix": "wan_output", "frames": ["6", 0]},
            },
        }

    def generate_image(
        self,
        prompt_text: str,
        output_dir: str | Path,
        filename: str = "comfyui_image.png",
        timeout: int = DEFAULT_TIMEOUT,
    ) -> str | None:
        try:
            workflow = self._build_flux_workflow(prompt_text)
            return self._generate(workflow, output_dir, filename, timeout)
        except ComfyUIError as e:
            log.warning(f"ComfyUI image generation failed: {e}")
            return None

    def generate_video(
        self,
        prompt_text: str,
        output_dir: str | Path,
        filename: str = "comfyui_video.mp4",
        timeout: int = DEFAULT_TIMEOUT,
    ) -> str | None:
        try:
            workflow = self._build_wan_workflow(prompt_text)
            return self._generate(workflow, output_dir, filename, timeout)
        except ComfyUIError as e:
            log.warning(f"ComfyUI video generation failed: {e}")
            return None

    def _generate(
        self,
        workflow: dict,
        output_dir: str | Path,
        filename: str,
        timeout: int,
    ) -> str | None:
        resp = self._req("POST", "/prompt", {"prompt": workflow})
        prompt_id = resp.get("prompt_id")
        if not prompt_id:
            raise ComfyUIError("No prompt_id in response")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        deadline = time.time() + timeout

        while time.time() < deadline:
            queue = self._req("GET", "/queue")
            running = queue.get("queue_running", [])
            pending = queue.get("queue_pending", [])
            in_queue = any(p[0] == prompt_id for p in running) or any(p[0] == prompt_id for p in pending)
            if not in_queue:
                break
            time.sleep(POLL_INTERVAL)

        history = self._req("GET", f"/history/{prompt_id}", timeout=10)
        node_outputs = history.get(prompt_id, {}).get("outputs", {})
        for node_id, node_data in node_outputs.items():
            for output_type in ("images", "videos", "gifs"):
                items = node_data.get(output_type, [])
                for item in items:
                    src = Path(item.get("filename", ""))
                    if src.suffix:
                        output_path = output_dir / filename
                        try:
                            img_url = f"{self.base_url}/view?filename={src.name}&type=output&subfolder={item.get('subfolder', '')}"
                            urllib.request.urlretrieve(img_url, str(output_path))
                            log.info(f"ComfyUI output saved: {output_path}")
                            return str(output_path)
                        except Exception as e:
                            log.warning(f"Failed to download ComfyUI output: {e}")
                            return None
        log.warning(f"No output files found for prompt {prompt_id}")
        return None
