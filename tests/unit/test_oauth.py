from unittest.mock import MagicMock, mock_open, patch

from shared.oauth import InstagramPublisher, TikTokPublisher, YouTubePublisher


class TestYouTubePublisher:
    def test_from_env(self):
        env = {"youtube_client_id": "id", "youtube_client_secret": "secret", "youtube_refresh_token": "token"}
        pub = YouTubePublisher.from_env(env)
        assert pub.client_id == "id"
        assert pub.client_secret == "secret"
        assert pub.refresh_token == "token"

    def test_from_env_empty(self):
        pub = YouTubePublisher.from_env({})
        assert pub.client_id == ""
        assert pub.client_secret == ""

    def test_upload_no_credentials(self):
        pub = YouTubePublisher()
        result = pub.upload("/tmp/vid.mp4", "title", "desc")
        assert result is None

    def test_upload_file_not_found(self):
        pub = YouTubePublisher(client_id="id", client_secret="secret")
        with patch("os.path.exists", return_value=False):
            result = pub.upload("/tmp/nonexistent.mp4", "title", "desc")
            assert result is None

    def test_upload_success(self):
        pub = YouTubePublisher(client_id="id", client_secret="secret")
        mock_service = MagicMock()
        mock_request = MagicMock()
        mock_request.execute.return_value = {"id": "abc123"}
        mock_service.videos.return_value.insert.return_value = mock_request

        with patch.object(pub, "_get_service", return_value=mock_service), \
             patch("os.path.exists", return_value=True), \
             patch("builtins.open", mock_open(read_data=b"data")):
            url = pub.upload("/tmp/vid.mp4", "Test Title", "Test Desc", ["#tag"])
            assert url == "https://youtube.com/shorts/abc123"

    def test_upload_api_failure(self):
        pub = YouTubePublisher(client_id="id", client_secret="secret")
        mock_service = MagicMock()
        mock_service.videos.return_value.insert.side_effect = Exception("API error")

        with patch.object(pub, "_get_service", return_value=mock_service), \
             patch("os.path.exists", return_value=True), \
             patch("builtins.open", mock_open(read_data=b"data")):
            url = pub.upload("/tmp/vid.mp4", "title", "desc")
            assert url is None


class TestTikTokPublisher:
    def test_from_env(self):
        env = {"tiktok_access_token": "token123"}
        pub = TikTokPublisher.from_env(env)
        assert pub.access_token == "token123"

    def test_upload_no_token(self):
        pub = TikTokPublisher()
        result = pub.upload("/tmp/vid.mp4", "caption")
        assert result is None

    def test_upload_file_not_found(self):
        pub = TikTokPublisher(access_token="token")
        with patch("os.path.exists", return_value=False):
            result = pub.upload("/tmp/vid.mp4", "caption")
            assert result is None

    def test_upload_success(self):
        pub = TikTokPublisher(access_token="token")
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"share_id": "sh123"}}

        with patch("requests.post", return_value=mock_response), \
             patch("os.path.exists", return_value=True), \
             patch("builtins.open", mock_open(read_data=b"data")):
            url = pub.upload("/tmp/vid.mp4", "Cool video", ["#viral"])
            assert url is not None
            assert "tiktok.com" in url

    def test_upload_failure(self):
        pub = TikTokPublisher(access_token="token")
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {}}

        with patch("requests.post", return_value=mock_response), \
             patch("os.path.exists", return_value=True), \
             patch("builtins.open", mock_open(read_data=b"data")):
            url = pub.upload("/tmp/vid.mp4", "caption", [])
            assert url is None


class TestInstagramPublisher:
    def test_from_env(self):
        env = {"instagram_access_token": "token", "instagram_user_id": "12345"}
        pub = InstagramPublisher.from_env(env)
        assert pub.access_token == "token"
        assert pub.ig_user_id == "12345"

    def test_upload_no_credentials(self):
        pub = InstagramPublisher()
        result = pub.upload("/tmp/vid.mp4", "caption")
        assert result is None

    def test_upload_file_not_found(self):
        pub = InstagramPublisher(access_token="token", ig_user_id="123")
        with patch("os.path.exists", return_value=False):
            result = pub.upload("/tmp/vid.mp4", "caption")
            assert result is None

    def test_upload_success(self):
        pub = InstagramPublisher(access_token="token", ig_user_id="12345")
        mock_create_resp = MagicMock()
        mock_create_resp.json.return_value = {"id": "creation_abc"}
        mock_pub_resp = MagicMock()
        mock_pub_resp.json.return_value = {"id": "media_xyz"}

        with patch("requests.post") as mock_post, \
             patch("os.path.exists", return_value=True):
            mock_post.side_effect = [mock_create_resp, mock_pub_resp]
            url = pub.upload("/tmp/vid.mp4", "Cool reel", ["#trending"])
            assert url == "https://instagram.com/reel/media_xyz"

    def test_upload_creation_fails(self):
        pub = InstagramPublisher(access_token="token", ig_user_id="12345")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"error": {"message": "bad"}}

        with patch("requests.post", return_value=mock_resp), \
             patch("os.path.exists", return_value=True):
            url = pub.upload("/tmp/vid.mp4", "caption")
            assert url is None
