---
name: wylth-asset-harvester
description: Visits https://www.wylth.com using Playwright (headless Chromium), dismisses popups/cookie banners, extracts Wylth's official logo/brand assets, and captures crisp high-resolution screenshots of real product dashboards, mobile app mockups, and feature showcases into remotion-studio/public/wylth-assets/.
---

# Wylth Asset Harvester (Real Product UI Capture)

**Goal:** Eliminate hollow placeholders and hallucinated AI UI images by harvesting authentic brand logos and product showcase screenshots directly from `https://www.wylth.com`.

## Rules
1. **Use Real Captured Assets First:** Before building mockups inside `remotion-studio/`, run `scripts/harvest_wylth_assets.py` to pull current visuals from `https://www.wylth.com`.
2. **Popup & Cookie Dismissal:** Automatically click common dismiss/close/accept controls (`Accept`, `Close`, `Got it`, `×`) and remove fixed overlays before taking element or section screenshots.
3. **2x Retina Crispness:** Launch Playwright with `viewport={'width': 1440, 'height': 900}` and `device_scale_factor=2` so captured PNGs remain sharp when zoomed or framed inside 1080x1920 iPhone bezels.
4. **Targeted Captures:** Save all harvested assets into `remotion-studio/public/wylth-assets/`:
   - `wylth-logo.png` / `wylth-logo.svg` (header/navbar official brand logo)
   - `hero-platform.png` (above-the-fold hero platform visual / product showcase)
   - `feature-*.png` (clean full-bleed captures of platform dashboard, mobile app, and wealth-tech feature graphics on `wylth.com`)
5. **Fallback Safety:** If Playwright cannot access a login-gated sub-route, capture the public showcase visuals on the landing/product pages—never fabricate fake login credentials or bypass auth checks.
