# Wylth AI Second Brain & Autonomous Reel OS

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Node 22+](https://img.shields.io/badge/Node.js-22%2B-339933?logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![HyperFrames 30fps](https://img.shields.io/badge/HyperFrames-30fps%20GSAP-00F0FF)](https://github.com/heygen-com/hyperframes)
[![Remotion 4](https://img.shields.io/badge/Remotion-4.0%20Spatial%203D-3B82F6)](https://www.remotion.dev/)
[![Claude Code & Antigravity](https://img.shields.io/badge/Agent%20OS-Claude%20Code%20%26%20Antigravity-F59E0B)](CLAUDE.md)
[![Live Vercel Demo](https://img.shields.io/badge/Live%20Demo-wylth--ai--second--brain.vercel.app-10B981)](https://wylth-ai-second-brain.vercel.app)

A portable, plug-and-play **AI Second Brain** and **Zero-Hallucination Short-Form Video OS** built for **Wylth (by A3 Tech)** using **Nate Herk's Four Cs**, **Andrej Karpathy's LLM Wiki**, **Kallaway's 3-Hook Framework**, and **The Bike Method**.

- **Live 3D Neural OS & Reel Theater:** https://wylth-ai-second-brain.vercel.app
  - Start on **`00 // SYSTEM OVERVIEW`** (interactive 5-stage pipeline visualizer + CLI simulator over the live Three.js cortical brain)
  - Jump into **`01 // NEURAL CORE`** (`ASK SECOND BRAIN` RAG + AUM math assistant + 3 firing traces)
  - Watch all 5 flagship reels inside **`02 // REEL THEATER & ARTIFACTS`** (`V5 Live Graphs + Three.js`, `V6 Editorial 3D Tactile`, `V4 HyperFrames 30fps`, `V1 Apple Studio OS`, `V3 Spatial-Glass 3D`)

---

## End-to-End Architecture Diagram

```mermaid
flowchart LR
    A[git clone + python setup.py /setup] --> B[brain.config.json + .env + AGENTS.md == CLAUDE.md]
    B --> C[python start.py /start --topic]
    C --> D[Grounded Wiki Guard<br/>context/ + wiki/ Do-not-claim rules]
    D --> E[Kallaway 7-Step Hook Generator<br/>+ 6-Check No-AI-Image QA Gate]
    E --> F[Concurrent Edge-TTS en-IN-PrabhatNeural<br/>WordBoundary + TTS_PHONETIC_MAP]
    F --> G{Visual Render Engine}
    G -->|hyperframes_30fps| H[15 Live Data-Viz + Three.js Templates<br/>Export/<slug>.mp4]
    G -->|remotion_react_bits| I[React Bits + Spatial 3D TSX<br/>outputs/wylth-reel-3d.mp4]
    H --> J[scripts/build_brain_site.py<br/>site/brain-data.json]
    I --> J
    J --> K[3D Neural Brain + /api/ask RAG UI<br/>https://wylth-ai-second-brain.vercel.app]
```

---

## Visual 5-Stage Pipeline

| Stage | Module / Entrypoint | What Happens | Verified Output |
| :--- | :--- | :--- | :--- |
| **01 // Portable Setup** | `setup.py` / `/setup` | Verifies Python, Node.js, FFmpeg, HyperFrames, and Playwright; configures `brain.config.json` + `.env`; enforces `AGENTS.md` ↔ `CLAUDE.md` SHA-256 parity | Ready runtime + `ACTIVE_RUNTIME_CONFIG` |
| **02 // Topic Trigger** | `start.py` / `/start` | Routes a single MFD topic cleanly into `modules/reel_engine.py` (with `mail_agent.py` & `voice_agent.py` plugin slots) | Routed modular execution |
| **03 // Grounded Wiki Guard** | `context/*.md` + `wiki/*.md` | Scores interconnected `[[wikilinks]]`, extracts `Script-safe claims`, and enforces every `Do not claim` exclusion | Zero unverified product metrics |
| **04 // 3-Hook + Word Sync** | `auto_produce_reel.py` + `generate_hyperframes_timings.py` | Aligns Visual, Spoken (`≤12w`), and Title (`≤6w`) hooks; enforces `85–110` words & zero buzzwords; locks concurrent `edge-tts` timestamps | QA `PASS` + `work/timings.json` |
| **05 // 30fps Render & Sync** | `run_reel_pipeline.py` + `build_brain_site.py` | Renders `1080×1920 @ 30fps` MP4 (`hyperframes lint` + snapshots + `ffprobe`) and updates `site/brain-data.json` | Exported MP4 + live 3D neuron |

---

## 3-Command PC Quickstart

Clone and run on any Windows/macOS/Linux workstation in three commands:

```bash
# 1. Clone the repository
git clone https://github.com/0xbeastano/wylth-second-brain.git wylth-second-brain && cd wylth-second-brain

# 2. Check dependencies, pick active engines/operations, and write brain.config.json + optional .env keys
python setup.py

# 3. Launch the interactive AI OS menu or pass any topic directly
python start.py
```

Non-interactive & slash-command modes:
- `python setup.py --check` — Non-destructive pre-flight check (`Python`, `Node`, `FFmpeg`, `HyperFrames`, Python deps).
- `python start.py --dry-run --topic "How Wylth simplifies mutual fund distributor operations"` — Runs Wiki retrieval + 5-check QA preview without rendering.
- `python start.py --topic "<your topic>"` — Generates, audits, renders (`30fps`), and syncs the new reel to the 3D Neural Brain.
- `/setup` & `/start` — Built cleanly for both **Antigravity** (`.agents/workflows/`) and **Claude Code** (`.claude/commands/`).

---

## Configuration & Portability Reference

<details>
<summary><strong>brain.config.example.json</strong> (Copied to git-ignored <code>brain.config.json</code> by <code>setup.py</code>)</summary>

```json
{
  "active_operations": {
    "reel_generator": true,
    "email_outreach": false,
    "outbound_calls": false,
    "neural_brain_ui": true
  },
  "style_mode": "pretrained",
  "visual_engine": "hyperframes_30fps",
  "llm_provider": "offline_grounded",
  "auto_sync_brain": true
}
```

</details>

<details>
<summary><strong>Dual Control Plane</strong> (Identical <code>AGENTS.md</code> &amp; <code>CLAUDE.md</code> + Mirrored Skills)</summary>

| Path | Role |
| :--- | :--- |
| `AGENTS.md` / `CLAUDE.md` | Byte-for-byte SHA-256 identical rules, Routing Map, Bike Method, and `ACTIVE_RUNTIME_CONFIG` |
| `.agents/` & `.claude/` | Identical skills (`kallaway-hooks`, `wylth-reel-script`, `reel-qa-audit`, `viral-reel-scaler`, `saas-explainer-video`, `spatial-glass-motion`) + `/setup` & `/start` workflows |
| `modules/` | Pluggable `reel_engine.py`, `mail_agent.py` (SMTP/Gmail), and `voice_agent.py` (Vapi/Twilio) |
| `SYSTEM-DESIGN.md` & `MASTER-SYSTEM-PLANNER.md` | Executive system design brief & 6-section Zero-to-One planner |

</details>
