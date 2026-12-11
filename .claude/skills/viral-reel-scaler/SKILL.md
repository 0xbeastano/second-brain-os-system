---
name: viral-reel-scaler
description: Reusable HyperFrames scaling skill for producing 1080x1920 vertical SaaS & Wylth Reels matching our multi-video teardown style bible (references/master-style-sheet.md), locked frame-accurately to work/timings.json word timestamps with mandatory lint, check, and snapshot inspection before rendering to Export/.
---

# Viral Reel Scaler (HyperFrames + Word-Locked Pipeline)

Use this skill whenever asked to create, scale, restyle, or render a **9:16 vertical Reel (`1080x1920`, `30fps` default or `60fps` high-frame-rate)** in HyperFrames inside `work/reel/` and export to `Export/<reel-name>.mp4`.

---

## 1. Grounded Inputs & Non-Negotiables

Before writing any script or composition:
1. Read `references/master-style-sheet.md` (already synthesized from `Arrow`, `Skedul`, and `Promo Teaser` in `references/` + `work/ref-frames/teardown-metrics.json`). **Never re-extract `references/*.mp4` when `references/master-style-sheet.md` already exists** unless new reference `.mp4`/`.mov` files were added.
2. For Wylth Reels, ground **every product claim, number, and pricing figure** strictly in `context/` and `wiki/`, run `.agents/skills/wylth-reel-script/SKILL.md` + `.agents/skills/reel-qa-audit/SKILL.md` (`outputs/qa-*.md` must PASS all checks before rendering).
3. Respect the **Hard Visual Ban**: zero stacked `1px` bordered text boxes and zero dark cyberpunk wireframe grids. Use generous negative space, kinetic type directly on the canvas, full-bleed polarity flips, and borderless floating UI cards (`border-radius: 28px`, layered soft shadow `0 34px 90px rgba(15, 23, 42, 0.14)`).
4. Enforce **Strict Reels Safe Zones**: outer safe margins `top >= 220px`, `bottom >= 260px`, side margin `>= 90px` (`900px` centered `.safe-stage` at `left: 90px; top: 290px`), keeping headlines/cards clear of overlays and captions crisp at `top: 1430px`.
5. **Single-Command Execution & Windows Flag Rule:** Run the complete Topic/Script-to-MP4 pipeline via `.\.venv\Scripts\python.exe scripts\auto_produce_reel.py --script outputs/<slug>.md --out Export/<reel-name>.mp4 --sync-brain` (which executes grounded retrieval + deterministic QA gate before invoking `scripts/run_reel_pipeline.py` and `scripts/build_brain_site.py`). Pass **`BypassSandbox: true`** on Windows whenever invoking `hyperframes` CLI (avoids `EPERM` on `AppData\Local\hyperframes\warm\token`) and pass `--no-browser-gpu` at `30fps` to eliminate hardware GPU probe overhead.

---

## 2. Extracted Style Bible Quick Reference

| Token | Value / Rule |
| :--- | :--- |
| **Canvas (Daylight)** | `#FFFFFF` / `#F8FAFC` with royal cobalt (`rgba(59,130,246,0.30)`) + emerald (`rgba(16,185,129,0.18)`) ambient corner radial glows |
| **Contrast Polarity Flips** | Obsidian `#000000` / `#050814` with bottom cobalt horizon glow (`rgba(37,99,235,0.52)`); interstitial gradient sweeps (`#2563EB -> #60A5FA` or `#2563EB -> #EF4444`) |
| **Fonts & Scale (`1080x1920`)** | `Inter` (`700–900`, `-0.04em` tracking, `56–84px` headline, `76–112px` tabular numbers) + `JetBrains Mono` (`20–28px` uppercase `0.10em`) |
| **Curves (GSAP)** | Arrivals: `cubic-bezier(0.16, 1, 0.3, 1)` (`power4.out` / `expo.out`), `0.40s–0.65s`; Camera/Flood: `power2.inOut`; Exits: `power3.in` (`0.18s–0.28s`) |
| **Mandatory Entrance** | Always **3 properties**: `opacity` + `translate3d(x/y)` + `scale` (plus optional `blur(8px -> 0px)` or `rotateX/Y` tilt) inside `gsap.fromTo(...)` |
| **Visual Beat Rhythm** | New visual focus, zoom push (`1.0 -> 1.18`), or state flip every **`1.5–3.0s`**, triggered at exact `work/timings.json` word timestamps |
| **Captions** | `3–5 words` max (`2–3` on hooks), never crossing `. ? ! —`; keep `12,000+`, `0–100`, `~₹10,000`, `wylth.com` atomic; highlight active word in `#34D399` |
| **Audio Target** | `-16 LUFS` normalized voice (`en-IN-PrabhatNeural` or user VO), ambient music ducked at `data-volume="0.14"`, SFX placed 1 frame post-transient |

