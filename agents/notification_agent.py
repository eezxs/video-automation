"""Notification Agent — sends pipeline alerts via Telegram / Discord webhooks."""

import json
import logging

from shared.config import Config

log = logging.getLogger("notification_agent")


class NotificationAgent:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()

    def send_pipeline_complete(self, result: dict):
        topic = result.get("topic", "Unknown")
        status = result.get("status", "unknown")
        video_file = result.get("video_file", "")
        publish_results = result.get("publish_results", {})
        run_id = result.get("run_id", "")

        lines = [
            "Pipeline Complete",
            f"Run: {run_id}",
            f"Status: {status}",
            f"Topic: {topic}",
        ]
        if video_file:
            lines.append(f"Video: {video_file}")
        for plat, url in publish_results.items():
            if url:
                lines.append(f"{plat}: {url}")

        message = "\n".join(lines)
        self._send(message)

    def send_failure(self, run_id: str, error: str):
        message = f"Pipeline Failed\nRun: {run_id}\nError: {error}"
        self._send(message)

    def _send(self, message: str):
        env = self.config.get("env", {})
        telegram_token = env.get("telegram_bot_token", "")
        telegram_chat_id = env.get("telegram_chat_id", "")
        discord_webhook = env.get("discord_webhook_url", "")

        sent = False
        if telegram_token and telegram_chat_id:
            sent = self._send_telegram(message, telegram_token, telegram_chat_id) or sent
        if discord_webhook:
            sent = self._send_discord(message, discord_webhook) or sent
        if not sent:
            log.info(f"Notification (no provider configured): {message[:100]}")

    def _send_telegram(self, message: str, token: str, chat_id: str) -> bool:
        try:
            import urllib.parse
            import urllib.request

            url = f"https://api.telegram.org/bot{token}/sendMessage"
            data = urllib.parse.urlencode({"chat_id": chat_id, "text": message}).encode()
            urllib.request.urlopen(url, data=data, timeout=10)
            log.info("Telegram notification sent")
            return True
        except Exception as e:
            log.warning(f"Telegram send failed: {e}")
            return False

    def _send_discord(self, message: str, webhook_url: str) -> bool:
        try:
            import urllib.request

            payload = json.dumps({"content": message}).encode()
            req = urllib.request.Request(
                webhook_url, data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=10)
            log.info("Discord notification sent")
            return True
        except Exception as e:
            log.warning(f"Discord send failed: {e}")
            return False
