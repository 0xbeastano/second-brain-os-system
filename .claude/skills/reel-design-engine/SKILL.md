---
name: reel-design-engine
description: Semantic color psychology and 3 complete visual design systems (S1 Obsidian Private Wealth, S2 Ivory Advisory, S3 Sovereign Pulse) for 1080x1920 Wylth explainer reels, including exact HEX tokens, font pairings, safe zones, 4px @y260 progress bar, and series consistency rules.
---

# ReelDesign Engine (`WYLTH_REELDESIGN_ENGINE_SPEC_V1`)

Use this skill whenever designing, restyling, or auditing the color system, typography, semantic accents, and scene-by-scene mood arc of a **1080x1920, 30fps Wylth explainer reel**.

---

## 1. Semantic Color Psychology (Every Color Has One Job)

| Semantic Role | S1 (`obsidian_jarvis` - Recommended) | S2 (`ivory_advisory`) | S3 (`sovereign_pulse`) | Psychological Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Neutral Base** | `#0B0E14` -> `#0F141E` (`160deg`), cards `#151B28` | `#F7F6F2` warm ivory, cards `#FCFBF9` | `#132238` -> `#0A1118` radial, glass `rgba(22,36,51,0.85)` | Institutional stability, low Android OLED/LCD glare |
| **Problem / Pain** | `#E5484D` fill / `#F87171` text (`6.2:1`) | `#DC2626` (`4.7:1`) | `#F43F5E` (`5.2:1`) | Loss aversion (AUM drain, silent redemptions, % fee cut) |
| **Solution / Compounding** | `#22C55E` fill / `#4ADE80` text (`9.8:1`) | `#15803D` (`5.0:1`) | `#10B981` (`7.8:1`) | Wealth compounding & retention (**never** use for fees/prices) |
| **Highlight / Key Pricing** | `#C8A96A` Champagne Gold (`8.5:1`) | `#B45309` Warm Amber (`4.9:1`) | `#F59E0B` (`9.2:1`) | Wealth authority & flat pricing clarity (`~₹10,000/yr`) |
| **Tech / AI Scanning** | `#3B82F6` Institutional Blue (`5.4:1`) | `#0D9488` Calm Teal | `#8B5CF6` Electric Violet (`5.3:1`) | AI churn scoring, live portfolio radar & workflow sync |
| **CTA Conversion** | `#C8A96A` fill / `#0B0E14` ink (`8.5:1`) | `#0F4C81` Navy fill / `#FCFBF9` ink (`8.5:1`) | `#F97316` Orange fill / `#0A1118` ink (`7.9:1`) | High-contrast action trigger at closing `wylth.com` beat |

### Hard Color Discipline Rules
1. **No Decorative-Only Colors:** Every accent maps strictly to Problem, Solution, Highlight/Pricing, Tech/AI, or CTA.
2. **Never Use Green for Fees or Costs:** Pricing (`~₹10,000/yr flat`) uses `#C8A96A` (S1), `#B45309` (S2), or `#F59E0B` (S3) — green stays strictly on positive compounding/retention outcomes.
3. **Never Use Gold/Highlight for Errors:** Alerts and AUM leaks strictly use the Problem red/coral tokens.
4. **Single-Polarity Cards (Zero White Flashes):** Dark series (`S1`, `S3`) keep every card in dark obsidian/slate (`#151B28` / `#131822` or `rgba(22,36,51,0.85)`) with `1px solid rgba(255,255,255,0.08)` instead of flashing `#FFFFFF` cards mid-reel.
5. **Global Progress & Safe Zones (`1080x1920`, `30fps`):**
   - Top dead zone `0–288px` (`15%`) -> Global `4px` progress bar at `@y260px` (`width: 920px; left: 80px`), scene eyebrows at `@y300px`.
   - Hook Frame 0 (`y340px`): 3–5 word headline above one primary visual card (`border-radius: 28px`, `padding: 40px`).
   - Captions: `bottom: 520px; left: 80px; right: 130px` (`~72%Y`, active word `#C8A96A` / theme CTA at `scale: 1.06`, `opacity: 1` across full chunk).
   - Closing CTA: Uniform `wylth.com` + `Book a demo` CTA badge positioned cleanly above captions (`~y1120px`).

