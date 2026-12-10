---
name: reel-video-builder
description: Renders a QA-approved Wylth reel storyboard (e.g. outputs/reel-final.md) into a 1080x1920, 30fps vertical dark-mode fintech MP4 video with edge-tts Indian-English narration, top Title Text Hook, split-screen UI cards, and word-by-word captions using free local Python libraries.
---

# Reel Video Builder Skill

Use this skill after a storyboard passes `reel-qa-audit` (`outputs/qa-final.md`) to render an actual MP4 reel (`outputs/wylth-reel.mp4`) locally using 100% free Python tools (`edge-tts`, `Pillow`, `imageio-ffmpeg`, `numpy`).

## Prerequisites & Inputs
1. Ensure the target storyboard (default: `outputs/reel-final.md`) has passed `.agents/skills/reel-qa-audit/SKILL.md`.
2. Ensure Python `.venv` has packages installed from `scripts/requirements.txt`:
   - `edge-tts` (Indian-English voice `en-IN-PrabhatNeural` + word boundary timings)
   - `Pillow` (1080x1920 dark-mode fintech UI cards, split-screen comparisons, charts, top Title Text Hook, and word-by-word captions)
   - `imageio-ffmpeg` (bundled `ffmpeg` binary — zero external system ffmpeg install needed)
   - `numpy` (fast frame buffer generation / animation)

## Rendering Rules
- **Resolution & FPS:** `1080x1920` (9:16 vertical), `30 fps`, H.264 (`libx264`) + AAC audio (`outputs/wylth-reel.mp4`).
- **Duration Guardrail:** Total video duration must land strictly within **30–45 seconds**.
- **Visual Fidelity:**
  - Bold top **Title Text Hook** (`TITLE:` from row 1) pinned cleanly in the upper negative-space header, separate from lower-third **word-by-word captions**.
  - Scene visuals driven directly by the storyboard rows (split-screen `₹8,00,000` surprise redemption vs. Wylth `0–100` churn alert, two-line compounding race chart for LAMF vs. redeeming, Place Order 2.0 + Research 360 split-screen, ~₹10,000/yr flat pricing & client ownership, and `Book a demo at wylth.com` CTA end-card).
- **Audio Sync:** Synthesize speech per scene (or full narration with `WordBoundary` timestamps) using `en-IN-PrabhatNeural`, align scene transitions and word highlights directly to real synthesized speech timing, and verify the final MP4 dimensions, frame rate, and duration.

## Execution Command
```powershell
.\.venv\Scripts\python.exe scripts\render_reel.py --input outputs\reel-final.md --output outputs\wylth-reel.mp4
```
