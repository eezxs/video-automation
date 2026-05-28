"""Tests for Colab trigger script."""

import os
from unittest.mock import MagicMock, patch


class TestColabTrigger:
    def test_trigger_colab_no_token(self):
        from colab.trigger import trigger_colab
        with patch.dict(os.environ, {}, clear=True):
            result = trigger_colab()
        assert result["status"] == "skipped"

    def test_trigger_colab_with_token(self):
        from colab.trigger import trigger_colab
        mock_resp = MagicMock()
        mock_resp.read.return_value = b'{"session_id":"sess_123"}'
        cm = MagicMock()
        cm.__enter__.return_value = mock_resp
        with patch.dict(os.environ, {
            "COLAB_NGROCK_TOKEN": "test_token",
        }, clear=True), \
             patch("urllib.request.urlopen", return_value=cm):
            result = trigger_colab()
        assert result["status"] == "started"

    def test_trigger_colab_network_error(self):
        from colab.trigger import trigger_colab
        with patch.dict(os.environ, {
            "COLAB_NGROCK_TOKEN": "test_token",
        }, clear=True), \
             patch("urllib.request.urlopen", side_effect=Exception("timeout")):
            result = trigger_colab()
        assert result["status"] == "failed"

    def test_poll_results_timeout(self):
        from colab.trigger import poll_results
        calls = [0]
        def fake_time():
            calls[0] += 1
            return 100.0 if calls[0] <= 1 else 999.0
        with patch("urllib.request.urlopen", side_effect=Exception("no response")), \
             patch("colab.trigger.POLL_INTERVAL", 0.01), \
             patch("colab.trigger.time.time", side_effect=fake_time):
            result = poll_results("sess_1", timeout_minutes=0)
        assert result["status"] == "timeout"

    def test_poll_results_completed(self):
        from colab.trigger import poll_results
        mock_resp = MagicMock()
        mock_resp.read.return_value = b'{"status":"completed","run_id":"run_001"}'
        cm = MagicMock()
        cm.__enter__.return_value = mock_resp
        calls = [0]
        def fake_time():
            calls[0] += 1
            return 100.0 if calls[0] <= 1 else 100.1
        with patch("urllib.request.urlopen", return_value=cm), \
             patch("colab.trigger.POLL_INTERVAL", 0.01), \
             patch("colab.trigger.time.time", side_effect=fake_time):
            result = poll_results("sess_1", timeout_minutes=1)
        assert result["status"] == "completed"

    def test_main_trigger(self):
        from colab.trigger import main
        with patch("colab.trigger.trigger_colab", return_value={"status": "started", "result": {"session_id": "s_1"}}), \
             patch("colab.trigger.poll_results", return_value={"status": "completed"}), \
             patch("sys.argv", ["trigger.py", "trigger"]), \
             patch("builtins.print") as mock_print:
            main()
            args = [c[0][0] for c in mock_print.call_args_list]
            combined = " ".join(args)
            assert "completed" in combined

    def test_main_unknown_action(self):
        from colab.trigger import main
        with patch("sys.argv", ["trigger.py", "bogus"]), \
             patch("sys.exit") as mock_exit:
            main()
            mock_exit.assert_called_once_with(1)