---

## 3. Step-by-Step Scaling Workflow

### Step A: Lock Word-Level Timestamps (`scripts/generate_hyperframes_timings.py`)
- **If user supplies `Raw Footage/<voiceover>.mp3|.wav`:**
  Run Whisper once (`--model base --word_timestamps True --output_format json --output_dir work/`) and map beats/caption chunks (`3–5` words, never spanning sentence boundaries) into `work/timings.json`. Never run Whisper on synthetic `edge-tts` MP3s.
- **If starting from a storyboard (`outputs/<script>.md`):**
  Run `generate_hyperframes_timings.py --script outputs/<script>.md` which parses `Time`, `Layout`, `Visual`, `Spoken Line`, `On-Screen Text`, and `SFX` columns, synthesizes all beats concurrently (`asyncio.gather` on `en-IN-PrabhatNeural`, `rate="+34%"`, phonetic `"Wylth"` -> `"Wealth"` and `"cart"` -> `"kart"` on TTS text only), runs parallel single-pass FFmpeg trim (`+0.18s` mid-beat, **`+0.65s` CTA hold buffer** on final beat) + `loudnorm=I=-16`, pre-measures WAV SFX durations via Python `wave`, and outputs `work/timings.json`.

### Step B: Author Seek-Safe `30fps` Multi-Template Composition (`scripts/build_hyperframes_reel.py`)
Run `build_hyperframes_reel.py` to generate `work/reel/index.html` (`1080x1920`, `data-fps="30"`) across 8 concrete visual themes (`apple_studio`, `obsidian_jarvis` [`S1`], `ivory_advisory` [`S2`], `sovereign_pulse` [`S3`], `spatial_glass_3d`, `kinetic_flash`, `hybrid_broll`, `editorial_slab`) plus `auto_remix` (backed by `.agents/skills/reel-design-engine/SKILL.md`), with a global `4px @y260` linear progress bar (`compositions/progress.html`) and semantic safe-zone-locked GSAP layout templates (`hook_expand`, `aum_leak_hook`, `cursor_zoom`, `construction_grid`, `laser_scan`, `split_compare`, `compounding_dual`, `multi_shelf`, `slot_cart`, `churn_deck`, `pitch_whatsapp`, `bento_kpi`, `kinetic_slam`, `obsidian_price`, `cta_search`, `versus_depth`, `odometer_ring`, `stamp_slam`, `whitelabel_brand`, plus legacy `kinetic_wipe`/`counter_app`) routed dynamically by `Spoken` semantics in `modules/reel_engine.py` with zero consecutive duplicate layouts.

