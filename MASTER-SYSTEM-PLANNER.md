# Wylth AI Second Brain & Viral Video OS — Zero-to-One Master System Design & Execution Planner

> **Scope & Design Philosophy:** Grounded in Nate Herk's **Four Cs** (Context, Connections, Capabilities, Cadence) + Andrej Karpathy's **LLM Wiki** pattern + **The Bike Method** (every critique permanently upgrades the underlying `SKILL.md` rather than patching a single output).  
> **Non-Destructive Guarantee:** All metrics, schemas, file paths, hashes, and video specifications below are verified directly against the active workspace state without modifying any existing videos, scripts, or `site/` deployment artifacts.

---

## 1. High-Level System Architecture (The 5-Layer Stack)

```text
+===========================================================================================================+
|                                 LAYER 1: CONTROL PLANE (STARTUP & ROUTING)                                |
|   AGENTS.md  <==[ SHA-256 Identical Mirror ]==>  CLAUDE.md                                                |
|   - Standing Rules: Active Voice | 5th-Grade Spoken Lines | Zero Buzzwords | Strict Wiki Grounding        |
|   - Mandatory Gates: reel-qa-audit before delivery | Bike Method (update SKILL.md on critique)            |
|   - Trigger & Task Routing Map: Triggers A/B/C -> exact paths in context/, wiki/, references/, skills/    |
+===========================================================================================================+
                                                     |
                                                     v
+===========================================================================================================+
|                                  LAYER 2: GROUNDED DOMAIN MEMORY (TRUTH)                                  |
|   context/ (Evergreen)              wiki/ (Karpathy LLM Wiki)             references/ (Craft & Style)     |
|   - about-wylth.md                  - index.md ([[wikilinks]])            - kallaway-3-hooks-framework.md |
|   - mfd-avatar-pain-points.md       - place-order-2.md                      (4 mistakes, 7-step list,     |
|   - voice-and-style.md              - client-churn-predictor.md              4-question playback audit)   |
|                                     - research-360.md                     - master-style-sheet.md         |
|   * Rule: ~₹10,000/yr flat,         - white-label-multi-asset.md            (Arrow, Skedul, Teaser DNA,   |
|     not AUM-linked, wylth.com       * Explicit "Script-safe claims"          top>=220px, bottom>=260px,   |
|                                       & "Do not claim" guardrails            hard ban on 1px boxes)       |
+===========================================================================================================+
                                                     |
                                                     v
+===========================================================================================================+
|                            LAYER 3: COMPOSABLE AGENT SKILLS (.agents/ & .claude/)                         |
|   Ideation & Grounding           Asset & Styling                        Video Execution Engines           |
|   - kallaway-hooks               - wylth-asset-harvester                - viral-reel-scaler (30fps HF)    |
|   - wylth-reel-script            - kinetic-motion-director              - viral-reel-studio (Zero-Cost)   |
|   - reel-qa-audit (GATE)         - apple-motion / apple-design          - saas-explainer-video (Remotion) |
|                                  - launch-video / motion-design         - spatial-glass-motion (3D)       |
|                                  - saas-motion-explainer              - remotion-motion-graphics        |
|                                                                         - reel-video-builder (Legacy)     |
+===========================================================================================================+
                                                     |
                                                     v
+===========================================================================================================+
|                      LAYER 4: DETERMINISTIC MEDIA & SYNC ENGINE (AUDIO -> CODE -> MP4)                    |
|                                                                                                           |
|   [A] scripts/harvest_wylth_assets.py ---> Playwright Chromium ---> remotion-studio/public/wylth-assets/  |
|   [B] outputs/<slug>.md                                                                                   |
|         |                                                                                                 |
|         +---> HyperFrames Path (scripts/run_reel_pipeline.py):                                            |
|         |       1. scripts/generate_hyperframes_timings.py                                                |
|         |          - Concurrent asyncio.gather() edge-tts (en-IN-PrabhatNeural, +34%)                     |
|         |          - TTS_PHONETIC_MAP ("Wylth"->"Wealth" except "wylth.com"; "cart"->"kart")              |
|         |          - Single-pass ffmpeg trim + fade + loudnorm (I=-16) -> work/audio/beat_*.mp3           |
|         |          - Python wave SFX measurement + caption chunking -> work/timings.json                  |
|         |       2. scripts/build_hyperframes_reel.py                                                      |
|         |          - Maps 8 Layout templates (hook_expand..cta_search) -> work/reel/index.html (30fps)    |
|         |       3. npx.cmd hyperframes lint -> snapshot (--frames 8) -> render --no-browser-gpu           |
|         |          -> Export/<reel-name>.mp4                                                              |
|         |                                                                                                 |
|         +---> Remotion / Spatial-Glass Path (scripts/generate_audio.py -> remotion-studio/src/):          |
|                 1. Per-beat edge-tts (+36%) + WordBoundary -> remotion-studio/src/data/timeline.json      |
|                 2. WylthReel / AppleShots / spatial-glass primitives bound via cueLocalFrame()            |
|                 3. Remotion render -> outputs/wylth-reel.mp4 & outputs/wylth-reel-3d.mp4                  |
+===========================================================================================================+
                                                     |
                                                     v
+===========================================================================================================+
|                         LAYER 5: INTERACTIVE 3D NEURAL BRAIN & AI OS (site/ -> VERCEL)                    |
|   scripts/build_brain_site.py                                                                             |
|     - Scans 42 files across Control, Wiki, Context, References, Skills, Outputs/Prompts                   |
|     - Extracts 255 directed edges ([[wikilinks]] & path refs) + Four Cs metrics -> site/brain-data.json   |
|     - Mirrors outputs/wylth-reel.mp4 & outputs/wylth-reel-3d.mp4 -> site/assets/                          |
|                                                                                                           |
|   site/index.html + js/neural-engine.js + js/hud-controller.js + css/jarvis-hud.css                       |
|     - Three.js + UnrealBloomPass + CSS2DRenderer: 42 glowing neurons, 255 synapses, 3 morphing layouts    |
|     - RAG + Arithmetic Engine ("ASK SECOND BRAIN"):                                                       |
|         1. Retrieves top-6 relevant Markdown nodes + fires 3D cyan/gold firing traces                     |
|         2. Calls Vercel Serverless /api/ask (encrypted server-side GROQ_API_KEY: openai/gpt-oss-120b,     |
|            qwen/qwen3.8-27b, openai/gpt-oss-20b) OR falls back to Zero-Key Local RAG + Math Evaluator     |
|         3. Renders cited [[node]] chips (clickable fly-to) + Dual Reel Theater in AI OS view              |
|   Live Production URL: https://wylth-ai-second-brain.vercel.app (dpl_3GcdcS1KbhxvsvCTbq8ZMEitkzDE)        |
+===========================================================================================================+
```

