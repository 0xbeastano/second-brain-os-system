---
description: Launch Wylth AI OS operations with per-video dynamic Script Archetype & Editing Template selection (start.py).
---

# `/start` — Dynamic Topic-to-Reel & AI OS Launcher

1. Verify `brain.config.json` exists (if missing, `start.py` falls back cleanly to `brain.config.example.json`, or run `/setup` / `python setup.py`).
2. When `[1] Viral Reel Generator` runs (`python start.py --topic "<topic>"` or interactive `python start.py`):
   - **Strict 1-Input Kallaway 7-Step Pipeline (`http://www.youtube.com/watch?v=onQoYdxWXdA`):** With `--topic` alone (or after selecting archetype & template), automatically runs `wiki/` & `context/` retrieval -> Kallaway's 7-step hook algorithm (`Single Subject`, `Single Question`, `Contrast Archetype`, `Spoken Hook <=12w`, `Title Text Hook <=6w`, `Live-Chart Visual Hook`, `1:1 Alignment & 4-Question Playback Audit`) -> **6-check deterministic QA gate** (strictly banning `nano-3d` and AI-generated images).
   - **Prompt 1 — Topic Input:** `"Enter the Reel topic or product angle:"`
   - **Prompt 2 — Dynamic Script Archetype Selector (`--angle 1..5`):**
     1. `Contrarian / Myth-Buster` (7 beats)
     2. `Pain-to-Relief Story` (8 beats)
     3. `Speed & Consolidation Demo` (6 beats)
     4. `Financial Math & ROI Breakdown` (9 beats)
     5. `Auto-Rotate (Smart Variation)` — picks a different archetype than the last entry in `prompts/prompt-log.md`
   - **Prompt 3 — Per-Video Editing Template Selector (`--template 1..9`):**
     1. `T1 // Apple Keynote Studio` (`apple_studio`)
     2. `T2 // Obsidian Private Wealth (S1 Recommended)` (`obsidian_jarvis`)
     3. `T3 // Spatial Glass 3D (Skedul Style)` (`spatial_glass_3d`)
     4. `T4 // Kinetic Typography & Cobalt Flash` (`kinetic_flash`)
     5. `T5 // Hybrid B-Roll + Motion Overlay` (`hybrid_broll`)
     6. `T6 // Dynamic Auto-Remix` (`auto_remix` — avoids repeating previous template & layout sequence)
     7. `T7 // Editorial 3D Tactile` (`editorial_slab` — `#F2EFE7` cream canvas, extruded 3D `slab()` cards, `*word*` skewed highlighter marker sweeps, chrome SVG floaters + grain, `versus_depth`, `odometer_ring`, `stamp_slam`)
     8. `T8 // Ivory Advisory (S2 Light Clean)` (`ivory_advisory` — `#F7F6F2` warm ivory, `32px` grid, `#0F4C81` CTA, `DM Sans` + `IBM Plex Mono`)
     9. `T9 // Sovereign Pulse (S3 Modern Fintech)` (`sovereign_pulse` — `#132238->#0A1118` radial, `#8B5CF6` AI violet, `#F97316` CTA, `Space Grotesk`)
3. Dry-run preview example:
   ```powershell
   python start.py --dry-run --topic "<topic>" --angle 2 --template 2
   ```
4. Live render executes grounded Wiki retrieval -> dynamic storyboard (`outputs/reel-<slug>-<template>.md`) -> 5-check QA gate (`outputs/qa-<slug>-<template>.md`) -> concurrent Edge-TTS `WordBoundary` lock -> `30fps` multi-template HyperFrames render -> `site/brain-data.json` sync.
