---
description: Interactive environment check, dependency install, style selection, API key (.env) setup, and brain.config.json initialization for Wylth AI OS.
---

# `/setup` — Configure Wylth AI Second Brain & Video OS

Run the interactive setup configurator or pre-flight check:

1. Check host runtimes and dependencies first:
   ```powershell
   python setup.py --check
   ```
2. Run the interactive AI OS configurator wizard:
   ```powershell
   python setup.py
   ```
   - Enables selected operations (`reel_generator`, `email_outreach`, `outbound_calls`, `neural_brain_ui`).
   - Chooses `pretrained` (`references/master-style-sheet.md` + `viral-reel-scaler`) or extracts keyframes from custom `Style Reference/*.mp4` videos.
   - Selects default `visual_engine` (`hyperframes_30fps`, `remotion_nano_3d`, or `hybrid_veo_broll`).
   - Optionally writes `GROQ_API_KEY` or `GEMINI_API_KEY` strictly into git-ignored `.env`.
   - Writes git-ignored `brain.config.json` and syncs the `ACTIVE_RUNTIME_CONFIG` block across `AGENTS.md` and `CLAUDE.md`.
3. When complete, launch operations via `python start.py` or `/start`.