---

## 2. Zero-to-One Build Chronology (Step-by-Step From Scratch to Current State)

### Phase 0 — Foundation & Grounded Wiki (Prompt 1)
- **Objective:** Establish the self-contained AI Second Brain using Nate Herk's Four Cs + Karpathy's LLM Wiki pattern for Wylth (by A3 Tech).
- **Files Created / Updated:**
  - `AGENTS.md`, `CLAUDE.md` (byte-for-byte identical mirror)
  - `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`
  - `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`
  - `references/kallaway-3-hooks-framework.md`
  - `.agents/skills/kallaway-hooks/SKILL.md`, `.agents/skills/wylth-reel-script/SKILL.md`, `.agents/skills/reel-qa-audit/SKILL.md`
  - `outputs/.gitkeep`, `prompts/prompt-log.md`
- **Engineering Problem Solved:** Eliminated LLM feature hallucination and corporate fluff by separating evergreen truth (`context/`), claim-guarded product specs with `Script-safe claims` / `Do not claim` lists (`wiki/`), hook theory (`references/`), and single-job execution workflows (`skills/`).
- **Verified Output:** Complete Four Cs + Wiki directory topology with startup routing in `AGENTS.md` and `CLAUDE.md`.

### Phase 1 — Hook & Script Grounding + First Video Prototype (Prompts 2–4)
- **Objective:** Execute the text-to-script QA pipeline, apply the first Bike Method critique, and render a local free video prototype.
- **Files Created / Updated:**
  - `outputs/hooks-v1.md`, `outputs/reel-v1.md`, `outputs/qa-report-v1.md`
  - Bike Method update to `.agents/skills/wylth-reel-script/SKILL.md` -> `outputs/reel-final.md`, `outputs/qa-final.md`
  - `.agents/skills/reel-video-builder/SKILL.md`, `scripts/requirements.txt`, `scripts/render_reel.py`, `brain.html`, `README.md`
  - Upgraded via `.agents/skills/kinetic-motion-director/SKILL.md` and `.agents/skills/remotion-motion-graphics/SKILL.md` (`remotion-studio/`).
