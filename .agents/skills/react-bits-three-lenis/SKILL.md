---
name: react-bits-three-lenis
description: Deterministic integration of Three.js (mrdoob/three.js), React Bits (DavidHDev/react-bits), and Lenis (darkroomengineering/lenis) with GSAP, Anime.js, Motion, Remotion, and HyperFrames for 30fps reels and the 3D Neural Brain UI.
---

# React Bits + Three.js + Lenis (Deterministic Motion Stack)

Use this skill whenever combining **Three.js**, **React Bits**, and **Lenis** with **GSAP + Anime.js + Motion + HyperFrames / Remotion** so every animation stays 100% seek-safe for video rendering and smoothly responsive in the browser HUD.

## 1. HyperFrames Video Determinism Contract (Non-Negotiable)
When running inside `work/reel/` (`scripts/build_hyperframes_reel.py` + `work/reel/assets/js/motion-superpowers.js`):
1. **Zero Autonomous Loops:** Never call `requestAnimationFrame()`, `setInterval()`, or `setTimeout()` for visual updates inside video compositions. Every animation evaluates purely from the seekable `gsap.timeline({ paused: true })` registered on `window.__timelines`.
2. **Zero Non-Deterministic APIs:** Never use `Math.random()` or `Date.now()`. Use deterministic index hashes or seeded pseudo-random generators for scrambles, particles, or noise.
3. **Lenis with `autoRaf: false`:** Instantiate `new window.Lenis({ wrapper, content, autoRaf: false, smoothWheel: false })` and drive `wrapper.scrollTop`, `lenis.scrollTo(y, { immediate: true })`, and `lenis.raf(ms)` strictly from a GSAP timeline `onUpdate` proxy (`lenisScrollWalkthrough`).
4. **GSAP Owns Transforms (`lint` Compliance):** Never place CSS `transform:` rules on elements animated by GSAP (`rbTiltedCard`, `.hl-bar`, `.ss-strike`, `.ss-stamp`). Always let `tl.fromTo(...)` own the full transform state with `immediateRender: false` on mid-beat effects.
5. **Reels Safe-Zone & Clamp Discipline:** Keep readable UI and text within `top >= 288px` and captions fixed at `bottom: 520px; left: 80px; right: 130px` (`opacity: 1` locked per chunk). Clamp `lenisScrollWalkthrough` (`<= 76px` on portfolio/grid cards) so scrolled lists never leave empty bottom voids, apply top/bottom `mask-image` fade on scrollable CRM chats, support `preDrawFrac: 0.30` on S1 curves, and mark decorative canvases/beams with `data-layout-ignore`.

## 2. Shared Primitives (`work/reel/assets/js/motion-superpowers.js`)
- `MotionSuperpowers.threeStageInit(canvasOrSelector, tl, opts)`: Mounts a transparent Three.js WebGL stage (`IcosahedronGeometry` wireframe + emissive inner core + counter-rotating `RingGeometry` HUD halos + camera dolly) driven purely by `tl.progress()` (`obsidian_jarvis` & `spatial_glass_3d`).
- `MotionSuperpowers.lenisScrollWalkthrough(wrapperOrSelector, tl, targetY, startSec, durSec)`: Drives smooth, seek-safe vertical UI scrolling across harvested `wylth.com` screenshots.
- `MotionSuperpowers.reactBitsPrimitives`:
  1. `rbDecryptedText(el, tl, atSec, opts)` — Deterministic seeded glyph scramble-to-resolve for telemetry kickers and KPI badges.
  2. `rbShinyText(el, tl, atSec, opts)` — Specular highlight sweep across bold words.
  3. `rbSpotlightCard(cardEl, tl, atSec, opts)` — Radial spotlight sweep across floating UI cards.
  4. `rbTiltedCard(cardEl, tl, atSec, opts)` — 3D `perspective(1200px) rotateX/rotateY` reveal.
  5. `rbAuroraBackdrop(containerEl, tl, opts)` — Soft drifting multi-stop aurora washes (`apple_studio` & `spatial_glass_3d`).

## 3. Native React Bits in `remotion-studio/`
- React 19 components (`DecryptedText`, `SpotlightCard`, `SplitText`, `Aurora`) are installed via `shadcn` `@react-bits` registry under `remotion-studio/src/components/{DecryptedText,SpotlightCard,SplitText,Aurora}.tsx` for native Remotion TSX scenes.

## 4. Browser HUD (`site/`) Integration
- **Lenis Smooth Scroll + Three.js Sync:** `site/js/hud-controller.js` wires `Lenis` onto `.overview-scroll` (`00 // SYSTEM OVERVIEW`) and `.theater-scroll` (`02 // REEL THEATER & ARTIFACTS`), piping normalized scroll offsets into background `NeuralEngine` camera parallax (`engine.camera` / `controls.target`) without disrupting `OrbitControls`.
- **React Bits HUD Polish:** `SpotlightCard` pointer-tracking radial borders on `.ops-card` and `.pipe-node`, `DecryptedText` scramble-on-view on `.block-title` telemetry headers, and `ShinyText` metallic shimmer on `.hero-status-pill`.

## 5. Verification Checklist
1. `Push-Location work/reel; npx.cmd hyperframes lint; npx.cmd hyperframes check --safe-zone reels --json; Pop-Location` (`BypassSandbox: true` on Windows) -> `0` lint errors, `0` runtime errors, `0` layout errors/warnings.
2. Serve `site/` over local HTTP and run headless Playwright to confirm `ERRORS: []`, active WebGL canvas, Lenis smooth scroll, `SpotlightCard` hover tracking, and Reel Theater playback.