**Bike Method Visual & Sync Rules (Mandatory):**
- **Strict Semantic Beat-to-Visual Matching:** Never assign visuals by beat number—match spoken keywords (`drain/redemption` -> `aum_leak_hook`, `0-100/churn` -> `laser_scan`/`odometer_ring`, `LAMF/compounding` -> `compounding_dual`, `pitch deck/WhatsApp` -> `pitch_whatsapp`, `BSE/NSE/MFU cart` -> `slot_cart`, `10,000/AUM fee` -> `obsidian_price` with `28px+` emerald floor bar, `own brand/white-label` -> `whitelabel_brand`).
- **Strict Caption Safe-Zone & Centered Layout (`top: 288px`, Progress `y: 260px`, Captions `bottom: 520px`):** Place the global `4px` progress bar at `top: 260px; left: 80px; width: 920px`, place `.safe-stage` at `left: 80px; top: 288px; width: 920px; height: 1000px` (`H1 58px` `@~340px`, primary cards `@46%Y` with `34px` titles and `28px` body), and fix `.cap-wrap` at `bottom: 520px; left: 80px; right: 130px` (`72%Y`, `46px` `Inter 600` `#F4F6FA` on `rgba(17,22,34,0.90)`, active word `#C8A96A` `scale: 1.06`, `opacity: 1` locked for full chunk duration).
- **ReelDesign Engine `S1` Obsidian Private Wealth (`obsidian_jarvis`) + `S2`/`S3` Systems:** Default institutional reels to `obsidian_jarvis` (`#0B0E14 -> #0F141E` canvas with `24px` dot-matrix `@3%` + `2.5%` film grain, `#151B28` / `#111622` single-polarity dark cards, `#C8A96A` Warm Gold accents/pricing/CTA — **never green for fees**, `#E5484D`/`#F87171` problem ink — **never gold for errors**, `#22C55E`/`#4ADE80` compounding, `#3B82F6` tech/AI, `Plus Jakarta Sans` + `Inter` + `JetBrains Mono` `tabular-nums`), or choose `ivory_advisory` (`S2`: `#F7F6F2` warm ivory, `32px` grid, `#0F4C81` CTA, `DM Sans`) or `sovereign_pulse` (`S3`: `#132238->#0A1118` radial, `#8B5CF6` AI violet, `#F97316` CTA, `Space Grotesk`). Always enforce `perspective: 1200px` `rotateX(10deg -> 0)` `18f` (`0.60s` `expo.out`) card arrivals + `scale: 1.0 -> 1.035` push-in drift, S1 pre-drawn `30% -> 100%` hook curve without corner-handle wireframes, S3/S7 scroll clamped (`<= 76px`), S5 chat gradient alpha mask, S6 positioning text `@y780px -> -360px`, and early `~f900` CTA trigger.
- **Instant Scramble Resolve (`<= 0.35s`):** `rbDecryptedText` must resolve completely inside the first `0.35s` of a beat so KPIs and headlines never freeze mid-scramble.
- **Subtle Edge-Only 3D Depth (`opacity <= 0.14`):** `threeStageInit` renders outer HUD rings near top/bottom edges only—never a solid center sphere/icosahedron behind text or cards.
- **CTA Hold Buffer (`+0.60s+`):** Final beat (`cta_search` or `whitelabel_brand` CTA) holds without fading to black and animates typing/cursor click clearly.
- **Strict WordBoundary Mid-Beat Choreography (No 0–1s Front-Loading):** Never run 100% of a beat's animations at `t = 0.0–1.2s` while voice continues for `2.5–3.5s`. Anchor every curve draw, pin drop, WhatsApp message, gauge sweep, bar growth, and CTA reveal to `find_word_start(beat, keyword)` across early (`0–35%`), mid (`35–70%`), and late (`70–95%`) spoken words, plus continuous subtle camera push-in (`scale: 1.0 -> 1.035`).
- **Never Pre-Reveal Hidden Elements (`immediateRender: false` Requires CSS `opacity: 0`):** Any element cued later in a beat (`fb-bar-*`, `wl-cta`, `pw-wa`, alert pills) MUST set initial `opacity: 0` (or `tl.set(..., { opacity: 0 }, 0)`) in CSS/JS so it never sits visible on frame 0 before its spoken word cue.
- **Interactive Lenis Scroll & Kinetic Feed Motion:** Use `lenisScrollWalkthrough` + tall scrollable UI viewports inside `pitch_whatsapp`, `whitelabel_brand`, `laser_scan`, and `bento_kpi` so UI feeds visibly scroll and reveal rows in sync with narration rather than sitting as static single cards.
- **Audio-Visual Lexicon & URL Pronunciation Lock:** Map `"wylth.com"` -> `"wealth dot com"` alongside `"Wylth"` -> `"Wealth"` in `TTS_PHONETIC_MAP` so Edge-TTS never spells out `W-Y-T-H.com`. Add mid-beat micro-SFX hits aligned to major visual reveals, keep `(SAMPLE)` placeholder labels off production gauges, and prevent headline swaps (e.g., never show `Your Branded MFD App` on `pitch_whatsapp` or `~₹10,000/yr` spoiler inside Beat 2 problem setup).
- **Strict No-Generated-Images Policy (`nano-3d` Banned):** All scenes render 100% code-driven live visualizations via `work/reel/assets/js/motion-superpowers.js` (`animAumLeakGraph`, `animCompoundingGraph`, `animFeeBarChart`, `animChurnGauge`, `animOrderFlowGraph`, `animMultiAssetMatrix`, `animSchemeCounterRing`, `threeStageInit`, `reactBitsPrimitives`, `lenisScrollWalkthrough`), plus 3D `slab()` cards, `*word*` skewed highlighter marker sweeps, pure-SVG chrome floaters + film grain on light themes, and `Mukta` `₹` font fallback.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0" />
  <title>Wylth Reel Composition</title>
