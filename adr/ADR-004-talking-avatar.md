# ADR-004: Talking Avatar — Wav2Lip + LivePortrait (Primary), SadTalker (Fallback)

**Status:** Accepted  
**Date:** 2026-05-26

## Context

For "talking avatar" content style, need to generate a video of a person speaking with synchronized lip movements and natural head motion. Options:
1. **Wav2Lip** — lip-syncs any face to audio, open source, runs on T4
2. **LivePortrait** — adds natural head motion and expression to static portraits
3. **SadTalker** — generates full talking head from single image (older, lower quality)

## Decision

**Pipeline:** Static avatar image → Wav2Lip (lip sync) → LivePortrait (head motion)

```
avatar_image ──→ Wav2Lip ──→ lip_sync_video ──→ LivePortrait ──→ final_video
                     ↑                                     ↑
                  audio                              motion drive
```

**Fallback:** SadTalker if Wav2Lip+LivePortrait models fail to load.

## Consequences

- ✅ Wav2Lip produces accurate lip sync (state-of-the-art)
- ✅ LivePortrait adds realistic micro-expressions and head movement
- ✅ SadTalker fallback ensures at least basic avatar works
- ⚠️ Requires cloning Wav2Lip + LivePortrait repos (~2GB each)
- ⚠️ Processing ~5 min per video on Colab T4
