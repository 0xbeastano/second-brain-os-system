---
name: viral-reel-studio
description: Autonomous Zero-Cost AI Video Engine in Viral Reel Studio/ using HyperFrames, FFmpeg, OpenAI Whisper, and Edge TTS to turn raw voiceovers, style references, or scripts into 1080x1920 vertical Reels exported to Viral Reel Studio/Export/.
---

# Viral Reel Studio — Zero-Cost AI Video Engine

Operate inside `Viral Reel Studio/` maintaining this directory contract:
- `Viral Reel Studio/Raw Footage/` — Input voiceovers, raw B-roll, and screen recordings.
- `Viral Reel Studio/Style Reference/` — Benchmark `.mp4` / `.mov` Reels for style extraction.
- `Viral Reel Studio/references/master-style-sheet.md` — Style bible (typography, safe zones `top >= 220px` & `bottom >= 260px`, easing curves, caption rules, `-16 LUFS` audio bed, zero `1px` bordered box clutter).
- `Viral Reel Studio/work/` — Active HyperFrames HTML/CSS/GSAP project (`work/reel/`), `timings.json`, `ref-frames/`, and snapshots.
- `Viral Reel Studio/Export/` — Final rendered `1080x1920` (`30fps`) `.mp4` Reels.

## Trigger A: `"Setup Video Engine"`
1. Verify `node --version`, `python --version`, `ffmpeg -version`, and `ffprobe -version` (install FFmpeg via `winget install Gyan.FFmpeg` on Windows or `brew install ffmpeg` on macOS if missing).
2. Install HyperFrames CLI & skill (`npm install -g hyperframes` + `npx -y skills@latest add heygen-com/hyperframes -y`).
3. Install `openai-whisper` and `edge-tts` into `.venv`.
4. Run `npx hyperframes doctor --json` and `npx hyperframes browser ensure` and report a concise Pass/Fail status table.

## Trigger B: Style Extraction (`Style Reference/` -> `references/master-style-sheet.md`)
1. Extract `fps=2` keyframe contact sheets via `ffmpeg` into `work/ref-frames/` and measure cadence with `whisper`.
2. Visually inspect frames and author `Viral Reel Studio/references/master-style-sheet.md`.

## Trigger C: 5-Stage Production Pipeline (`Export/<reel-name>.mp4`)
1. Lock word-level timings via Whisper (`--word_timestamps True`) or `edge-tts` (`timings.json`).
2. Scaffold & author seek-safe HyperFrames HTML/CSS/GSAP composition (`work/reel/`, `1080x1920`, `30fps`, `data-start` / `data-duration` attributes locked to `timings.json`).
3. Run `npx hyperframes lint`, `npx hyperframes check --json`, and `npx hyperframes snapshot` + inspect PNGs.
4. Preview via `npx hyperframes preview --background` (or export directly when requested).
5. Render via `npx hyperframes render --quality delivery -o "../Export/<reel-name>.mp4"` and verify with `ffprobe`.