- **Engineering Problem Solved:** Banned generic B-roll ("late-night desk", "single growth line") in favor of split-screen before/after visuals and enforced a 1:1 Spoken Hook ↔ Title Text Hook lock. Replaced static Pillow card slideshows with physics-driven Remotion compositions (`spring()` + 3-property entrances).
- **Verified Output:** First QA-audited storyboards (`outputs/qa-final.md`) and initial `remotion-studio/` composition (`WylthReel`).

### Phase 2 — Apple Motion, Style Sampling & Real Asset Harvesting (Prompts 5–10)
- **Objective:** Replace generic dark-grid mockups with studio-white/obsidian Apple-grade SaaS motion, real `wylth.com` UI assets, and frame-locked audio sync.
- **Files Created / Updated:**
  - Installed `.agents/skills/{apple-motion,apple-design,launch-video,motion-design}/SKILL.md` (and `.claude/skills/` mirrors)
  - Created `.agents/skills/saas-motion-explainer/SKILL.md`, `.agents/skills/saas-explainer-video/SKILL.md`, and `.agents/skills/wylth-asset-harvester/SKILL.md`
  - `scripts/harvest_wylth_assets.py` -> `remotion-studio/public/wylth-assets/` (`web-asset-*.png`, `wylth-logo-alpha.png`)
  - `scripts/generate_audio.py` -> `remotion-studio/public/audio/beat_1.mp3..beat_8.mp3` + `remotion-studio/src/data/timeline.json`
- **Engineering Problem Solved:**
  1. Eliminated audio-to-scene drift by shifting from a single monolithic voiceover to **8 per-beat `edge-tts` MP3s** with captured `WordBoundary` millisecond timestamps driving Remotion `<Sequence>` durations (`Math.ceil((duration + 0.18) * 30)`).
  2. Eliminated hollow/invented UI metrics by harvesting authentic `wylth.com` product screenshots via Playwright.
  3. Eliminated AI caption splitting bugs by preserving `12,000+` / `~₹10,000` as single tokens and breaking caption pills cleanly at sentence punctuation.
- **Verified Output:** Self-contained `saas-explainer-video/SKILL.md`, `outputs/saas-style-proof.mp4` (`12.0s`), and harvested UI library in `remotion-studio/public/wylth-assets/`.

