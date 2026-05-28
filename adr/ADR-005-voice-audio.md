# ADR-005: Voice & Audio — Kokoro TTS Primary, Edge TTS Fallback

**Status:** Accepted  
**Date:** 2026-05-26

## Context

Need text-to-speech for voiceover narration. Requirements:
- Free, no API key
- Natural-sounding voices (not robotic)
- English support (US/UK accents)
- Runs on Colab or locally

Options:
1. **Kokoro** — MIT-licensed, 82M parameter model, sounds better than Edge TTS
2. **Edge TTS** — Microsoft's free TTS, no API key, 100+ voices
3. **Coqui TTS** — open source but heavy (XTTS-v2 is 1.8GB)
4. **gTTS** — Google's free TTS, requires internet, robotic quality

## Decision

**Primary:** Kokoro TTS (`kokoro` PyPI package)
**Fallback:** Edge TTS (`edge-tts` PyPI package, no API key needed)

Kokoro selected because it produces the most natural prosody at a fraction of the model size. Edge TTS fallback because it requires zero setup and works everywhere.

Music: MusicGen (`audiocraft`) for background music generation, Pixabay fallback for royalty-free tracks.

## Consequences

- ✅ Both are 100% free, no API keys, no rate limits
- ✅ Kokoro runs on CPU or GPU, fast inference
- ✅ Edge TTS has 100+ voices including gender/age variants
- ✅ MusicGen produces style-matched background music
- ⚠️ Kokoro currently only supports English (`lang_code='a'`)
