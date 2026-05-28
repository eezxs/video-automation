# ADR-001: System Architecture — Tauri + GitHub Actions + Colab

**Status:** Accepted  
**Date:** 2026-05-26

## Context

Need a fully automated video creation pipeline that:
- Runs daily with zero user intervention
- Uses free GPU for AI inference (no paid API costs)
- Allows one-time configuration via desktop UI
- Works on Windows/macOS/Linux

## Decision

Three-tier architecture:

| Tier | Role | Technology | Cost |
|------|------|------------|------|
| **Desktop** | One-time config, manual trigger | Tauri (Rust + React) | Free |
| **Scheduler** | Daily cron trigger | GitHub Actions | Free (2000 min/mo) |
| **GPU** | AI inference engine | Google Colab T4 | Free (~40h/mo) |

Communication flow:
1. User configures via Tauri app → saves `config/agents.yaml`
2. GitHub Actions cron triggers Colab via ngrok tunnel
3. Colab runs all 13 pipeline steps on T4 GPU
4. Results uploaded as GitHub Actions artifacts
5. Failure notifications sent via Slack/desktop

## Consequences

- ✅ Zero cost for all three tiers
- ✅ User's computer does not stay on 24/7
- ✅ Colab handles all GPU-intensive work (Whisper, MusicGen, Wav2Lip)
- ⚠️ Colab idle timeout (30 min) requires keep-alive pings
- ⚠️ Colab session limit (12h) means one video per run
