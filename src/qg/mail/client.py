from __future__ import annotations

import time
from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class MailMessage:
    message_id: int
    sender: str
    recipients: list[str]
    subject: str


class MailCatcherClient:
    def __init__(self, base_url: str = "http://127.0.0.1:1080") -> None:
        self._client = httpx.Client(base_url=base_url.rstrip("/"), timeout=10.0)

    def wait_for_message(self, recipient: str, timeout: float = 10.0) -> MailMessage:
        deadline = time.monotonic() + timeout
        target = recipient.lower()
        while time.monotonic() < deadline:
            messages = self._client.get("/messages").json()
            for msg in messages:
                recipients = [r.lower() for r in msg.get("recipients", [])]
                if any(target in r for r in recipients):
                    return MailMessage(
                        message_id=int(msg["id"]),
                        sender=str(msg.get("sender", "")),
                        recipients=recipients,
                        subject=str(msg.get("subject", "")),
                    )
            time.sleep(0.5)
        raise TimeoutError(f"No email arrived for {recipient} within {timeout}s")

    def get_html(self, message_id: int) -> str:
        resp = self._client.get(f"/messages/{message_id}.html")
        resp.raise_for_status()
        return resp.text

    def delete_message(self, message_id: int) -> None:
        self._client.delete(f"/messages/{message_id}")