---

## 2. The 3 Complete Visual Systems (`build_hyperframes_reel.py`)

### S1 (Recommended): Obsidian Private Wealth (`obsidian_jarvis`)
- **Backgrounds:** `linear-gradient(160deg, #0B0E14 0%, #0F141E 60%, #0B0E14 100%)`, secondary `#111622`, subtle `24px` dot-matrix (`rgba(255,255,255,0.03)`) + `2%` film grain, top-right subtle gold ambient glow (`rgba(200,169,106,0.08)`).
- **Cards:** `#151B28` / `#131822`, `1px solid rgba(255,255,255,0.08)`, `border-radius: 28px`, `0 24px 64px rgba(0,0,0,0.55)`.
- **Typography:** `Plus Jakarta Sans` (`700`/`800`, `-0.025em`) display, `Inter` (`500`/`600`) body & captions, `JetBrains Mono` (`700 tabular-nums`) numbers/gauges. Contrast: `#F4F6FA/#0B0E14 = 18.0:1`, `#9CA8BC/#151B28 = 7.2:1`, `#C8A96A/#0B0E14 = 8.5:1`.

### S2: Ivory Advisory (`ivory_advisory`)
- **Backgrounds:** `#F7F6F2` warm ivory (`#ECEAE3` secondary) with `32px` architectural grid (`rgba(15,23,42,0.035)`).
- **Cards:** `#FCFBF9`, `1px solid #E2E0D8`, `border-radius: 24px`, `0 20px 48px rgba(15,23,42,0.08)`.
- **Typography:** `DM Sans` (`700`) headings, `Inter` (`500`/`600`) body & captions, `IBM Plex Mono` (`600 tabular-nums`) ledgers. Highlights use `#DBEAFE` bar sweep + `#0F4C81` ink (`8.2:1`).

### S3: Sovereign Pulse (`sovereign_pulse`)
- **Backgrounds:** `radial-gradient(circle at 50% 12%, #132238 0%, #0A1118 75%)`, secondary `#0E1722` with `4%` diagonal micro-mesh and `20%` edge vignette.
- **Cards:** `rgba(22,36,51,0.85)`, `backdrop-filter: blur(16px)`, `1px solid rgba(148,163,184,0.16)`, `border-radius: 26px`.
- **Typography:** `Space Grotesk` (`700`) display/metrics + `Plus Jakarta Sans` (`500`/`700`) body & captions; progress bar gradient `#8B5CF6 -> #F97316`.

---

## 3. Compact Brand Kit & AI Background Prompt

- **Compact S1 Brand Kit:** `BG:#0B0E14->#0F141E(160deg)|BG2:#111622|Card:#151B28|Border:rgba(255,255,255,0.08)|R:28px|Txt1:#F4F6FA|Txt2:#9CA8BC|Prob:#E5484D/#F87171|Sol:#22C55E/#4ADE80|Gold/CTA:#C8A96A(txt:#0B0E14)|AI:#3B82F6|Fonts:Plus Jakarta Sans(700/800),Inter(500/600),JetBrains Mono(700 tabular)|Progress:4px @y260|Safe:T>=288,Cap@bot520,R>=130`
- **AI Texture Plate Prompt (if matte backdrop is needed):** `"Minimalist dark obsidian fintech background, deep charcoal navy #0B0E14 with a soft subtle champagne gold #C8A96A ambient light glow in the top right corner and faint deep navy #111622 gradient at bottom left, ultra-subtle micro dot grid texture, institutional private wealth aesthetic like Linear and CRED, clean negative space in the center for UI cards, no text, no icons, no clutter --ar 9:16 --stylize 150"`
