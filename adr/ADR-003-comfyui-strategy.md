# ADR-003: Image & Video Generation — ComfyUI with FLUX + Wan2.1

**Status:** Accepted  
**Date:** 2026-05-26

## Context

Need to generate high-quality scene images and optionally short video clips. Options:
1. DALL-E 3 / Midjourney — paid, no API for automated use
2. Stable Diffusion XL / FLUX — free, runs on Colab
3. ComfyUI — graph-based workflow engine for FLUX, SDXL, Wan2.1

## Decision

Use **ComfyUI** as the image/video generation backend:
- **Images:** FLUX.1-dev via ComfyUI workflow (best open-source text-to-image)
- **Video:** Wan2.1 via ComfyUI workflow (text-to-video for motion scenes)
- **Client:** `shared/comfyui.py` REST client
- **API:** `POST /prompt` to queue workflows, `GET /history/{id}` for results

Implemented as generic workflow builders:
```python
client = ComfyUIClient(url="http://127.0.0.1:8188")
client.build_workflow("flux", prompt="...")  # FLUX image
client.build_workflow("wan", prompt="...")   # Wan2.1 video
```

## Consequences

- ✅ FLUX produces highest quality open-source images
- ✅ Wan2.1 enables text-to-video for dynamic scenes
- ✅ ComfyUI handles queue management, GPU scheduling
- ⚠️ Requires ComfyUI server running on Colab (installed via notebook)
- ⚠️ Each image takes ~10-15s on T4, each video ~2-3 min
