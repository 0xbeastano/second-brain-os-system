# Spatial Glass Motion — Reference Video Teardown (`video_1.mp4`)

**Source File:** `SaaS_Explainer_Video_for_AI_Startup___Skedul_Motion_Graphics.mp4` (`video_1.mp4`)  
**Measured Specs:** `1280x720` (`16:9`), `30 fps`, `31.86s` runtime (`956 frames`), H.264 High (`748 kb/s`), AAC Stereo (`44100 Hz`, `128 kb/s`)  
**Audio Envelope Telemetry:** `-15.1 dBFS` RMS, `89` onset peaks (`2.79 hits/sec` — tactile UI pops, mouse clicks, soft directional whooshes, and synth hum every ~0.35–0.5s)  
**Inspected Frames:** `build/skedul-ref-frames/` (`sheet_1fps.jpg`, `sheet_00_08.jpg`, `sheet_12_16.jpg`, `sheet_21_28.jpg`, `sec_01.png`–`sec_32.png`)

---

## 1. Color & Surface System

| Token | Value / Pattern | Usage Observed in `video_1.mp4` |
| :--- | :--- | :--- |
| **Studio Canvas** | `#FFFFFF` + `#F8FAFC` subtle gradient corners | Primary background on 80% of runtime (`0:00–0:20`, `0:27–0:32`). |
| **Cobalt Corner Wash** | Radial blur `rgba(59, 130, 246, 0.28–0.48)` (`#3B82F6` → `#60A5FA`) | Asymmetric diagonal corner glows anchored top-right and bottom-left, slowly drifting. |
| **Interstitial Wipe** | `linear-gradient(135deg, #2563EB 0%, #60A5FA 100%)` | Full-bleed interstitial hold (`0:09–0:10`, `"Personal assistant"`) in crisp pure white type. |
| **Dark Scan Flip** | `#000000` pitch black + bottom cobalt radial glow (`rgba(37, 99, 235, 0.52)`) | High-contrast second-half flip (`0:20–0:26`) anchoring `DarkLaserScanCard` and `BentoAnalyticsCard`. |
| **Laser Scan Beam** | `#2563EB` / `#3B82F6` `3px` glowing horizontal bar + `rgba(59, 130, 246, 0.35 → 0)` vertical wash trailing below | Sweeps cleanly down the white card surface, toggling rows behind the beam. |
| **Precision Guides** | `1px dashed rgba(100, 116, 139, 0.35)` + `6px` square `#94A3B8` corner anchor nodes | Figma/CAD selection handles framing brand marks (`0:07–0:09`). |
| **Surface Borders** | Hairline `1px solid rgba(15, 23, 42, 0.08)` + wide shadow `0 32px 90px rgba(15, 23, 42, 0.14)` | Zero thick colored outlines on light UI panels. |

---

## 2. Scene-by-Scene Motion Choreography

| Time | Component / Primitive | Motion & Camera Mechanics Observed |
| :--- | :--- | :--- |
| `0:00–0:01` | `GradientSweepText` | Huge geometric black sans headline (`-0.04em` tracking) zooms subtly while an animated cobalt gradient (`#3B82F6`) sweeps left-to-right across `"What if..."`. |
| `0:01–0:06` | `SpatialUIWindow` + `CursorZoomInteraction` | Angled UI board rises in `perspective(1400px) rotateX/Y`; color-coded pastel rows stagger in left-to-right (`sec_03`). Hand pointer glides to `"Today"` button → click scale → calendar popover drops as camera zooms `1.0x → 1.45x` onto the popover grid (`sec_04–06`). |
| `0:06–0:09` | `ConstructionGridReveal` | Giant blue brand wordmark (`Skedul`) zooms back (`3.2x → 1.0x`) directly into center-screen Figma dashed X/Y alignment guides (`sec_08`) with 4 crisp corner handles + second word `"AI"` popping inline (`sec_09`). |
| `0:09–0:10` | Cobalt Interstitial | Full-bleed gradient card wipes clean over studio canvas (`"Personal assistant"`, zero UI clutter). |
| `0:10–0:12` | `GradientSweepText` | Clean word-by-word reveal (`"Achieve"` → `"Achieve your goals"`) with focal word tinted `#2563EB`. |
| `0:12–0:16` | `AiVoiceOrbWaveform` | Pure 3D glossy cobalt sphere (`sec_14`) drops with soft radial blue aura, 3 pulsing equalizer pills inside, ripple rings expanding outward, symmetric mirrored bar waveform spanning left/right, and a rounded gradient prompt bar typing below. |
| `0:16–0:20` | `SpatialUIWindow` | Angled UI task card (`"Your plan for today"`) glides upward in 3D space with checklist stagger (`sec_17`, `sec_19–20`). |
| `0:20–0:24` | `DarkLaserScanCard` | Hard contrast cut to `#000000` with bottom `#2563EB` horizon glow (`sec_23`). Pure white `Day Overview` card sits dead-center while a bright blue horizontal laser beam sweeps top-to-bottom (`translateY`), updating status chips cleanly behind it. |
| `0:24–0:27` | `BentoAnalyticsCard` | Laser card tilts/morphs into horizontal 4-panel executive Bento dashboard (`sec_26`): hero `4.7/5` score, rounded bar chart (`12 bars`), donut chart (`Time breakdown`), lifestyle proof photo tile, and mood row. |
| `0:27–0:32` | CTA & Cursor Finale | Returns cleanly to `#FFFFFF` + cobalt corner glows; logo settles above cobalt pill CTA (`Get started now`) with hand cursor click + domain footer (`skedul.ai`). |

---

## 3. Easing & Timing Constants Measured

- **Primary Entrance & Camera Zoom:** `Easing.bezier(0.16, 1, 0.3, 1)` (exponential settle—fast launch, long smooth tail, zero cartoon bounce).
- **Precision Spring (Popovers, Cursor Clicks, Row Staggers):** `{ damping: 18, stiffness: 140, mass: 0.9 }`.
- **Fast Exit Transition:** `Easing.in(Easing.cubic)` over `6–8` frames (`~0.25s`).
- **Sound Hit Cadence:** `~2.5–2.8` micro-events per second (`click`, `pop`, `swish`, laser hum) paired with spoken beat markers.

---

## 4. Hybrid Image Gen (`Nano Banana`) Role Analysis

- **What `video_1.mp4` proves:** UI text, dashed alignment grids, cursor interactions, laser scans, and charts **must be coded in React/SVG** so fonts remain razor-sharp at zoom `1.5x+` and trigger on exact `WordBoundary` frames.
- **Where Nano Banana (`image-generator`) shines in this system:** Generating **text-free photoreal or glossy 3D focal objects**—specifically:
  1. Smooth translucent **3D glass orbs / volumetric light spheres** for `AiVoiceOrbWaveform` (`zero text`, solid backdrop).
  2. Real editorial **founder / MFD portrait cutouts** or warm office-lifestyle proof tiles inside `BentoAnalyticsCard` (mirroring the `MOMENT OF THE DAY` visual tile in `sec_26.png`), grounded without fake numbers.
  3. Never prompt Nano Banana to render dashboards, tables, charts, or Hindi/English UI copy.
