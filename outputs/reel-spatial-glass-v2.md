# Wylth Spatial Glass Reel Storyboard — v2 Blueprint

- **Skill Used:** `.agents/skills/spatial-glass-motion/SKILL.md` (`remotion-studio/src/spatial-glass/`)
- **Source Wiki Pages:** `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`, `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`
- **Single Subject:** Replacing a Mutual Fund Distributor's 5 disconnected tools with Wylth's spatial AI operating system.
- **Single Question:** How does one AI operating system handle execution, research, churn alerts, and branded distribution together?
- **Target Duration:** `0:00–0:38` (38 seconds; word-cue locked via `timeline.json` + `cueLocalFrame()`)
- **Production Status:** Blueprint only (`outputs/wylth-reel.mp4` and `site/` preserved untouched).

---

## Kallaway 3-Hook Alignment Check
- **Visual Hook (`0:00–0:03`):** Pure `#FFFFFF` studio canvas with royal-cobalt corner glows (`SpatialBackdrop`). `GradientSweepText` sweeps cobalt across `"five messy back-office tools"` (`cueLocalFrame("five")`), then `ConstructionGridReveal` snaps Figma dashed selection guides tightly around the `Wylth` logo.
- **Spoken Hook (9 words):** `"Replace five messy back-office tools with one AI."`
- **Title Text Hook (5 words, Beat 1 only, separate from captions):** `Five Tools → One AI`

---

## Timestamped Storyboard & Component Mapping

| Time | Visual / B-Roll (Spatial Glass Primitive + Cue Binding) | Spoken Line | On-Screen Text |
| :--- | :--- | :--- | :--- |
| 0:00–0:03 | `SpatialBackdrop("studio")` + `GradientSweepText` (`cue("five")`) snapping into `ConstructionGridReveal` locking official `wylth-logo-alpha.png` (`cue("AI.")`). | Replace five messy back-office tools with one AI. | **TITLE:** Five Tools → One AI |
| 0:03–0:07 | `SpatialUIWindow` tilted `perspective(1400px)` showing disconnected Excel, WhatsApp, and exchange tabs, wiped by full-bleed `CobaltInterstitial` (`cue("logins")`). | Ditch messy Excel sheets, manual WhatsApp reminders, and separate logins. | One AI Wealth OS |
| 0:07–0:13 | `CursorZoomInteraction` over harvested `Place Order` screen (`web-asset-06.png`): hand cursor clicks `"Preview"` (`cue("cart")`), zooming `1.38x` onto live **LTCG / STCG Tax Impact** & **XIRR Preview** popover (`cue("tax")`). | Place BSE, NSE, and MFU orders in one cart with tax previews. | Unified Order Cart |
| 0:13–0:18 | `AiVoiceOrbWaveform` glossy cobalt sphere (`cue("12,000")`) with mirrored waveform bars and frosted gradient pill typing `"Compare 12,000+ schemes & portfolio overlap"` above zoomed `Research 360` (`web-asset-07.png`). | Spot overlap across 12,000+ schemes and generate client pitch decks fast. | Research 360 · AI Pitch Decks |
| 0:18–0:24 | Hard cut to `SpatialBackdrop("dark")` (`#000000` + cobalt floor halo) + `DarkLaserScanCard`: `#3B82F6` horizontal laser beam sweeps top-to-bottom (`cue("redeem")` → `cue("scores")`), flipping row status to `87/100 High Redemption Risk`. | Catch clients likely to redeem early with zero-to-hundred AI churn scores. | 0–100 AI Churn Score |
| 0:24–0:29 | `SpatialUIWindow` + `CursorZoomInteraction` inside `Your Brand Wealth` white-label app: cursor flips `Loan Against MF` toggle ON (`cue("Loans")`) beside Mutual Funds, Bonds, FDs, Pre-IPO, and Insurance tiles. | Offer Loans Against Mutual Funds without breaking compounding on your branded app. | LAMF · Your Branded App |
| 0:29–0:34 | `BentoAnalyticsCard` over dark cobalt glow (`cue("ours")`): renders hero **`~₹10,000`** (`/ yr flat · Not AUM-linked`), rounded cobalt bars, donut chart, and `Platform: Ours · Clients: Yours` pills (`cue("thousand")`). | The platform is ours. The clients are yours. Ten thousand rupees flat yearly. | Platform: Ours · Clients: Yours |
| 0:34–0:38 | Return to `SpatialBackdrop("studio")` + `ConstructionGridReveal` (`Wylth®` logo) + gradient `Book a demo` pill clicked by hand cursor above `wylth.com` (`cue("wylth.com")`). | Stop doing back-office work. Book a demo at wylth.com. | `Book a demo → wylth.com` |

---

## Hybrid Image Generation (`Nano Banana` / `image-generator`) Guidance for v2
- **Keep as Pure React/SVG:** `GradientSweepText`, `ConstructionGridReveal` dashed Figma guides, `CursorZoomInteraction` popovers, `DarkLaserScanCard` rows/beam, and `BentoAnalyticsCard` bar/donut charts (guaranteed pixel-crisp zoom & word-cue sync).
- **Optional High-Craft Nano Banana Assets (Text-Free Only):**
  1. Custom glossy 3D glass sphere render for `AiVoiceOrbWaveform` (isolated on `#FFFFFF` / transparent, zero text).
  2. Clean editorial Indian MFD portrait cutout for a social/proof tile inside `BentoAnalyticsCard` (modeled on the lifestyle proof tile in `video_1.mp4` `sec_26.png`), avoiding any AI-generated text or dashboards.
