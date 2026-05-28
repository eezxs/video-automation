# AI Video Factory

Fully automated AI pipeline that creates, edits, schedules, and publishes short-form videos to YouTube Shorts, TikTok, and Instagram Reels daily.

## Architecture

```
┌─────────────────────────┐
│   Tauri Desktop (GUI)   │  One-time config, manual triggers
│   scripts/bridge.py     │  Rust-invoked CLI bridge
├─────────────────────────┤
│   GitHub Actions        │  Daily cron scheduler (UTC 08:00)
│   colab/trigger.py      │  Colab session lifecycle
├─────────────────────────┤
│   Google Colab (T4 GPU) │  GPU inference engine
│   colab/notebook.ipynb  │  Full pipeline notebook
├─────────────────────────┤
│   Pipeline Agents       │  ~15 modular agents
│   agents/               │  Lazy imports, lightweight
├─────────────────────────┤
│   Shared Modules        │  Config, cache, storage, LLM, OAuth
│   shared/               │  ComfyUI, Ollama, tracing, metrics
└─────────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.12+
- API keys: Gemini, YouTube OAuth, TikTok, Instagram (optional but recommended)

### Install
```bash
git clone <repo>
cd video-automation
pip install -e .
# Dev dependencies
pip install -e ".[dev]"
```

### Configure
Create `config/agents.yaml`:
```yaml
niche: "ai news"
target_audience: "tech enthusiasts"
env:
  content_style: ai_video
  gemini_api_key: "YOUR_KEY"
  youtube_client_id: "..."
  youtube_client_secret: "..."
  youtube_refresh_token: "..."
```

### Run Locally
```bash
python -c "from agents.orchestrator import Orchestrator; Orchestrator().run()"
```

### Run Tests
```bash
pytest           # 154 tests, ~12s
pytest -v --tb=short
```

## Pipeline Steps

| Step | Agent | Tool | Cost |
|------|-------|------|------|
| 1. Research | `research_agent` | Gemini 2.0 Flash / Ollama Qwen3 | Free |
| 2. Script | `script_agent` | Gemini 2.0 Flash / Ollama Qwen3 | Free |
| 3. Scene Planning | `scene_planning_agent` | Local (dict) | Free |
| 4. Image Prompts | `prompt_agent` | Template-based | Free |
| 5. Image Gen | `video_agent` | ComfyUI (FLUX / Wan2.1) | Free |
| 6. Voice | `voice_agent` | Kokoro / Edge TTS | Free |
| 7. Music | `music_agent` | MusicGen / Pixabay | Free |
| 8. Subtitles | `subtitle_agent` | Whisper large-v3 | Free |
| 9. Edit | `editing_agent` | FFmpeg / MoviePy | Free |
| 10. Publish | `publishing_agent` | YouTube / TikTok / IG API | Free quota |
| 11. Analytics | `analytics_agent` | YouTube Data API | Free |
| 12. Optimize | `optimization_agent` | Local analysis | Free |
| 13. Notify | `notification_agent` | Desktop notification | Free |

## Configuration

Full options in `config/agents.yaml`:

```yaml
research_agent:
  enabled: true
  max_topics: 5
  relevance_threshold: 0.5

script_agent:
  enabled: true
  temperature: 0.7
  hook_variations: 3

music_generation:
  enabled: true
  model: "facebook/musicgen-small"

publishing:
  enabled: true
  platforms:
    youtube:
      enable: true
    tiktok:
      enable: false
    instagram:
      enable: false

env:
  content_style: ai_video       # ai_video | talking_avatar | storytelling | educational
  music_style: calm              # calm | upbeat | cinematic | lo-fi
```

## Deployment

### GitHub Actions (Daily Cron)
`.github/workflows/daily-pipeline.yml` runs at 08:00 UTC daily:
1. Triggers Colab notebook via ngrok tunnel
2. Polls for pipeline completion
3. Uploads output video as artifact
4. Sends desktop notification on failure

### Colab (GPU)
Open `colab/video_pipeline.ipynb` in Google Colab, select T4 GPU runtime.
The notebook:
- Installs dependencies
- Runs the 13-step pipeline
- Handles idle timeout (keep-alive pings every 20 min)

### Desktop App
```bash
cd desktop
npm install
npm run tauri dev
```

## Project Structure
```
├── agents/           # 15 pipeline agents (lazy-loaded)
│   ├── research_agent.py
│   ├── script_agent.py
│   ├── orchestrator.py
│   └── ...
├── colab/            # Colab notebook + trigger
├── config/           # User configuration
├── desktop/          # Tauri app (React + Rust)
├── scripts/          # CLI bridge for desktop
├── shared/           # Core libraries
│   ├── comfyui.py    # ComfyUI REST client
│   ├── llm.py        # LLMFactory (Gemini → Ollama)
│   ├── oauth.py      # YouTube/TikTok/IG publishers
│   ├── tracing.py    # Span-based observability
│   └── ...
└── tests/            # 154 tests
    ├── unit/         # 144 fast unit tests
    ├── e2e/          # 10 end-to-end tests
    └── integration/  # 12 integration tests
```

## Free Tier Limits
| Service | Limit |
|---------|-------|
| Gemini 2.0 Flash | 1,500 req/day, 10 RPM |
| YouTube Data API | 10,000 units/day (upload = 100) |
| TikTok Business API | 6 req/min |
| Instagram Graph API | 200 req/hr |
| Colab T4 GPU | ~40 hrs/month, 12hr session |
| GitHub Actions | 2,000 min/month |
| Ollama (local) | Unlimited (no key needed) |
| MusicGen | Unlimited (local model) |
| Pixabay Music | 100 downloads/day |

## License

MIT
