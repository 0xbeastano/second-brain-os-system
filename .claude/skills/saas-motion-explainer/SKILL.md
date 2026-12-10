---
name: saas-motion-explainer
description: Builds premium SaaS-style motion graphics explainers and Remotion compositions modeled on top SaaS/Apple product videos (borderless UI mockups, soft radial mesh backdrops with strategic dark contrast flips, slot-wheel typography, typing prompt pills, cursor tap ripples, orbital node hubs, and smooth camera zoom-ins).
---

# SaaS Motion Explainer Skill

Synthesized from the 8 reference benchmarks in `motion-skill-ref-vid/` (see `references/ref-video-teardown.md`). Use this skill whenever creating a modern SaaS product explainer, UI walkthrough reel, or launch video for **Wylth**.

---

## Visual & Motion Grammar

### 1. Palette & Surface Alternation (Bright Studio + Strategic Obsidian Flips)
- **Primary Light Canvas:** Pearl white (`#F8FAFC` / `#F5F5F7`) layered with slow-drifting soft radial gradient washes (sky cobalt `#3B82F6`, indigo `#6366F1`, lavender `#8B5CF6`, or coral accent `#FB7185` at `10%–22%` opacity).
- **Primary Ink:** Deep slate-black (`#0F172A` / `#1D1D1F`) for razor-sharp contrast; muted slate (`#64748B`) for secondary labels; emerald (`#10B981`) and cobalt (`#2563EB` / `#0A84FF`) for active product states.
- **Strategic Dark Contrast Beats:** Flip 1–2 middle beats to deep obsidian (`#07090E` with soft royal-blue/emerald radial halo) to emphasize AI speed, search/prompt typing, or big numbers, then resolve back to a luminous light/mesh CTA end-card.

### 2. Borderless UI Mockups & Depth (Zero Neon Outlines)
- Build UI mockups as **borderless white or frosted-glass cards** (`#FFFFFF`, `1px solid rgba(15, 23, 42, 0.07)` hairline, soft ambient elevation `0 28px 70px rgba(15, 23, 42, 0.12)`, `borderRadius: 24–32px`).
- Never use thick glowing colored borders around every container.
- Lift key sub-cards off the tilted UI surface in Z-depth (`scale` + `translateY` + subtle `rotateX`/`rotateY` perspective) while the camera zooms smoothly toward the focal metric or button.

### 3. Typography & Kinetic Devices
- **Font & Tracking:** Clean geometric sans (`Inter`, `SF Pro Display`, `Segoe UI`), `fontWeight: 700–800`, tight tracking (`-0.03em`), `lineHeight: 1.06`. Keep headlines to **1–4 words** with generous whitespace.
- **Blur-Fade Entrance (No Cartoon Bounces):** Animate `opacity` + `translateY` + `filter: blur(10px -> 0px)` using clamped cubic-bezier (`Easing.bezier(0.16, 1, 0.3, 1)`) or critically-damped `spring({ damping: 20, stiffness: 150, mass: 0.9 })`.
- **Signature SaaS Story Devices:**
  1. **Vertical Slot-Wheel:** Static lead word + scrolling vertical list of 3–4 capabilities (`Orders / Research / Churn AI / Branded App`) with soft top/bottom opacity fade.
  2. **Orbital Hub Collapse:** 4–6 clean white tool pills connected by animated SVG bezier lines (`strokeDashoffset`) converging into one central Wylth hub.
  3. **Camera Zoom-In Into UI:** Angled full dashboard card -> smooth zoom straight onto the active widget (e.g. `88/100 High Risk` row or `LTCG/STCG` preview) + pointer cursor click + ripple.
  4. **Live Typing Prompt / Search Pill:** Frosted glass bar typing a natural-language query or unified cart action with a blinking caret.
  5. **Gradient CTA Pill + Cursor Click:** High-contrast rounded pill (`Book a demo at wylth.com`) clicked by an animated pointer cursor with concentric ripple rings.

### 4. Pacing & Audio Synchronization
- **Shot Holds:** Give each visual concept **1.8–3.5 seconds** so viewers can read and absorb the UI transformation cleanly.
- **Micro-Events (`1.2–1.9/sec`):** Pair every UI pop, cursor click, SVG connector draw, and transition with subtle tactile SFX (`click`, `pop`, `swish`, `whoosh`) and upbeat rhythmic pulse under clear voiceover (or clean silent visual pacing for style-proofs).

### 5. Mandatory Verification Loop
1. Render sample frames across every beat (`--frames=...` or `fps=1/2` contact sheet).
2. Visually inspect with `read_file` for whitespace balance, zero text overlap, crisp UI hierarchy, and readable phone-scale legibility.
3. Fix any layout/timing flaw and re-render before finalizing.