</head>
<body>
  <div id="root" data-composition-id="root" data-start="0" data-duration="38.6" data-width="1080" data-height="1920" data-fps="30">
    <!-- Voiceover + SFX + Ducked Music Lanes -->
    <div id="audio-track" data-track-kind="audio">
      <audio src="assets/audio/beat_1.mp3" data-start="0.00" data-duration="3.60" data-volume="1.0"></audio>
      <audio src="assets/sfx/music.wav" data-start="0.00" data-duration="38.60" data-volume="0.14"></audio>
      <audio src="assets/sfx/whoosh.wav" data-start="3.55" data-duration="0.45" data-volume="0.42"></audio>
    </div>

    <!-- Per-Beat Sub-Compositions (Data-Driven From work/timings.json) -->
    <div id="beat_1" data-composition-src="compositions/beat_1.html" data-start="0.00" data-duration="3.60"></div>
    <!-- ... beat_2 .. beat_N ... -->

    <!-- Locked Caption Overlay Track -->
    <div id="captions" data-composition-src="compositions/captions.html" data-track-kind="captions" data-start="0.00" data-duration="38.60"></div>
  </div>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
</body>
</html>
```

### Step C: Reusable HTML / CSS / GSAP Motion Templates

#### 1. Shared Portrait Safe Stage & Ambient Glow CSS
```css
* { margin: 0; padding: 0; box-sizing: border-box; }
#root { position: absolute; inset: 0; overflow: hidden; font-family: 'Inter', sans-serif; }
.bg-studio { position: absolute; inset: 0; background: #FFFFFF; }
.bg-dark   { position: absolute; inset: 0; background: #0B0E14; }
.glow-tr   {
  position: absolute; right: -180px; top: -120px; width: 780px; height: 780px; border-radius: 50%;
  background: radial-gradient(circle, rgba(200,169,106,0.10) 0%, rgba(59,130,246,0.04) 50%, rgba(0,0,0,0) 72%);
  filter: blur(42px); pointer-events: none;
}
.glow-horizon {
  position: absolute; left: 140px; bottom: -220px; width: 800px; height: 540px; border-radius: 50%;
  background: radial-gradient(circle, rgba(59,130,246,0.12) 0%, rgba(200,169,106,0.06) 45%, rgba(0,0,0,0) 72%);
  filter: blur(48px); pointer-events: none;
}
.safe-stage {
  position: absolute; left: 80px; top: 288px; width: 920px; height: 1000px; max-height: 1020px;
  display: flex; flex-direction: column; align-items: center; perspective: 1200px; transform-style: preserve-3d;
}
.ui-window {
  background: #131822; border-radius: 28px; width: 920px; border: 1px solid rgba(255,255,255,0.08);
  box-shadow: 0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06);
}
```

#### 2. Seek-Safe GSAP 3-Property Reveal + Word Cue Helper
Always register compositions deterministically with `gsap.timeline({ paused: true })` so seeking any frame renders accurately:
```js
const tl = gsap.timeline({ paused: true });

// Mandatory 3-property entrance (opacity + translateY + scale + blur settle)
tl.fromTo(
  ".hero-title",
  { opacity: 0, y: 42, scale: 0.92, filter: "blur(8px)" },
  { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.48, ease: "expo.out" },
  0.05 // anchor directly to cueSec("keyword") from work/timings.json
);

// 3D Perspective UI Arrival + Camera Push-In
tl.fromTo(
  ".ui-window",
  { opacity: 0, y: 70, scale: 0.88, rotationX: 10, rotationY: -5 },
  { opacity: 1, y: 0, scale: 1.0, rotationX: 0, rotationY: 0, duration: 0.62, ease: "power4.out" },
  0.35
);

// Pointer Click + Camera Zoom-In synced to keyword cue time
tl.to(".pointer", { x: 420, y: 310, duration: 0.45, ease: "power2.inOut" }, 1.15)
  .to(".target-btn", { scale: 0.94, duration: 0.08, yoyo: true, repeat: 1 }, 1.62)
  .to(".ui-window", { scale: 1.16, y: -40, duration: 0.60, ease: "power2.inOut" }, 1.68);

// Accelerated exit (40–50% faster than entrance)
tl.to(".safe-stage", { opacity: 0, y: -24, scale: 0.96, duration: 0.20, ease: "power3.in" }, BEAT_DURATION - 0.22);
```

#### 3. Obsidian Laser-Scan Reveal (`Skedul` Pattern)
```js
// White UI card centered on #02040A; horizontal cobalt beam scans top-to-bottom at churn/risk keyword cue
tl.fromTo(".scan-beam", { y: 0, opacity: 0 }, { opacity: 1, duration: 0.12 }, CUE_SCAN)
  .to(".scan-beam", { y: 520, duration: 0.72, ease: "power2.inOut" }, CUE_SCAN + 0.05)
  .to(".risk-pill", { backgroundColor: "#FEF2F2", color: "#DC2626", scale: 1.06, duration: 0.22, ease: "expo.out" }, CUE_SCAN + 0.36)
  .to(".scan-beam", { opacity: 0, duration: 0.15 }, CUE_SCAN + 0.78);
```

#### 4. Active-Word Caption Overlay (`captions.html`)
- Display one `.cap-group` at a time inside `.cap-wrap` (`left: 80px; right: 130px; bottom: 520px`, `Inter 46px 600` on `rgba(19,24,34,0.88)` with `1px solid rgba(255,255,255,0.08)` and `opacity: 1` locked for the entire chunk duration).
- Highlight each spoken word using `[w.start, w.end]` from `work/timings.json` (`#C8A96A` gold / `scale: 1.06` over `4f` `ease-out`).
- Hard-hide completed groups cleanly at `en` (`tl.set(group, { opacity: 0, visibility: "hidden" }, en)`).

---

## 4. Single-Command Execution & Quality Gate

Run `.\.venv\Scripts\python.exe scripts\auto_produce_reel.py --script outputs/<slug>.md --out Export/<reel-name>.mp4 --sync-brain` (or `--topic "<topic>" --qa-only` first) with **`BypassSandbox: true`** on Windows. That unified orchestrator executes:
0. **Grounded Retrieval & Deterministic QA Gate (`auto_produce_reel.py`):** Retrieves matching `context/` + `wiki/` claims/exclusions and verifies word count (85–110), Kallaway 3-hook alignment, zero corporate buzzwords, zero prohibited claims, and valid `Layout` tags before rendering.
1. `generate_hyperframes_timings.py` (parallel Edge-TTS + single-pass FFmpeg loudnorm)
2. `build_hyperframes_reel.py` (`30fps` reusable GSAP templates, zero redundant `ffprobe` calls)
3. `npx.cmd hyperframes lint` (`0` errors required)
4. `npx.cmd hyperframes snapshot --no-browser-gpu --frames 8` (inspect PNGs in `.hyperframes/artifacts/snapshots/` for zero overlap/clipping)
5. `npx.cmd hyperframes render --quality delivery --fps 30 --no-browser-gpu -o "<out>"` (skips the ~32s hardware GPU probe overhead)
6. `ffprobe` media verification (`1080x1920 @ 30fps`, valid audio + video streams) + `build_brain_site.py` (when `--sync-brain` is passed) to sync the new reel and storyboard into `site/brain-data.json`. Note in delivery summaries that audio levels were verified programmatically (`loudnorm -16 LUFS` / `ffprobe`).
