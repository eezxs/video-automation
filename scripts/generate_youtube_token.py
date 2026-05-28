"""Generate YouTube OAuth refresh token from .env or environment."""
import json, os, sys
from pathlib import Path

CLIENT_ID = os.environ.get("YOUTUBE_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("YOUTUBE_CLIENT_SECRET", "")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

if not CLIENT_ID or not CLIENT_SECRET:
    print("ERROR: Set YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET in .env or environment.")
    sys.exit(1)

client_config = {
    "installed": {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost"],
    }
}

from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
creds = flow.run_local_server(port=8080, open_browser=True)

print("\n" + "=" * 60)
print("REFRESH TOKEN (copy this):")
print("=" * 60)
print(creds.refresh_token)
print("=" * 60)

env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    env_content = env_path.read_text()
    if "YOUTUBE_REFRESH_TOKEN=" in env_content:
        lines = env_content.split("\n")
        new_lines = []
        for line in lines:
            if line.startswith("YOUTUBE_REFRESH_TOKEN="):
                new_lines.append(f"YOUTUBE_REFRESH_TOKEN={creds.refresh_token}")
            else:
                new_lines.append(line)
        env_path.write_text("\n".join(new_lines))
        print(f"Also saved to {env_path}")
