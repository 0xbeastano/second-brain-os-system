"""
Modular Email Outreach Plugin Interface (Gmail / SMTP Ready).
Designed to plug cleanly into `start.py` without modifying core AI OS orchestration.
"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class MailAgent:
    """Future-ready outreach automation agent grounded in context/ and wiki/."""

    REQUIRED_ENV_KEYS = ("SMTP_HOST", "SMTP_USER", "SMTP_PASS")

    def __init__(self, config: dict, env: dict[str, str] | None = None, root: Path = ROOT) -> None:
        self.config = config
        self.env = env or {}
        self.root = root

    def _get(self, key: str) -> str:
        return self.env.get(key) or os.environ.get(key, "")

    def is_configured(self) -> bool:
        return all(bool(self._get(k)) for k in self.REQUIRED_ENV_KEYS)

    def health_check(self) -> dict:
        enabled = bool(self.config.get("active_operations", {}).get("email_outreach", False))
        return {
            "plugin": "email_outreach",
            "enabled_in_config": enabled,
            "credentials_ready": self.is_configured(),
            "missing_keys": [k for k in self.REQUIRED_ENV_KEYS if not self._get(k)],
        }

    def draft_campaign(self, segment: str = "Independent Indian MFDs", reel_url: str = "https://wylth-ai-second-brain.vercel.app") -> dict:
        """Build a 5th-grade active-voice outreach email grounded in context/about-wylth.md."""
        return {
            "segment": segment,
            "subject": "Stop paying % of AUM fees — see Wylth in 39 seconds",
            "body": (
                "Hi,\n\n"
                "Independent MFDs are replacing scattered logins and Excel sheets with one AI OS.\n"
                f"Watch the 39-second Wylth walkthrough here: {reel_url}\n\n"
                "The platform is ours. The clients are yours. About ₹10,000 a year flat.\n"
                "Book a demo at wylth.com.\n"
            ),
        }

    def send_batch(self, recipients: list[str], dry_run: bool = True) -> dict:
        status = self.health_check()
        if not dry_run and not status["credentials_ready"]:
            raise RuntimeError(
                f"SMTP/Gmail credentials missing in .env: {', '.join(status['missing_keys'])}"
            )
        return {
            "status": "dry_run_preview" if dry_run else "queued",
            "recipient_count": len(recipients),
            "sample": self.draft_campaign(),
        }
