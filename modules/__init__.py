"""Modular AI OS plugins and configuration helpers."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .mail_agent import MailAgent
from .reel_engine import ReelEngine
from .voice_agent import VoiceAgent

ROOT = Path(__file__).resolve().parent.parent

__all__ = [
    "MailAgent",
    "ReelEngine",
    "VoiceAgent",
    "load_brain_config",
    "load_env_file",
]


def load_env_file(env_path: Path | None = None) -> dict[str, str]:
    """Load key=value secrets from .env without mutating git-tracked files."""
    path = env_path or (ROOT / ".env")
    loaded: dict[str, str] = {}
    if not path.exists():
        return loaded
    for line in path.read_text(encoding="utf-8").splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#") or "=" not in clean:
            continue
        key, val = clean.split("=", 1)
        k = key.strip()
        v = val.strip().strip('"').strip("'")
        if k:
            loaded[k] = v
            os.environ.setdefault(k, v)
    return loaded


def load_brain_config(config_path: Path | None = None) -> dict:
    """Load brain.config.json (or raise FileNotFoundError if setup has not run)."""
    path = config_path or (ROOT / "brain.config.json")
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path.name}. Run `python setup.py` first to initialize your AI OS."
        )
    return json.loads(path.read_text(encoding="utf-8"))
