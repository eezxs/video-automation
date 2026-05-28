"""GitHub Actions → Colab trigger: starts a Colab session via ngrok tunnel.

Called by daily-pipeline.yml to initiate the notebook on a Colab T4 GPU.
Uses Colab's ngrok integration — set COLAB_NGROK_TOKEN as a GitHub secret.
"""

import json
import logging
import os
import sys
import time
import urllib.parse
import urllib.request

log = logging.getLogger("colab_trigger")

POLL_INTERVAL = 60
MAX_POLLS = 120

COLAB_NOTEBOOK_URL = os.environ.get(
    "COLAB_NOTEBOOK_URL",
    "https://colab.research.google.com/github/your-org/video-automation/blob/main/colab/video_pipeline.ipynb",
)


def trigger_colab() -> dict:
    """Send a POST to the Colab ngrok endpoint to start the notebook.

    Environment variables (GitHub secrets):
      COLAB_NGROCK_TOKEN — ngrok auth token for Colab tunnel
      GEMINI_API_KEY     — passed through to the notebook
      YOUTUBE_CLIENT_ID, etc. — OAuth credentials
    """
    ngrok_token = os.environ.get("COLAB_NGROCK_TOKEN", "")
    if not ngrok_token:
        msg = "COLAB_NGROCK_TOKEN not set — cannot trigger Colab"
        log.error(msg)
        return {"status": "skipped", "reason": msg}

    payload = {
        "notebook_url": COLAB_NOTEBOOK_URL,
        "params": {
            "GITHUB_TOKEN": os.environ.get("GITHUB_TOKEN", ""),
            "GITHUB_MODEL": os.environ.get("GITHUB_MODEL", "gpt-4o-mini"),
            "NICHE": os.environ.get("NICHE", "Health & Fitness"),
            "TARGET_AUDIENCE": os.environ.get("TARGET_AUDIENCE", "General"),
            "CONTENT_STYLE": os.environ.get("CONTENT_STYLE", "ai_video"),
            "VOICE_GENDER": os.environ.get("VOICE_GENDER", "male"),
            "YOUTUBE_CLIENT_ID": os.environ.get("YOUTUBE_CLIENT_ID", ""),
            "YOUTUBE_CLIENT_SECRET": os.environ.get("YOUTUBE_CLIENT_SECRET", ""),
            "YOUTUBE_REFRESH_TOKEN": os.environ.get("YOUTUBE_REFRESH_TOKEN", ""),
            "TIKTOK_ACCESS_TOKEN": os.environ.get("TIKTOK_ACCESS_TOKEN", ""),
            "INSTAGRAM_ACCESS_TOKEN": os.environ.get("INSTAGRAM_ACCESS_TOKEN", ""),
            "INSTAGRAM_USER_ID": os.environ.get("INSTAGRAM_USER_ID", ""),
            "PIXABAY_API_KEY": os.environ.get("PIXABAY_API_KEY", ""),
        },
        "ngrok_token": ngrok_token,
    }

    tunnel_url = os.environ.get(
        "COLAB_TUNNEL_URL", "https://your-tunnel.ngrok.io/run_notebook"
    )

    try:
        data = json.dumps(payload).encode()
        req = urllib.request.Request(
            tunnel_url, data=data, headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
        log.info("Colab trigger sent — session started")
        return {"status": "started", "result": result}
    except Exception as e:
        log.error(f"Colab trigger failed: {e}")
        return {"status": "failed", "error": str(e)}


def poll_results(session_id: str, timeout_minutes: int = 120) -> dict:
    """Poll Colab for pipeline completion.

    The notebook posts results.json to a known endpoint on completion.
    """
    poll_url = os.environ.get(
        "COLAB_RESULTS_URL", "https://your-tunnel.ngrok.io/results"
    )
    deadline = time.time() + timeout_minutes * 60

    while time.time() < deadline:
        try:
            params = urllib.parse.urlencode({"session_id": session_id})
            with urllib.request.urlopen(
                f"{poll_url}?{params}", timeout=15
            ) as resp:
                data = json.loads(resp.read().decode())
                if data.get("status") in ("completed", "failed"):
                    log.info(f"Pipeline {data['status']}")
                    return data
        except Exception as e:
            log.warning(f"Poll failed: {e}")
        time.sleep(POLL_INTERVAL)

    return {"status": "timeout", "session_id": session_id}


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    action = sys.argv[1] if len(sys.argv) > 1 else "trigger"

    if action == "trigger":
        result = trigger_colab()
        if result["status"] == "started":
            session_id = result.get("result", {}).get("session_id", "")
            if session_id:
                print(json.dumps({"session_id": session_id}))
                final = poll_results(session_id)
                print(json.dumps(final))
            else:
                print(json.dumps(result))
        else:
            print(json.dumps(result))
            sys.exit(1)
    elif action == "poll":
        session_id = sys.argv[2] if len(sys.argv) > 2 else ""
        result = poll_results(session_id)
        print(json.dumps(result))
    else:
        print(json.dumps({"status": "error", "message": f"Unknown action: {action}"}))
        sys.exit(1)


if __name__ == "__main__":
    main()