### Phase 3 — Bike Method Visual, Phonetic & Spatial-Glass Upgrades (Prompts 11, 14, 16)
- **Objective:** Fix TTS brand pronunciation, highlight active spoken words in captions, package clean interview deliverables, and extract 3D spatial-glass motion primitives from `video_1.mp4` (Skedul).
- **Files Created / Updated:**
  - `scripts/generate_audio.py`: added `TTS_PHONETIC_MAP` (`"Wylth"` → `"Wealth"`, `"cart"` → `"kart"` applied only to TTS input while keeping original text in `timeline.json` and captions)
  - `remotion-studio/src/components/AppleShots.tsx`: fixed `0:02` hook shrink-dip, zoomed `web-asset-06.png` / `web-asset-07.png` (`scale(1.18)`), added `#10B981` active-word caption highlighting
  - `SYSTEM-DESIGN.md`, `submission-package/`, `FINAL-SUBMIT/`
  - `.agents/skills/spatial-glass-motion/SKILL.md`, `.agents/skills/spatial-glass-motion/references/video-teardown.md`, `remotion-studio/src/spatial-glass/` (7 primitives)
  - `outputs/reel-spatial-glass-v2.md`, `outputs/reel-churn-aum-v3.md`, `outputs/qa-churn-aum-v3.md`
  - Rendered `outputs/wylth-reel.mp4` and `outputs/wylth-reel-3d.mp4`
- **Engineering Problem Solved:** Fixed phonetic mispronunciation of "Wylth" without corrupting on-screen branding; turned the Skedul 3D spatial-glass aesthetic into 7 reusable React primitives bound to `cueLocalFrame(beat, keyword, fallback)`.
- **Verified Output:** `outputs/wylth-reel.mp4` (`1080x1920`, `30fps`, `36.907s`) and `outputs/wylth-reel-3d.mp4` (`1080x1920`, `30fps`, `36.309s`).

### Phase 4 — Zero-Cost HyperFrames Style Cloning & 30fps Scaling Engine (Prompts 17–20)
- **Objective:** Build an autonomous, zero-cost HTML/CSS/GSAP **HyperFrames** pipeline trained on 3 reference reels (`Arrow`, `Skedul`, `Teaser`), then audit and eliminate render latency bottlenecks.
- **Files Created / Updated:**
  - Installed `hyperframes` (`0.10.29`), 9 HyperFrames skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, etc.), and `openai-whisper` (`20250625`)
  - Extracted contact sheets (`work/ref-frames/{arrow,skedul,teaser}/`) -> `references/master-style-sheet.md`
  - `.agents/skills/viral-reel-studio/SKILL.md` and `.agents/skills/viral-reel-scaler/SKILL.md` (mirrored to `.claude/skills/`)
  - Upgraded `scripts/generate_hyperframes_timings.py`, `scripts/build_hyperframes_reel.py`, and created `scripts/run_reel_pipeline.py`
  - Grounded + audited `outputs/reel-beat-big-firms.md` -> `outputs/qa-beat-big-firms.md`
  - Rendered `Export/wylth-ai-os-reel.mp4` (`60fps`) and `Export/wylth-beat-big-firms.mp4` (`30fps`)
- **Engineering Problem Solved:**
  1. Replaced sequential `asyncio.run()` TTS calls with concurrent `asyncio.gather()`, replaced multi-pass audio conversion with single-pass FFmpeg trim/fade/`loudnorm=I=-16`, and replaced 17 `ffprobe` SFX subprocess calls with Python `wave` duration parsing.
  2. Switched HyperFrames from `60fps` (`2,316` frames) to `30fps` (~`1,181` frames) with `--no-browser-gpu` (bypassing ~32.6s GPU calibration overhead) and parameterized 8 reusable safe-zone-locked GSAP layout templates.
  3. Caught and corrected an ungrounded "15 products" phrasing during Pass 1 QA on `outputs/reel-beat-big-firms.md` to match the verified 6 asset classes in `wiki/white-label-multi-asset.md`.
- **Verified Output:** `Export/wylth-ai-os-reel.mp4` (`38.60s`, `60fps`) and `Export/wylth-beat-big-firms.mp4` (`39.37s`, `30fps`, full pipeline runtime `154.19s` / `2.57 min`).

