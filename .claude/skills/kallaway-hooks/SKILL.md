---
name: kallaway-hooks
description: Generates 3 aligned Kallaway-style hook options (Single Subject, Single Question, Visual Hook, Spoken Hook <=12 words, Title Text Hook <=6 words, and Alignment Check) for Wylth short-form video reels.
---

# Kallaway Hooks Generator Skill

Use this skill whenever Pranit asks for reel hooks, video openers, or starts planning a new Wylth short-form video.

## Required Inputs to Load First
1. Read `references/kallaway-3-hooks-framework.md`.
2. Read `context/mfd-avatar-pain-points.md` and `context/voice-and-style.md`.
3. Read the relevant `wiki/*.md` page(s) for the feature or topic.

## Hard Constraints
- **Active voice only.**
- **5th-grade reading level** for every Spoken Hook.
- **Zero corporate buzzwords** (no *leverage, seamless, holistic, empower, revolutionize, cutting-edge, game-changer, ecosystem, robust, unlock*).
- **Strict `wiki/` grounding:** Never invent features, metrics, or guarantees not present in `wiki/` or `context/`.
- **Spoken Hook length:** Maximum **12 words**.
- **Title Text Hook length:** Maximum **6 words** (dedicated on-screen headline, separate from captions).
- **Visual Hook:** Must use a **live data-driven SVG/GSAP/Anime.js/Three.js graph, gauge, or node-flow chart** (or negative-space canvas + stark UI contrast)—strictly **ZERO AI-generated images (`nano-3d`), stock photos, or generic talking-head framing**.
- **7-Step Kallaway Algorithm (`http://www.youtube.com/watch?v=onQoYdxWXdA`):** Automatically run all 7 steps (`1. Pick One Subject -> 2. Define Single Question -> 3. Hook Contrast Archetype -> 4. Spoken Hook <=12w -> 5. Title Text Hook <=6w -> 6. Live-Chart Visual Hook -> 7. 1:1 Alignment & 4-Question Playback Audit`) on any 1-input topic via `start.py --topic "..."` / `modules/reel_engine.py`.
- **3 distinct options:** Each option must test a different narrative angle aligned with the 5 Script Archetypes (`[1] Contrarian / Myth-Buster`, `[2] Pain-to-Relief Story`, `[3] Speed & Consolidation Demo`, `[4] Financial Math & ROI Breakdown`, `[5] Auto-Rotate Smart Variation`) while staying locked to one Single Subject and one Single Question—never repeat the exact same opening phrasing across consecutive reels.

## Output Format

For the requested topic, output **3 aligned hook options** using this exact template for each option:

### Hook Option [1 / 2 / 3]: [Angle Name]
- **Single Subject:** [Exact 1-subject focus grounded in `wiki/`]
- **Single Question:** [The 1 open question sparked in the viewer's mind by second 3]
- **Visual Hook (0–3s):** [Exact frame-1 staging: bottom-framed creator + negative-space canvas OR stark UI contrast]
- **Spoken Hook (≤12 words):** "[Exact spoken line]" *(Word count: X/12)*
- **Title Text Hook (≤6 words, separate from captions):** `[Exact on-screen title text]` *(Word count: X/6)*
- **Alignment Check:** [1–2 sentences verifying Visual + Spoken + Title Text all point to the same Single Subject & Single Question, plus a quick pass on Kallaway's 4-question playback audit]
