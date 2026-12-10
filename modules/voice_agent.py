"""
Modular Outbound Voice Call Plugin Interface (Vapi / Twilio Ready).
Designed to plug cleanly into `start.py` without modifying core AI OS orchestration.
"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class VoiceAgent:
    """Future-ready outbound voice AI agent grounded in Wylth wiki claims."""

    REQUIRED_ENV_KEYS = ("VAPI_API_KEY", "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN")

    def __init__(self, config: dict, env: dict[str, str] | None = None, root: Path = ROOT) -> None:
        self.config = config
        self.env = env or {}
        self.root = root

    def _get(self, key: str) -> str:
        return self.env.get(key) or os.environ.get(key, "")

    def is_configured(self) -> bool:
        return bool(self._get("VAPI_API_KEY")) or (
            bool(self._get("TWILIO_ACCOUNT_SID")) and bool(self._get("TWILIO_AUTH_TOKEN"))
        )

    def health_check(self) -> dict:
        enabled = bool(self.config.get("active_operations", {}).get("outbound_calls", False))
        return {
            "plugin": "outbound_calls",
            "enabled_in_config": enabled,
            "credentials_ready": self.is_configured(),
            "supported_providers": ["vapi", "twilio"],
        }

    def build_call_brief(self, lead_name: str, pain_point: str = "silent redemptions") -> dict:
        """Create a compliant Wylth voice call script with Do-Not-Claim guardrails."""
        return {
            "lead_name": lead_name,
            "opening": (
                f"Hi {lead_name}, quick question—how do you spot clients about to redeem "
                f"early before {pain_point} hit your AUM?"
            ),
            "grounded_pitch": (
                "Wylth gives MFDs one unified cart across BSE, NSE, and MFU, 0-100 churn scoring, "
                "and a branded app for about ten thousand rupees flat per year."
            ),
            "cta": "Book a demo at wylth.com.",
        }

    def dispatch_call(self, phone: str, lead_name: str, dry_run: bool = True) -> dict:
        status = self.health_check()
        if not dry_run and not status["credentials_ready"]:
            raise RuntimeError("Missing VAPI_API_KEY or Twilio credentials in .env.")
        return {
            "status": "dry_run_preview" if dry_run else "dispatched",
            "phone": phone,
            "brief": self.build_call_brief(lead_name=lead_name),
        }