### Phase 5 — 3D J.A.R.V.I.S. Neural Brain & Dual-Mode RAG AI OS (Prompts 12–13, 15, 21–22)
- **Objective:** Build and deploy an interactive 3D Neural Second Brain website with embedded Reel Theater and live note-grounded RAG + arithmetic Q&A.
- **Files Created / Updated:**
  - `scripts/build_brain_site.py` -> `site/brain-data.json` + mirrored `site/assets/wylth-reel.mp4`, `site/assets/wylth-reel-3d.mp4`, `poster.jpg`, `poster-3d.jpg`
  - `site/index.html`, `site/css/jarvis-hud.css`, `site/js/neural-engine.js`, `site/js/hud-controller.js`
  - `site/api/ask.js` (Vercel serverless proxy)
- **Engineering Problem Solved:**
  1. Built a deterministic Markdown + `[[wikilink]]` compiler (`build_brain_site.py`) syncing all 42 Second Brain files and 255 edges into `site/brain-data.json`.
  2. Evolved `ASK SECOND BRAIN` from a client-side `[ KEY ]` modal (Prompt 21: Gemini 3.8 Flash `AIza...` / Groq `gsk_...` in `localStorage`) to a passwordless production architecture (Prompt 22: `/api/ask` Vercel serverless proxy backed by encrypted `GROQ_API_KEY` env var using `openai/gpt-oss-120b` → `qwen/qwen3.8-27b` → `openai/gpt-oss-20b`, backed by a Zero-Key Local RAG + arithmetic fallback for offline/static previews).
- **Verified Output:** Live, Playwright-verified production deployment at `https://wylth-ai-second-brain.vercel.app` (`42` neurons, `255` synapses, zero console errors).

---

## 3. Core Data Contracts & Schemas

### A. HyperFrames Word-Boundary Timing Contract (`work/timings.json`)
Generated by `scripts/generate_hyperframes_timings.py` and consumed by `scripts/build_hyperframes_reel.py` to generate `work/reel/index.html`:

```json
{
  "sourceScript": "outputs/reel-beat-big-firms.md",
  "titleHook": "Beat Big Wealth Firms Solo",
  "voice": "en-IN-PrabhatNeural",
  "rate": "+34%",
  "fps": 30,
  "totalDurationSec": 39.35,
  "totalSpeechSec": 37.448,
  "wordCount": 95,
  "sfxDurations": {
    "chime.wav": 0.35,
    "click.wav": 0.05,
    "hit.wav": 3.5,
    "music.wav": 44.404,
    "pop.wav": 0.12,
    "riser.wav": 2.0,
    "swish.wav": 0.22,
    "thud.wav": 0.28,
    "whoosh.wav": 0.45
  },
  "beats": [
    {
      "index": 0,
      "id": "beat_1",
      "layout": "hook_expand",
      "sfx": "pop.wav",
      "audioFile": "assets/audio/beat_1.mp3",
      "timeLabel": "0:00–0:03",
      "visual": "...",
      "spoken": "...",
      "onScreen": "...",
      "startSec": 0.0,
      "durationSec": 4.15,
      "audioDurationSec": 3.956,
      "words": [
        {
          "text": "How",
          "start": 0.087,
          "end": 0.246,
          "absStart": 0.087,
          "absEnd": 0.246
        }
      ],
      "captionChunks": [
        {
          "localStartSec": 0.087,
          "localEndSec": "...",
          "absStartSec": "...",
          "absEndSec": "...",
          "words": []
        }
      ]
    }
  ]
}
```

### B. Remotion Word-Boundary Frame Contract (`remotion-studio/src/data/timeline.json`)
Generated by `scripts/generate_audio.py` and consumed by `WylthReel.tsx`, `AppleShots.tsx`, and `remotion-studio/src/spatial-glass/` via `cueLocalFrame()`:

