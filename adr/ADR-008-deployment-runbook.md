# ADR-008: Deployment & Production Runbook

**Status:** Accepted  
**Date:** 2026-05-27

## Context

The AI Video Factory pipeline runs on three environments:
1. **GitHub Actions** — daily cron scheduler + Colab orchestrator
2. **Google Colab** — T4 GPU inference engine
3. **Local / Desktop** — initial configuration and development

## Decision

### 1. GitHub Secrets Setup

Add these secrets to the GitHub repository (`Settings → Secrets and variables → Actions`):

| Secret | Source | Required |
|--------|--------|----------|
| `GEMINI_API_KEY` | [aistudio.google.com](https://aistudio.google.com) | Yes |
| `NGROK_AUTH_TOKEN` | [ngrok.com](https://ngrok.com) (free) | Yes |
| `COLAB_NOTEBOOK_URL` | Colab "Share" → "Copy link" | Yes |
| `YOUTUBE_CLIENT_ID` | [Google Cloud Console](https://console.cloud.google.com) | Optional |
| `YOUTUBE_CLIENT_SECRET` | Google Cloud Console | Optional |
| `YOUTUBE_REFRESH_TOKEN` | Generated via OAuth flow | Optional |
| `TIKTOK_ACCESS_TOKEN` | [TikTok for Developers](https://developers.tiktok.com) | Optional |
| `INSTAGRAM_ACCESS_TOKEN` | [Facebook Developers](https://developers.facebook.com) | Optional |
| `INSTAGRAM_USER_ID` | Facebook Graph API Explorer | Optional |
| `PIXABAY_API_KEY` | [pixabay.com](https://pixabay.com/api/docs) | Optional |
| `SLACK_WEBHOOK_URL` | Slack Incoming Webhook | Optional |

### 2. YouTube OAuth Token Generation

Run once locally to get a refresh token:

```bash
pip install google-auth-oauthlib google-api-python-client
python -c "
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_secrets_file(
    'client_secret.json',
    ['https://www.googleapis.com/auth/youtube.upload']
)
creds = flow.run_local_server(port=8080)
print(f'Refresh token: {creds.refresh_token}')
"
```

### 3. GitHub Actions Workflow

`.github/workflows/daily-pipeline.yml`:
- **Schedule:** `0 8 * * *` (UTC 08:00 daily)
- **Trigger:** Also supports `workflow_dispatch` for manual runs
- **Max duration:** 3 hours (Colab T4 session limit is 12h)
- **Artifact:** Uploads `final/*.mp4` and `results_*.json`

### 4. Colab Notebook URL

1. Open `colab/video_pipeline.ipynb` in Google Colab
2. File → Share → "Copy link" → use as `COLAB_NOTEBOOK_URL`
3. Ensure Runtime → Change runtime type → T4 GPU is selected

### 5. Ngrok Tunnel

The notebook uses ngrok to receive trigger commands from GitHub Actions:
1. Create free account at ngrok.com → get auth token
2. Set `NGROK_AUTH_TOKEN` in GitHub Secrets
3. Default tunnel URL: `https://<your-subdomain>.ngrok.io`

### 6. First Run

```bash
# 1. Configure locally
cp config/agents.yaml.example config/agents.yaml
# Edit with your niche, audience, API keys

# 2. Test pipeline
python -c "from agents.orchestrator import Orchestrator; Orchestrator().run()"

# 3. Run tests
pytest

# 4. Trigger via GitHub Actions
gh workflow run daily-pipeline.yml
```

### 7. Monitoring

- **Success:** Notification agent sends desktop notification (local) or Slack message (GitHub)
- **Failure:** Pipeline saves error details to `data/logs/` and sends failure notification
- **Costs:** Cost tracker writes to `.costs/` — view via `scripts/desktop_bridge.py get_cost_report`

## Consequences

- ✅ Fully automated — no daily intervention required
- ✅ All services within free tier limits
- ✅ Graceful fallback: Ollama if Gemini is down, Pixabay if MusicGen fails, Edge TTS if Kokoro unavailable
- ⚠️ Colab idle timeout (30 min) may interrupt long-running pipelines — keep-alive pings every 20 min
- ⚠️ YouTube OAuth refresh token expires after 6 months if unused — requires re-authentication
