---
name: wylth-reel-script
description: Writes a 30-45 second Wylth reel storyboard (85-110 spoken words) in a timestamped table (Time | Visual / B-Roll | Spoken Line | On-Screen Text) grounded strictly in wiki/ and context/.
---

# Wylth Reel Script Skill

Use this skill to turn an approved hook (or topic) into a production-ready 30–45 second Instagram Reel / YouTube Short storyboard for Wylth (by A3 Tech).

## Required Inputs to Load First
1. Read `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, and `context/voice-and-style.md`.
2. Read the target `wiki/*.md` page(s) and check both **`Script-safe claims`** and **`Do not claim`**.
3. If no hook was chosen yet, run `.agents/skills/kallaway-hooks/SKILL.md` first or select the strongest aligned hook.

## Hard Constraints
- **Dynamic Beat Count & Non-Repetitive Archetypes (6–9 Beats):** Vary structure across reels using the 5 archetypes (`Contrarian / Myth-Buster` 7 beats, `Pain-to-Relief Story` 8 beats, `Speed & Consolidation Demo` 6 beats, `Financial Math & ROI Breakdown` 9 beats, or `Auto-Rotate`). Never repeat the same layout tag twice in a row.
- **7 Supported Editing Templates & Semantic Beat Routing (`start.py` / `build_hyperframes_reel.py`):** Tailor visual cues to `T1 // apple_studio`, `T2 // obsidian_jarvis`, `T3 // spatial_glass_3d`, `T4 // kinetic_flash`, `T5 // hybrid_broll`, `T6 // auto_remix`, or `T7 // editorial_slab`, and route every `Layout` tag (`hook_expand`, `aum_leak_hook`, `cursor_zoom`, `construction_grid`, `laser_scan`, `split_compare`, `compounding_dual`, `versus_depth`, `multi_shelf`, `slot_cart`, `churn_deck`, `pitch_whatsapp`, `odometer_ring`, `bento_kpi`, `kinetic_slam`, `counter_app`, `whitelabel_brand`, `obsidian_price`, `stamp_slam`, `cta_search`) strictly from the beat's **spoken keywords**—never blindly by beat index (e.g., AUM drain -> `aum_leak_hook`, churn score -> `laser_scan`, LAMF/compounding -> `compounding_dual`, pitch decks + WhatsApp -> `pitch_whatsapp`, BSE/NSE/MFU cart -> `slot_cart`, flat ₹10,000 pricing -> `obsidian_price`, white-label brand -> `whitelabel_brand`).
- **Bike Method Safe-Zone, Sync & Legibility Guards:** Enforce `Obsidian Private Wealth` single-polarity dark tokens (`#0B0E14` / `#131822` / `#1A2130` / `#C8A96A` gold, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono` `tabular-nums`, zero white-card flashes or chartreuse `#D9F93B` on dark reels); keep `.safe-stage` at `top: 288px` (`width: 920px`) with foreground cards ending cleanly above captions (`bottom: 520px; left: 80px; right: 130px`, `opacity: 1` locked for full chunk); never spoil pricing or later features inside Beat 2 (`BEFORE VS. AFTER`); match Beat On-Screen headlines 1:1 with the beat's feature; pre-draw S1 hook curve `30% -> 100%` at `f0` without corner-handle wireframes; clamp `lenisScrollWalkthrough` (`<= 80px` on S3/S7 lists); keep `rbDecryptedText <= 0.35s` and Three.js `opacity <= 0.12–0.14`; center S6 positioning text `@y780px` before sliding `-360px`; trigger final CTA early (`~f900`) with `>= +0.60s` hold buffer.
- **Total Duration:** **30–45 seconds**.
- **Spoken Word Count:** Strictly **85–110 spoken words** total across all rows in the `Spoken Line` column (including hook and CTA). Count carefully and report the exact word count.
- **5th-Grade Reading Level & Active Voice:** Short, punchy spoken lines. Easy to say in one breath. Concrete numbers over vague adjectives.
- **Zero Corporate Buzzwords:** Strictly avoid banned buzzwords (*synergy, leverage, seamless, holistic, empower, revolutionize, cutting-edge, game-changer, next-gen, ecosystem, robust, unlock*).
- **Strict Grounding:** Every product claim must match `wiki/` and `context/`. Never violate any `Do not claim` rule. Never promise guaranteed returns, guaranteed retention, or zero churn.
- **Title Text vs. Captions & 1:1 Hook Match:** Keep dedicated Title Text in the opening 0–3s hook row separate from spoken captions, and **require the Title Text Hook to match the Spoken Hook phrasing 1:1**.
- **Visual Standard (Strict No-Generated-Images / Live Graphs Only):** Ban AI-generated images (`nano-3d/*.png`), stock photos, and generic B-roll. Every scene must use live SVG/GSAP/Anime.js/Three.js charts, comparison bars, churn telemetry gauges, and exchange circuit flows (`animCompoundingGraph`, `animFeeBarChart`, `animChurnGauge`, `animOrderFlowGraph`, `animMultiAssetMatrix`, `animSchemeCounterRing`), reserving `wylth-assets/*.png` strictly for beats explicitly showcasing that exact screen.
- **CTA:** Close with Wylth's verified CTA: `"Book a demo at wylth.com"` (and optionally reinforce ~₹10,000/yr flat pricing or `"The platform is ours. The clients are yours."` where it fits naturally).
- **Mandatory Next Step:** Never declare a script final until you run `.agents/skills/reel-qa-audit/SKILL.md` on it.

## Output Format

1. **Script Header:**
   - Topic & Source Wiki Page(s): `[wiki/...]`
   - Single Subject & Single Question
   - Target Duration: `[30–45s]`
   - Exact Spoken Word Count: `[X words]` (must be 85–110)

2. **Timestamped Storyboard Table:**

| Time | Visual / B-Roll | Spoken Line | On-Screen Text |
| :--- | :--- | :--- | :--- |
| 0:00–0:03 | [Split-screen before/after comparison over negative-space canvas + bottom-framed creator] | [Spoken hook ≤12 words] | **TITLE:** [Matches Spoken Hook 1:1, ≤6 words, separate from captions] |
| 0:03–0:10 | [Split-screen pain vs. Wylth workflow UI] | [Agitate pain with concrete detail] | [Short visual cue / stat] |
| 0:10–0:25 | [Wylth UI proof / two-line comparison chart] | [Show how Wylth solves it using wiki-safe claims] | [Feature / concrete number] |
| 0:25–0:35 | [Payoff split-screen / pricing or ownership contrast] | [Outcome + ~₹10,000/yr flat or client ownership] | [Key takeaway] |
| 0:35–0:40 | [Clean end-card / creator CTA] | "Book a demo at wylth.com." | `wylth.com` |

3. **Run `reel-qa-audit` immediately** after drafting before presenting the script as final.