```json
{
  "titleHook": "5 Messy Tools -> 1 AI",
  "voice": "en-IN-PrabhatNeural",
  "rate": "+36%",
  "fps": 30,
  "totalFrames": 1107,
  "totalDurationSec": 36.9,
  "totalSpeechSec": 35.294,
  "beats": [
    {
      "index": 0,
      "id": "beat_1",
      "audioFile": "audio/beat_1.mp3",
      "timeLabel": "...",
      "spoken": "...",
      "onScreen": "...",
      "audioDurationSec": 3.892,
      "startFrame": 0,
      "durationInFrames": 123,
      "words": [
        {
          "text": "Mutual",
          "start": 0.087,
          "end": 0.464,
          "localStartFrame": 3,
          "localEndFrame": 14
        }
      ]
    }
  ]
}
```
- **Phonetic Decoupling:** Both timing generators apply `TTS_PHONETIC_MAP` (`"Wylth"` → `"Wealth"` preserving `wylth.com`; `"cart"` → `"kart"`) strictly to the text sent to `edge-tts`, while keeping original tokens in `words[]` and `captionChunks[]`.
- **Tokenization & Caption Safety:** Formatted tokens (`12,000+`, `~₹10,000`, `0–100`, `wylth.com`) stay intact; caption chunks never span across sentence punctuation (`.`, `?`, `!`).

### C. 3D Neural Brain Graph Contract (`site/brain-data.json`)
Generated by `scripts/build_brain_site.py` (currently `292,619 B`) and consumed by `site/js/neural-engine.js` and `site/js/hud-controller.js`:

```json
{
  "brand": "...",
  "clusters": { "control": {}, "wiki": {}, "context": {}, "references": {}, "skills": {}, "outputs": {} },
  "counts": { "control": 4, "wiki": 5, "context": 3, "references": 1, "skills": 16, "outputs": 13 },
  "fourCs": {
    "Context": "100%",
    "Connections (Wiki)": "20 Links / 5 Pages",
    "Capabilities (Skills)": "16 Active",
    "Cadence (QA & Ship)": "PASS"
  },
  "videos": [ "... (V1 & V3 MP4 + poster metadata) ..." ],
  "nodes": [
    {
      "id": "...",
      "title": "...",
      "cluster": "wiki",
      "clusterLabel": "...",
      "summary": "...",
      "wordCount": 0,
      "content": "... (full raw Markdown) ..."
    }
  ],
  "links": [
    { "source": "...", "target": "...", "kind": "wikilink | reference" }
  ]
}
```
- **Verified Graph Totals:** `42` neuron nodes (`control`: 4, `wiki`: 5, `context`: 3, `references`: 1, `skills`: 16, `outputs`: 13) connected by `255` directed synaptic links.

---

## 4. Step-by-Step Operational Workflows (SOPs)

