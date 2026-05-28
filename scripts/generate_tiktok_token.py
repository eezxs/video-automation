"""Generate TikTok access + refresh token (manual paste method)."""
import json, sys, urllib.error, urllib.parse, urllib.request

CLIENT_KEY = "awz033k9yomfnx8i"
CLIENT_SECRET = "vh3acBb5s0QUrKpchRKUC4YjXxQ4vwIZ"
REDIRECT_URI = "https://localhost"
SCOPES = "video.upload,video.publish"

auth_url = (
    "https://www.tiktok.com/v2/auth/authorize"
    "?client_key=" + CLIENT_KEY +
    "&scope=" + SCOPES +
    "&response_type=code&redirect_uri=" + REDIRECT_URI +
    "&state=1"
)
print("=" * 60)
print("STEP 1: Open this URL in your browser:")
print("=" * 60)
print(auth_url)
print("=" * 60)
print("Log in and click Authorize.")
print("You will be redirected to a URL like: https://localhost/?code=xxx&state=1")
print("Copy the ENTIRE redirect URL from the address bar and paste it here:")
print("=" * 60)
redirect_url = input("Paste URL: ").strip()

# Extract code from URL
parsed = urllib.parse.urlparse(redirect_url)
params = urllib.parse.parse_qs(parsed.query)
code = params.get("code", [None])[0]

if not code:
    print("ERROR: No authorization code found in URL.")
    sys.exit(1)

print("\nExchanging code for token...")

# Exchange code for token
token_url = "https://open.tiktokapis.com/v2/oauth/token/"
data = urllib.parse.urlencode({
    "client_key": CLIENT_KEY,
    "client_secret": CLIENT_SECRET,
    "code": code,
    "grant_type": "authorization_code",
    "redirect_uri": REDIRECT_URI,
}).encode()

req = urllib.request.Request(token_url, data=data, method="POST")
req.add_header("Content-Type", "application/x-www-form-urlencoded")

try:
    resp = urllib.request.urlopen(req)
    token_data = json.loads(resp.read().decode())
except Exception as e:
    print("ERROR: " + str(e.code) + " " + e.read().decode())
    sys.exit(1)

print("\n" + "=" * 60)
print("TIKTOK ACCESS TOKEN (انسخ هذا وأرسله لي):")
print("=" * 60)
print(token_data.get("access_token", "NOT FOUND"))
print("=" * 60)
if token_data.get("refresh_token"):
    print("\nREFRESH TOKEN:")
    print(token_data["refresh_token"])
    print("=" * 60)
print("\nExpires in: " + str(token_data.get("expires_in", "?")) + " seconds")
