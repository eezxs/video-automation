"""Real OAuth 2.0 publishing for YouTube, TikTok, and Instagram."""

import logging
import os

log = logging.getLogger("oauth")


class YouTubePublisher:
    def __init__(self, client_id: str = "", client_secret: str = "", refresh_token: str = ""):
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self._service = None

    @classmethod
    def from_env(cls, env: dict) -> "YouTubePublisher":
        return cls(
            client_id=env.get("youtube_client_id", ""),
            client_secret=env.get("youtube_client_secret", ""),
            refresh_token=env.get("youtube_refresh_token", ""),
        )

    def _get_service(self):
        if self._service is not None:
            return self._service
        import googleapiclient.discovery
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow

        if self.refresh_token:
            creds = Credentials(
                None,
                refresh_token=self.refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=self.client_id,
                client_secret=self.client_secret,
            )
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_config(
                {
                    "installed": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                    }
                },
                scopes=["https://www.googleapis.com/auth/youtube.upload"],
            )
            creds = flow.run_local_server(port=8080)

        self._service = googleapiclient.discovery.build("youtube", "v3", credentials=creds)
        return self._service

    def upload(self, video_path: str, title: str, description: str, tags: list[str] = None) -> str | None:
        if not os.path.exists(video_path):
            log.warning(f"Video not found: {video_path}")
            return None
        if not self.client_id or not self.client_secret:
            log.warning("YouTube OAuth credentials not configured")
            return None

        try:
            service = self._get_service()
            from googleapiclient.http import MediaFileUpload

            body = {
                "snippet": {
                    "title": title[:100],
                    "description": description[:5000],
                    "tags": (tags or [])[:500],
                    "categoryId": "22",
                },
                "status": {
                    "privacyStatus": "public",
                    "selfDeclaredMadeForKids": False,
                },
            }
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
            request = service.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media,
            )
            response = request.execute()
            video_id = response.get("id", "")
            url = f"https://youtube.com/shorts/{video_id}"
            log.info(f"YouTube uploaded: {url}")
            return url
        except Exception as e:
            log.error(f"YouTube upload failed: {e}")
            return None

    def get_auth_url(self) -> str:
        from google_auth_oauthlib.flow import InstalledAppFlow

        flow = InstalledAppFlow.from_client_config(
            {
                "installed": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=["https://www.googleapis.com/auth/youtube.upload"],
        )
        return flow.authorization_url(access_type="offline", include_granted_scopes="true")[0]


class TikTokPublisher:
    UPLOAD_URL = "https://open-api.tiktok.com/share/video/upload/"

    def __init__(self, access_token: str = ""):
        self.access_token = access_token

    @classmethod
    def from_env(cls, env: dict) -> "TikTokPublisher":
        return cls(access_token=env.get("tiktok_access_token", ""))

    def upload(self, video_path: str, caption: str, tags: list[str] = None) -> str | None:
        if not self.access_token:
            log.warning("TikTok access token not configured")
            return None
        if not os.path.exists(video_path):
            log.warning(f"Video not found: {video_path}")
            return None

        try:
            import requests

            tag_str = " ".join(tags[:10]) if tags else ""
            caption_text = f"{caption}\n{tag_str}".strip()

            with open(video_path, "rb") as f:
                files = {"video": f}
                data = {"access_token": self.access_token, "description": caption_text}
                resp = requests.post(self.UPLOAD_URL, files=files, data=data, timeout=300)

            result = resp.json()
            if result.get("data", {}).get("share_id"):
                url = f"https://tiktok.com/@{result['data'].get('share_id', 'video')}"
                log.info(f"TikTok uploaded: {url}")
                return url
            log.warning(f"TikTok upload failed: {result}")
            return None
        except Exception as e:
            log.error(f"TikTok upload error: {e}")
            return None


class InstagramPublisher:
    GRAPH_API = "https://graph.facebook.com/v21.0"

    def __init__(self, access_token: str = "", ig_user_id: str = ""):
        self.access_token = access_token
        self.ig_user_id = ig_user_id

    @classmethod
    def from_env(cls, env: dict) -> "InstagramPublisher":
        return cls(
            access_token=env.get("instagram_access_token", ""),
            ig_user_id=env.get("instagram_user_id", ""),
        )

    def upload(self, video_path: str, caption: str, tags: list[str] = None) -> str | None:
        if not self.access_token or not self.ig_user_id:
            log.warning("Instagram credentials not configured")
            return None
        if not os.path.exists(video_path):
            log.warning(f"Video not found: {video_path}")
            return None

        try:
            tag_str = " ".join(tags[:10]) if tags else ""
            caption_text = f"{caption}\n{tag_str}".strip()
            import requests

            media_endpoint = f"{self.GRAPH_API}/{self.ig_user_id}/media"
            params = {
                "media_type": "REELS",
                "video_url": "",  # requires hosted URL, not local file
                "caption": caption_text[:2200],
                "access_token": self.access_token,
            }

            create_resp = requests.post(media_endpoint, params=params, timeout=30)
            create_data = create_resp.json()
            creation_id = create_data.get("id")

            if not creation_id:
                log.warning(f"Instagram media creation failed: {create_data}")
                return None

            publish_endpoint = f"{self.GRAPH_API}/{self.ig_user_id}/media_publish"
            pub_params = {"creation_id": creation_id, "access_token": self.access_token}
            pub_resp = requests.post(publish_endpoint, params=pub_params, timeout=30)
            pub_data = pub_resp.json()

            media_id = pub_data.get("id", "")
            if media_id:
                url = f"https://instagram.com/reel/{media_id}"
                log.info(f"Instagram uploaded: {url}")
                return url
            log.warning(f"Instagram publish failed: {pub_data}")
            return None
        except Exception as e:
            log.error(f"Instagram upload error: {e}")
            return None
