# Wylth Content & Motion Engine — System Design (`SYSTEM-DESIGN.md`)

A 4-layer, zero-hallucination AI Second Brain and programmatic video rendering pipeline built for **Wylth (by A3 Tech)** using **Nate Herk's Four Cs**, **Andrej Karpathy's LLM Wiki**, **Kallaway's 3-Hook Framework**, and **Remotion**.

---

## 1. Architecture Overview (4 Decoupled Layers)

```text
Layer 1: Control Plane          (AGENTS.md / CLAUDE.md)
   │  Standing rules, active-voice/5th-grade voice, banned buzzwords, Bike Method, Routing Map
   ▼
Layer 2: Grounded Knowledge     (context/ + wiki/ + references/)
   │  Evergreen product truth, [[wikilinks]], Script-safe claims, Do-not-claim guardrails
   ▼
Layer 3: Single-Job Skills      (.agents/skills/ + .claude/skills/)
   │  kallaway-hooks ─▶ wylth-reel-script ─▶ reel-qa-audit (PASS Gate) ─▶ wylth-asset-harvester
   ▼
Layer 4: Audio-Locked Video     (scripts/generate_audio.py ─▶ timeline.json ─▶ Remotion)
      Per-beat MP3s + TTS_PHONETIC_MAP ─▶ WordBoundary cues ─▶ <Sequence> + cueLocalFrame() ─▶ MP4
```

---

## 2. Why Each Layer Exists

### Layer 1 — Control Plane (`AGENTS.md` & byte-identical `CLAUDE.md`)
- Enforces startup behavior regardless of which AI coding runtime reads the repo.
- Prevents scope creep and tone drift: active voice only, 5th-grade spoken reading level, `0` corporate buzzwords, mandatory `reel-qa-audit` gate, and **The Bike Method** (every human critique permanently updates the corresponding `SKILL.md` so errors never recur).

### Layer 2 — Grounded Knowledge (`context/` + `wiki/` + `references/`)
- **`context/`:** Static positioning (`about-wylth.md`: ~₹10,000/yr flat pricing not AUM-linked, *"The platform is ours. The clients are yours."*, CTA `"Book a demo at wylth.com"`), avatar pain points (`mfd-avatar-pain-points.md`), and spoken voice rules (`voice-and-style.md`).
- **`wiki/`:** Interconnected `[[wikilinks]]` (`index`, `place-order-2`, `client-churn-predictor`, `research-360`, `white-label-multi-asset`). Every page splits verified **`Script-safe claims`** from explicit **`Do not claim`** guardrails (blocking fake execution speeds, unverified churn accuracy %, or invented rupee figures inside UI mockups).
- **`references/`:** Codifies `kallaway-3-hooks-framework.md` (Visual + Spoken + Title Text 3-hook alignment, Single Subject & Single Question, Visual Stop Power).

### Layer 3 — Single-Job Composable Skills (`.agents/skills/` & `.claude/skills/`)
- **Copywriting & Audit Chain:** `kallaway-hooks` (3 hook angles) → `wylth-reel-script` (85–110 word timestamped storyboard, no generic B-roll) → `reel-qa-audit` (strict 6-gate Pass/Fail report verifying every claim line-by-line).
- **Asset & Motion Chain:**
  - `wylth-asset-harvester` (`scripts/harvest_wylth_assets.py`): Headless Chromium Playwright (`2x` scale) dismissing overlays to capture official `wylth-logo-alpha.png` and real product screenshots (`web-asset-01..25`) from `https://www.wylth.com`—eliminating hallucinated AI-generated UI images and empty mockup shells.
  - `saas-explainer-video` + `apple-motion`: Enforces studio-white (`#FFFFFF`) & obsidian (`#090D16`) keynote contrast, `EASE_SAAS_OUT` (`cubic-bezier(0.16, 1, 0.3, 1)`) / `APPLE_SPRING` (`damping: 15.35, stiffness: 115`), borderless floating phone frames, and zero stacked bordered boxes or dark grids.

### Layer 4 — Frame-Locked Audio & Remotion Rendering (`scripts/` + `remotion-studio/`)
Solving two fatal programmatic-video failure modes:
1. **Per-Beat MP3 Synthesis (`scripts/generate_audio.py`):** Instead of stitching one long audio file with guessed scene cuts, each storyboard beat is synthesized independently via `edge-tts` (`en-IN-PrabhatNeural`), cleaned of trailing silence (`lastWordEnd + 0.12s`), and measured cleanly (`durationInFrames = ceil((durSec + 0.18) * 30)`).
2. **Phonetic TTS Mapping (`TTS_PHONETIC_MAP`):** Pronunciation overrides (`"Wylth"` → `"Wealth"`, `"cart"` → `"kart"`) apply **only** to the TTS input string; `align_tokens_to_source()` maps spoken `WordBoundary` frames back onto exact brand tokens (`Wylth`, `cart`, `12,000+`, `~₹10,000`, `wylth.com`) in `remotion-studio/src/data/timeline.json`.
3. **Sentence-Safe Captions (`build_sentence_caption_chunks`):** Caption pills never cross `.` / `?` / `!` / `—` boundaries, highlighting the active word (`frame >= localStartFrame && frame <= localEndFrame`) in `#10B981`.
4. **Zero-Drift Remotion Rendering (`WylthReel.tsx` + `AppleShots.tsx`):** Every beat renders inside its own `<Sequence from={beat.startFrame} durationInFrames={beat.durationInFrames}>` pairing its isolated `beat_N.mp3` with `cueLocalFrame(beat, "keyword", fallback)` triggers—locking collapses, line strikes, slot-machine swaps, LAMF toggles, and typing CTAs directly to spoken syllables.

---

## 3. Verification Loop (Production Gate)
1. **Script Gate:** `outputs/reel-final.md` must achieve `PASS` across all 6 `reel-qa-audit` checks (`outputs/qa-final.md`).
2. **Compile Gate:** `npx.cmd tsc --noEmit` passes with zero errors (`strict: true`, `noUnusedLocals: true`).
3. **Render & Visual Inspection Gate:** Render `outputs/wylth-reel.mp4` (`1080x1920`, `30fps`, H.264 + AAC + `-16 LUFS` ambient bed ducked `-12 dB`), extract mid-beat keyframes into `build/frames/`, and visually inspect every frame before shipping.
