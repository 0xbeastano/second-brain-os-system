# Reference Video Teardown (8 SaaS & Apple Motion Benchmarks)

Empirical visual + audio analysis of the 8 reference videos in `motion-skill-ref-vid/`, derived from 12-frame contact sheets (`build/ref-sheets/sheet_01.jpg`–`sheet_08.jpg`) and 16 kHz PCM audio envelope extraction.

---

## Summary Telemetry Table

| # | Reference Video | Duration | FPS / Size | Audio RMS | Audio Hits (Density) | Dominant Aesthetic & Key Motion Patterns |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 01 | `Apple Christmas Ad _ 3D Motion Graphics.mp4` | `17.25s` | 30 fps • 1200×720 | `-14.0 dBFS` | 22 (`1.28/s`) | Tactile daylight studio off-white (`#EAEAEA`), floating 3D objects, live frosted glass prompt pill (`"Christmas present ideas..."`), inline highlight pill (`We, [+ gotchu]`), clean logo finale. |
| 02 | `Apple SaaS Concept - Clean UI Motion Graphics & Product Animation.mp4` | `10.05s` | 30 fps • 1280×720 | `-13.1 dBFS` | 12 (`1.19/s`) | Deep plum/obsidian backdrop, glowing magenta CTA pill (`Sign Up`), dark-mode iPhone shopping carousel with angled 3D web cards fanning out in depth (`6.11s–7.79s`), crisp logo resolve. |
| 03 | `Best 3D Saas Video _ Dropbox _ Motion Graphics.mp4` | `16.04s` | 24 fps • 1280×720 | `-10.9 dBFS` | 31 (`1.93/s`) | Electric cobalt-to-white soft radial gradient, rapid 1-word-per-beat kinetic opener (`Got` -> `Large` -> `Got Large Files?`), 3D glass icons orbiting text, rapid camera fly-through into live UI + phone lockscreen notification, clean light finale. |
| 04 | `Best AI Product Video for SaaS _ Lovio.mp4` | `53.06s` | 30 fps • 1280×720 | `-16.1 dBFS` | 79 (`1.49/s`) | Frosted glass prompt bar (`I have an |`), real laptop hero shot, dense UI grid collage (`23.43s`), dark-to-light split typography flanking a floating preview (`Beautifully [UI] designed`), real cursor clicking `Share` pill (`41.12s`). |
| 05 | `Motion Graphics Promo Video _ AI Agents SaaS platform.mp4` | `42.10s` | 30 fps • 1280×720 | `-15.6 dBFS` | 47 (`1.12/s`) | High-contrast dark↔iridescent pastel flip; concentric orbital ring typography (`Build | AI agents in minutes`); tilted 3D frosted prompt card (`11.58s`); angled scrolling node workflow canvas (`15.09s`); bold `Publish` pill click with concentric pulse waves (`18.59s`); floating toast alerts over clean white dashboard (`22.10s`). |
| 06 | `Motion Graphics SaaS Product Launch Video _ Arrow.mp4` | `67.78s` | 25 fps • 1280×720 | `-19.1 dBFS` | 112 (`1.65/s`) | Pure monochrome black↔white contrast; morphing tile sequence (`12.99s–24.29s`) converging into glowing arrow chevron; tilted white dashboard with floating elevated UI cards (`35.58s`); 6-node radial hub orbital diagram (`41.23s`); clean white stacked status cards (`46.88s`). |
| 07 | `SaaS Explainer Video for AI Startup _ Skedul Motion Graphics.mp4` | `31.86s` | 30 fps • 1280×720 | `-15.2 dBFS` | 47 (`1.48/s`) | Ultra-clean cobalt/white/ice-blue world; giant single-word hook (`What`); smooth camera zoom straight into a borderless white calendar UI (`3.45s -> 6.11s`); animated glowing voice orb + waveform (`14.07s`); angled white checklist cards (`16.73s`); deep-black contrast flip (`22.04s`); luminous gradient finale with cursor hover (`27.35s`). |
| 08 | `SaaS Promo Video _ High-Impact Product Teaser.mp4` | `26.08s` | 25 fps • 1280×720 | `-11.1 dBFS` | 35 (`1.34/s`) | Crisp pure white with sky-blue & coral-orange radial gradient accents; vertical rotating slot-wheel (`Your [✓] Product / App / Agency / Story`, `5.00s`); vibrant blue-to-coral gradient banner with fanned cards (`7.17s`); radial avatar ring (`13.69s`); angled white metric cards (`20.21s`); tactile blue/coral gradient `"Book a demo"` pill + cursor click (`24.56s`). |

---

## Core Craft Rules Synthesized

1. **Bright, Airy Surfaces + Intentional Dark Contrast Flips:** 6 of the 8 benchmarks lead with bright pearl-white (`#F8FAFC`) or soft cobalt/pastel mesh backdrops and reserve deep obsidian (`#07090E`) for 1–2 dramatic contrast beats. Never trap every scene inside the same dark grid.
2. **Borderless Soft-Shadow UI (No Neon Boxes):** Product mockups use pure white (`#FFFFFF`) or frosted glass (`rgba(255,255,255,0.88)` / `rgba(15,23,42,0.75)`), hairline borders (`1px rgba(15,23,42,0.07)`), and wide soft shadows (`0 24px 60px rgba(15,23,42,0.12)`).
3. **Typography Is Huge, Sparse, and Blur-Eased:** 1–3 words per beat (`-0.03em` tracking), blur-to-sharp entrance + gentle `translateY`, vertical slot-wheels for multi-capability lists, and live typing inside frosted prompt/search bars.
4. **Smooth Camera Zoom-Ins & 3D Tilt:** Camera glides onto an angled UI surface (`rotateX / rotateY`), zooms cleanly into one specific card/metric, and hands off via cursor click + ripple or shape expansion into the next scene.
5. **Audio-Visual Rhythm:** Audio hits average `1.2–1.9/sec` (crisp clicks, soft pops, subtle swooshes, upbeat pulse) while visual concepts hold `1.8–3.5s` so the viewer digests every UI proof cleanly.