### Workflow A — Producing a New Grounded Reel
1. **Load Grounding Truth:** Read `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, and the target `wiki/*.md` pages (honoring all `Do not claim` exclusions).
2. **Generate 3 Aligned Hooks:** Follow `.agents/skills/kallaway-hooks/SKILL.md` (`references/kallaway-3-hooks-framework.md`) to lock Single Subject, Single Question, Visual Hook, Spoken Hook (≤12 words), and Title Text Hook (≤6 words, Beat 1 only).
3. **Draft Timestamped Storyboard:** Follow `.agents/skills/wylth-reel-script/SKILL.md` to write an 85–110 word, 30–45s table with `Layout` (`hook_expand`, `kinetic_wipe`, `multi_shelf`, `slot_cart`, `churn_deck`, `counter_app`, `obsidian_price`, `cta_search`) and `SFX` tags into `outputs/<slug>.md`.
4. **Run Mandatory QA Gate:** Execute `.agents/skills/reel-qa-audit/SKILL.md` to verify word count, active voice, 5th-grade reading level, zero buzzwords, zero ungrounded claims, and 3-hook alignment (`outputs/qa-<slug>.md`). Do not render until every check passes.
5. **Execute Single-Command Render Pipeline:** Run:
   ```powershell
   .\.venv\Scripts\python.exe scripts\run_reel_pipeline.py --script outputs/<slug>.md --out Export/<reel-name>.mp4
   ```
   *(On Windows, pass `BypassSandbox: true` for `hyperframes` CLI calls to avoid `EPERM` on `AppData\Local\hyperframes\warm\token`; do not re-extract `references/*.mp4` when `references/master-style-sheet.md` already exists.)*
6. **Verify & Inspect:**
   - Check automated `npx.cmd hyperframes lint`, `npx.cmd hyperframes snapshot --no-browser-gpu --frames 8` (inspect `.hyperframes/artifacts/snapshots/` PNGs for safe-zone `top >= 220px`, `bottom >= 260px`, zero overlaps), and `ffprobe` (`1080x1920`, `30fps`, AAC audio, 30–45s runtime).

### Workflow B — Updating & Deploying the 3D Second Brain (`site/`)
1. **Edit Knowledge or Skills:** Update Markdown files in `context/`, `wiki/`, `references/`, `.agents/skills/`, `outputs/`, or `prompts/prompt-log.md`.
2. **Recompile Neural Graph:** Run `.\.venv\Scripts\python.exe scripts\build_brain_site.py` to regenerate `site/brain-data.json` (nodes, `[[wikilink]]` edges, Four Cs metrics) and copy updated `.mp4` assets into `site/assets/`.
3. **Verify Locally:** Serve `site/` over local HTTP and run headless Playwright checks confirming HTTP 200, zero console errors, WebGL canvas (`42` neurons / `255` synapses), Node Inspector drawer Markdown rendering, Reel Theater video playback, and `ASK SECOND BRAIN` RAG retrieval + arithmetic response.
4. **Deploy to Production:** Push to GitHub (`0xbeastano/wylth-second-brain`) or deploy via Vercel (`npx vercel --prod site --yes`) keeping `GROQ_API_KEY` encrypted server-side in Vercel environment variables for `/api/ask`.

### Workflow C — The Bike Method Continuous Improvement Loop
1. **Capture Critique:** Whenever Pranit identifies a flaw (visual overlap, generic B-roll, mispronunciation, ungrounded claim, slow render bottleneck), pause before patching only the final file.
2. **Codify Root Fix in Skill / Script:**
   - Prompt/script defect → update `.agents/skills/wylth-reel-script/SKILL.md` or `.agents/skills/reel-qa-audit/SKILL.md`.
   - Visual/sync defect → update `.agents/skills/{saas-explainer-video,spatial-glass-motion,viral-reel-scaler}/SKILL.md` AND the shared script (`generate_hyperframes_timings.py`, `build_hyperframes_reel.py`, or `AppleShots.tsx`).
3. **Mirror & Log:** Keep `AGENTS.md == CLAUDE.md` and `.agents/skills/ == .claude/skills/` identical, and append the iteration to `prompts/prompt-log.md` so the failure never recurs.

---

## 5. Verified Deliverables & Health Matrix

### A. Video Deliverables (`ffprobe` Verified)
| File | Engine | Resolution | FPS | Duration | Audio Stream | Size (Bytes) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Export/wylth-beat-big-firms.mp4` | HyperFrames (`0.10.29`) | `1080x1920` | `30/1` | `39.366667s` | `aac`, `48000 Hz`, `2ch` | `9,304,670` | PASS (Primary 30fps Pipeline) |
| `Export/wylth-ai-os-reel.mp4` | HyperFrames (`0.10.29`) | `1080x1920` | `60/1` | `38.600000s` | `aac`, `48000 Hz`, `2ch` | `12,792,068` | PASS (Reference 60fps Clone) |
| `outputs/wylth-reel.mp4` | Remotion (`4.0.549`) | `1080x1920` | `30/1` | `36.907000s` | `aac`, `48000 Hz`, `2ch` | `11,738,333` | PASS (V1 Apple-Style Reel) |
| `outputs/wylth-reel-3d.mp4` | Remotion (`4.0.549`) | `1080x1920` | `30/1` | `36.309000s` | `aac`, `48000 Hz`, `2ch` | `10,233,100` | PASS (V3 Spatial-Glass 3D Reel) |
| `outputs/saas-style-proof.mp4` | Remotion (`4.0.549`) | `1080x1920` | `30/1` | `12.000000s` | None (silent proof) | `1,708,602` | PASS (Style Benchmark Proof) |

### B. Control Plane, Toolchain & `site/` Integrity Checks
| Component / Artifact | Verified State / Metric | Details |
| :--- | :--- | :--- |
| `AGENTS.md` ↔ `CLAUDE.md` | **PASS (SHA-256 Match)** | `3C434B6EB3103AF81D5ABFCD123DD964040C1096A1932F93DCD2C12383F36721` |
| Active Skills Registry | **16 Skills Active** | `.agents/skills/` mirrored to `.claude/skills/` |
| Toolchain Versions | **All Verified** | Node `v24.19.0`, Python `3.12.10` (`.venv`), `hyperframes` `0.10.29`, `remotion` `4.0.549` (`react` `19.3.1`), `ffmpeg`/`ffprobe` `9.0.2-full_build-www.gyan.dev`, `openai-whisper` `20250625`, `edge-tts` `7.4.2`, `playwright` `1.65.3` |
| `site/brain-data.json` | **PASS (`292,619 B`)** | `42` neurons (`4` control, `5` wiki, `3` context, `1` ref, `16` skills, `13` outputs), `255` links |
| `site/` Web App Assets | **PASS (All Present)** | `index.html` (`8,925 B`), `api/ask.js` (`4,124 B`), `css/jarvis-hud.css` (`19,045 B`), `js/hud-controller.js` (`41,801 B`), `js/neural-engine.js` (`43,593 B`), `assets/wylth-reel.mp4` (`11,738,333 B`), `assets/wylth-reel-3d.mp4` (`10,233,100 B`), `assets/poster.jpg` (`116,482 B`), `assets/poster-3d.jpg` (`122,454 B`) |
| Production Deployment | **READY / LIVE** | `https://wylth-ai-second-brain.vercel.app` (`dpl_3GcdcS1KbhxvsvCTbq8ZMEitkzDE`, GitHub `0xbeastano/wylth-second-brain` commit `b5830b5`) |

---

## 6. Next-Phase Architectural Roadmap (Post-Interview Automation)

To unify the system into a single **1-Input Topic → Autonomous Ship** pipeline:

1. **Unified Topic-to-Storyboard Orchestrator (`scripts/auto_produce_reel.py`):**
   - Accept `--topic "<string>"`, load `context/*` + relevant `wiki/*` via keyword/tag retrieval, generate 3 `kallaway-hooks` candidates, score them against `references/kallaway-3-hooks-framework.md`, draft `outputs/<slug>.md`, and run a deterministic Python/LLM `reel-qa-audit` check (word count, banned buzzword regex, `Do not claim` rule assertions, and 1:1 Hook alignment) before triggering `run_reel_pipeline.py`.
2. **Closed-Loop Auto-Sync to 3D Brain (`--sync-brain` flag):**
   - Automatically append new `outputs/<slug>.md`, `outputs/qa-<slug>.md`, and rendered `Export/<slug>.mp4` into `scripts/build_brain_site.py`, regenerate `site/brain-data.json`, and run a Playwright smoke test before pushing to Vercel.
3. **Engine Consolidation (HyperFrames Primary, Remotion Specialized):**
   - Standardize recurring 30fps production reels on `scripts/run_reel_pipeline.py` (8 GSAP safe-zone templates, `2.57 min` total turnaround) while reserving `remotion-studio/src/spatial-glass/` strictly for custom 3D React/Nano-3D hero showcase deliverables.
4. **Automated Performance Telemetry & Hook A/B Registry:**
   - Extend `wiki/` + `prompts/prompt-log.md` with post-publish Reel retention/hook CTR metrics (3-second hold rate, completion rate) so future hook generation automatically weights winning Kallaway visual/spoken patterns.
