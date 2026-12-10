# Reel QA Audit Report — Beat Big Wealth Firms Solo

**Target File:** `outputs/reel-beat-big-firms.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Pass 1 Findings (Flagged & Auto-Fixed Before Finalization)

The initial concept draft contained 4 claims not explicitly documented in `wiki/` or `context/`:
1. **Beat 2 (`"slow PDFs"`):** Replaced with `context/mfd-avatar-pain-points.md`-grounded pain (`"only sell mutual funds and manual Excel sheets"`).
2. **Beat 3 (`"fifteen products"` / `15 Products · 1 Login`):** Violated `wiki/white-label-multi-asset.md` *"Do not claim asset classes beyond Mutual Funds, Bonds, FDs, Pre-IPO, Insurance, and LAMF unless added here."* Fixed to the exact 6 documented asset classes (`"mutual funds, bonds, FDs, Pre-IPO, insurance, and loans"` / `6 Assets · One Platform`).
3. **Beat 5 (`"in minutes"` / `"Instant Pitch Decks"`):** `wiki/white-label-multi-asset.md` states *"Create AI pitch decks without spending hours in slides."* Replaced unverified timeframe with `"build client pitch decks fast"` / `AI Churn + AI Pitch Decks`.
4. **Beat 6 (`"track brokerage automatically"`):** Not documented in `wiki/`. Replaced with documented `wiki/research-360.md` capability (`"check fund overlap"`).

---

## Pass 2 Final Audit Checklist — **PASS**

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `95` whitespace words across Beats 1–8 (`11 + 12 + 11 + 13 + 13 + 12 + 13 + 10`) | **PASS** |
| Duration | 30–45s | `0:00–0:39` target window (`30fps` audio-locked) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | Spoken: 11/12w; Title Text: 5/6w (`Beat Big Wealth Firms Solo`, Beat 1 only, separate from captions); Visual: Solo MFD hub surrounded by 6 asset + AI capabilities | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | Every claim verified below; zero unverified product counts, timeframes, or features remain | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | Zero return guarantees, zero zero-churn claims, zero unverified speeds | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice throughout, punchy 5th-grade sentences, `0` banned buzzwords, exact CTA `"Book a demo at wylth.com."` | **PASS** |

---

### Claim-by-Claim Verification (Final Revised Script)
- `"only sell mutual funds and manual Excel sheets"` -> Grounded in `context/mfd-avatar-pain-points.md` (**PASS**)
- `"Wylth gives you mutual funds, bonds, FDs, Pre-IPO, insurance, and loans"` -> Grounded in `wiki/white-label-multi-asset.md` (**PASS**)
- `"Run BSE, NSE, and MFU orders in one cart with live tax previews"` -> Grounded in `wiki/place-order-2.md` (**PASS**)
- `"Let Wylth AI flag churn risks early and build client pitch decks fast"` -> Grounded in `wiki/client-churn-predictor.md` & `wiki/white-label-multi-asset.md` (**PASS**)
- `"Screen 12,000+ schemes, check fund overlap, and launch your own branded app"` -> Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md` (**PASS**)
- `"The platform is ours. The clients are yours. About ten thousand rupees flat. Zero share of your AUM. Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md` (**PASS**)

### Final Verdict
**PASS** — Approved for `scripts/run_reel_pipeline.py`.
