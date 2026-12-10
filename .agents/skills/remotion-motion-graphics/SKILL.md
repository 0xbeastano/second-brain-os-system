---
name: remotion-motion-graphics
description: Build and render After Effects-grade vertical (1080x1920) fintech motion graphics videos in Remotion using spring physics, kinetic typography, animated SVG charts, and a mandatory render-inspect-fix loop. Use whenever creating, upgrading, or rendering a reel or promo video.
---

# Remotion Motion Graphics (After Effects Craft)

## 10 Non-Negotiable Motion Rules
1. **Never use linear interpolation:** Every movement must use Remotion's `spring({ frame, fps, config: { damping: 14, stiffness: 160, mass: 0.8 } })` or cubic-bezier `interpolate(..., { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })`.
2. **3-Property Entrances:** Never do lonely opacity fades. Every UI card, badge, and headline must animate **opacity + translateY/X + scale** (and subtle `rotateX`/`rotateY` 3D perspective tilt) simultaneously.
3. **Staggered Choreography:** Offset sibling elements by **3 to 6 frames** (e.g., card enters at frame 0 → badge pops at frame 4 → counter ticks at frame 7 → kinetic title slams at frame 9).
4. **Exits Exist & Are Faster:** Exit transitions take 6–8 frames with fast acceleration so cuts feel snappy.
5. **5-Layer Visual Stack (Every Scene):**
   - Layer 1: Animated deep-navy/obsidian mesh gradient (`#060B19` to `#0F172A`) with subtle drifting radial emerald (`#10B981`) / indigo (`#6366F1`) glow orbs and a faint animated grid.
   - Layer 2: Glassmorphic dark-mode fintech UI cards (`backdrop-filter`, 1px luminous border, soft drop shadow, subtle continuous floating motion via `Math.sin(frame / 18)`).
   - Layer 3: Bold kinetic typography (top Title Text Hook in high-contrast white/amber/emerald with heavy drop shadow) + dynamic word-highlighted captions in the lower-middle safe zone.
   - Layer 4: Micro-interactions (animated SVG line-chart path drawing via `strokeDashoffset`, counting numbers, pulsing red alert rings, cursor/tap ripple effects, and subtle 3-frame impact shake on hard slams).
   - Layer 5: Subtle film vignette + clean frame polish.
6. **Mandatory Render → Inspect → Fix Loop:** After rendering `outputs/wylth-reel.mp4`, extract 6 keyframe PNGs with ffmpeg (`fps=1/6`) into `build/frames/`, visually inspect them to verify zero overlapping text, crisp typography, and high visual contrast, fix any layout flaw in React, and re-render before finishing.

## Studio & Execution Pipeline
- **Remotion Studio:** `remotion-studio/` (`WylthReel` composition at `1080x1920`, `30 fps`).
- **Voiceover Audio:** `remotion-studio/public/voiceover.mp3` + synced word-boundary timings (`remotion-studio/src/timings.json`) generated via `edge-tts` (`en-IN-PrabhatNeural`).
- **Render Command:**
  ```powershell
  cd remotion-studio
  npx.cmd remotion render WylthReel ../outputs/wylth-reel.mp4 --codec=h264
  ```
- **Inspect Loop:** Extract 6 keyframes (`fps=1/6`) into `build/frames/` using bundled ffmpeg (`imageio-ffmpeg`) and inspect every frame visually before finalizing.
