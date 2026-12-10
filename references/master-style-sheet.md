# Master Style Sheet — SaaS Motion Grammar

Synthesized via `ffmpeg` (`fps=2` contact sheets + scene-cut detection) and `whisper` (`--word_timestamps True`) in `work/ref-frames/` across all 3 reference videos in `references/`:

| Video (`references/`) | Duration | Resolution / FPS | Spoken Words / Cadence | Major Cuts / Avg Beat | Hook Window & Mechanism | Contact Sheet & Whisper JSON |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Motion Graphics SaaS Product Launch Video _ Arrow.mp4`** | `67.78s` | `1280x720` @ `25fps` | `127` words (`1.87 wps` overall, `1.92 wps` active) | `6` macro acts (`11.3s/act`); internal UI micro-beats every `1.5–3.0s` | `0.0s–1.52s` (`"Welcome to Arrow."`) — wireframe logo draw + pointer click -> globe KPI odometer (`9,984 -> 10,000`) | `work/ref-frames/arrow/contact-sheet.jpg`, `whisper.json` |
| **`SaaS Explainer Video for AI Startup _ Skedul Motion Graphics.mp4`** | `31.86s` | `1280x720` @ `30fps` | `61` words (`1.91 wps` overall, `2.10 wps` active) | `9` cuts (`3.54s/beat`) | `0.0s–4.34s` (`"What if your goals turned into a clear plan every day?"`) — giant tight-tracked cobalt sweep + instant borderless UI cursor zoom | `work/ref-frames/skedul/contact-sheet.jpg`, `whisper.json` |
| **`SaaS Promo Video _ High-Impact Product Teaser.mp4`** | `26.08s` | `1280x720` @ `25fps` | `1` word (`"Hey!"` at `15.12s`, `0.04 wps`; music-driven kinetic typography) | `10` cuts (`2.61s/beat`) | `0.0s–2.5s` (`Ready -> to launch something -> big?`) — blur-snap type onto cobalt-to-coral gradient mesh | `work/ref-frames/teaser/contact-sheet.jpg`, `whisper.json` |

---

## 1. Typography & Safe-Zone Margins (`1080x1920`)

- **Font Pairing (Bundled / Zero-Fail in HyperFrames):**
  - **Display & UI Sans:** `Inter` (`700`, `800`, `900`, tight display tracking `letter-spacing: -0.04em`, `line-height: 1.04–1.12`).
  - **Mono / Telemetry Labels:** `JetBrains Mono` (`20px–28px`, uppercase, `letter-spacing: 0.10em–0.12em`).
- **Headline & Metric Scale (`1080x1920`):**
  - **Hero Hook / Kinetic Headline:** `64px–88px` (`Inter` `800–900`, `-0.04em` tracking, 1–5 short words).
  - **Giant Counters & Numbers (`12,000+`, `87/100`, `~₹10,000`):** `76px–118px`, `font-variant-numeric: tabular-nums`, `900` weight.
  - **UI Card Title / Subcopy:** `28px–38px` (never tiny sub-`22px` dashboard copy on mobile portrait).
  - **Active Highlight Treatment:** Accent gradient sweep (`linear-gradient(90deg, #2563EB, #10B981)` via `background-clip: text`) or solid accent highlight (`#2563EB` on light, `#34D399` on dark) applied to the focal meaningful word only.
- **Strict Reels Safe-Zone Contract:**
  - Mandatory outer social margins: **`top >= 220px`** and **`bottom >= 260px`**, side clear margins **`>= 88px`** (`x: 90px..990px`, `900px` centered active stage).
  - Place foreground readable headlines, UI mockups, and active caption pills cleanly inside **`y: 250px..1560px`** (`y <= 1248px` when targeting strict universal TikTok/Shorts/Reels bottom clearance without overlap warnings), letting only full-bleed backgrounds and radial glows touch frame edges.

---

## 2. Color & Surface Architecture

- **Primary Studio Canvas (Daylight Mode — Skedul / Teaser):**
  - Clean `#FFFFFF` / `#F8FAFC` ground (`#0F172A` Slate-900 ink, `#64748B` muted ink).
  - Two drifting soft ambient radial washes:
    - Top-right royal cobalt: `radial-gradient(circle, rgba(59,130,246,0.30) 0%, rgba(96,165,250,0.08) 50%, rgba(255,255,255,0) 72%)` (`blur(42px)`)
    - Bottom-left emerald-cobalt: `radial-gradient(circle, rgba(16,185,129,0.18) 0%, rgba(59,130,246,0.10) 48%, rgba(255,255,255,0) 72%)` (`blur(42px)`)
- **High-Contrast Flip Frames (Polarity Pattern Interrupts):**
  - **Obsidian Pitch Canvas (`#000000` / `#050814`):** Crisp `#FFFFFF` ink anchored by a lower horizon cobalt glow (`rgba(37,99,235,0.52)`, `blur(48px)`), used for laser-scan state flips, orbital rings, or key pricing/promise reveals.
  - **Full-Bleed Gradient Interstitials:** `linear-gradient(135deg, #2563EB 0%, #60A5FA 100%)` (cobalt sweep) or `linear-gradient(135deg, #2563EB 0%, #EF4444 100%)` (high-energy promo wipe) held `1.0–1.5s` between white UI acts.
- **Semantic Accents:**
  - Action / Trust / Cursor: Cobalt `#2563EB` / `#3B82F6`
  - Growth / Safe / Active Spoken Word: Emerald `#10B981` / `#34D399`
  - Risk / Churn Alert / Legacy Friction: Crimson `#EF4444` / `#DC2626`

---

## 3. Motion & Camera Grammar

- **Exact Timing Curves:**
  - **Primary Spatial Arrival:** `cubic-bezier(0.16, 1, 0.3, 1)` (`power4.out` / `expo.out` in GSAP) over `0.40s–0.65s`.
  - **Camera Zoom / Color Flood / Pan:** `power2.inOut` over `0.55s–0.85s`.
  - **Crisp Accelerated Exit:** `power3.in` over `0.18s–0.28s` (`40–50%` shorter than entrance).
- **Mandatory 3-Property Entrances:**
  - Never animate opacity alone. Every scene headline, card, and floating widget must animate **opacity + translate3d(x/y/z) + scale** (optionally paired with `filter: blur(8px -> 0px)` or `rotateX/rotateY` perspective tilt) using deterministic `gsap.fromTo(...)` tweens on the HyperFrames timeline.
- **5 Signature Reference Devices (Mix Across Beats):**
  1. **Figma Construction Grid Snap (`Skedul`):** Dashed vertical/horizontal crosshairs + corner selection squares collapsing `1.8x -> 1.0x` onto the brand title/emblem.
  2. **Vertical Slot-Machine Roll (`Teaser`):** Anchored lead label + badge beside a masked vertical track cycling `3–4` options (`0.12s–0.18s` per step) with soft top/bottom opacity masks.
  3. **3D Perspective Tilted UI + Cursor Zoom (`Arrow` + `Skedul`):** Borderless floating window (`perspective(1400px) rotateX(8deg) rotateY(-6deg)`) while an animated pointer glides to a control, clicks (`scale 1 -> 0.92 -> 1` + ring ripple), and the camera smoothly pushes in (`scale 1.0 -> 1.18`).
  4. **Obsidian Laser Scan Flip (`Skedul`):** White UI card centered over `#000000` canvas while a glowing `#3B82F6` horizontal beam sweeps top-to-bottom (`0% -> 100%`), flipping badges/scores in real time.
  5. **Orbital Ring Collapse (`Arrow`):** Concentric dashed orbits snap disconnected app nodes into a central hub emblem.
- **Visual Rhythm:** Trigger a noticeable visual beat, camera scale push, or state flip every **`1.5–3.0s`**, anchored to `work/timings.json` word timestamps so speech and visuals hit in lockstep.

---

## 4. Caption Mechanics (`work/timings.json` Locked)

- **Chunking:** Maximum **`3–5 words`** per pill (`2–3` on fast hooks). Never split one pill across sentence punctuation (`.`, `?`, `!`, `—`).
- **Atomic Token Preservation:** Keep `12,000+`, `0–100`, `~₹10,000`, and `wylth.com` intact as single tokens.
- **Styling & Placement:** Single active group visible at a time inside `rgba(15, 23, 42, 0.92)` pill (`rgba(255, 255, 255, 0.14)` frosted on dark beats), highlighting only the currently spoken word in `#34D399` (`#10B981`), hard-killed (`opacity: 0; visibility: "hidden"`) cleanly at chunk end so stale captions never linger.

---

## 5. Audio & SFX Layering (`-16 LUFS` Target)

- **Voice Track (Clock Master):** Synthesize per-beat Indian-English narration (`edge-tts` `en-IN-PrabhatNeural`) or transcribe user voiceover (`whisper --word_timestamps True`), normalized via FFmpeg `loudnorm=I=-16:TP=-1.5:LRA=11`.
- **Background Music Bed:** Ducked cleanly under voice (`data-volume="0.14"`, smooth fade-out over the final end card).
- **Grounded SFX Hits:** Place `whoosh.wav` / `swish.wav` on major cuts/sweeps, `click.wav` on pointer taps, `pop.wav` on metric reveals, and `hit.wav` one frame after major visual impacts (never spamming synthetic chimes).

---

## 6. Hard Visual Ban

- **BANNED:** Stacked `1px` bordered dark boxes, boxy dashboard wireframes, or static `#060B19` cyberpunk grids.
- **ENFORCED:** Generous studio negative space, kinetic typography straight on the canvas, full-bleed dark/gradient polarity contrast cuts, and **borderless floating UI device/window frames** (`border-radius: 26px–32px`, wide layered drop shadows `0 34px 90px rgba(15, 23, 42, 0.14)`).

---

## 7. Obsidian Private Wealth Design System (`P1_RECOMMENDED`) & Reels Safe-Zone Spec

Codified from `WYLTH_REEL_AUDIT_SPEC_V1` (`Obsidian Private Wealth`) as the institutional fintech default for `obsidian_jarvis`:
- **Single-Polarity Dark Tokens (60-30-10):** `bgCanvas: #0B0E14`, subtle washes (`rgba(200,169,106,0.10)` + `rgba(59,130,246,0.08)`), `surfaceCard: #131822`, `surfaceCardElev: #1A2130`, `borderSubtle: 1px solid rgba(255,255,255,0.08)`, `borderAccent: 1px solid rgba(200,169,106,0.35)`, `textPrimary: #F4F6FA` (`18.2:1`), `textSecondary: #94A3B8` (`6.8:1`), primary brand accent `#C8A96A` (Institutional Warm Gold — highlights, active captions, CTA, and `~₹10,000/yr` fee), secondary `#3B82F6`, semantic WCAG-safe status (`ok: #4ADE80` on `rgba(34,197,94,0.14)`, `warn: #FBBF24` on `#131822`, `err: #FCA5A5` on `rgba(239,68,68,0.14)`). Zero `#FFFFFF` card flashes or `#D9F93B` chartreuse clichés on dark scenes.
- **Typography & `tabular-nums`:** `Plus Jakarta Sans` (`700` H1 `58px`, `lh 1.12`, `-0.025em`), `Inter` (`500`/`600`, captions `46px`, body `>= 28px`, titles `34px`), `JetBrains Mono` (`700` metrics `84px` with `font-variant-numeric: tabular-nums`), Eyebrow `24px` (`600`, `0.14em`), `Mukta` `₹` fallback.
- **Centered Layout & Captions (`bottom: 520px`):** Headlines centered near `y ~ 340px`, cards `920px` wide (`border-radius: 28px; padding: 34px–40px`) centered near `46%Y`, and `.cap-pill` fixed at `bottom: 520px; left: 80px; right: 130px` (`rgba(19,24,34,0.88)`, `1px solid rgba(255,255,255,0.08)`, `opacity: 1` locked for full chunk duration, active `#C8A96A` `scale: 1.06`).
- **3D Perspective & Scene Rhythm:** Card entries animate `rotateX(10deg) translateY(50px) scale(0.94) -> 0deg, 0, 1` over `18f` (`0.60s` `expo.out`), continuous `#root` `1.0 -> 1.035` push-in drift, S1 hook curve pre-drawn `30% -> 100%` at `f0` (unboxed H1), S3/S7 scroll clamped (`max 64–76px`), S5 chat alpha-masked, S6 headline centered `@y780px` sliding `-360px` at pricing entry, and S7 CTA firing early around `f900`.
