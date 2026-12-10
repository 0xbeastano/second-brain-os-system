# Reel QA Audit Report — Stop Paying AUM Software Fees (Editorial 3D Tactile)

**Target File:** `outputs/reel-editorial-3d-roi.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Final Audit Checklist — **PASS**

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `87` whitespace words across Beats 1–7 (`12 + 14 + 14 + 12 + 12 + 13 + 10`) | **PASS** |
| Duration | 30–45s | `0:00–0:37` target window (`30fps` audio-locked) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | Spoken: 12/12w; Title Text: 5/6w (`Stop Paying AUM Software Fees`, Beat 1 only, separate from captions); Visual: 3D editorial slab + `#D9FF3F` marker sweep on `*AUM*` | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | Every claim traced below; `87 / 100` visual example explicitly framed as sample within `0–100` scale | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or zero-churn promises | Zero return guarantees, zero zero-churn claims, zero invented execution speeds | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice throughout, punchy sentences, `0` banned buzzwords, exact CTA `"Book a demo at wylth.com."` | **PASS** |

---

## Claim-by-Claim Verification
- `"trapping you in five apps"` -> Grounded in `context/mfd-avatar-pain-points.md` (juggling 5+ disconnected tools) (**PASS**)
- `"Wylth unifies BSE, NSE, and MFU orders in one cart with live tax previews"` -> Grounded in `wiki/place-order-2.md` (**PASS**)
- `"Its AI scores churn risk from zero to hundred before clients redeem"` -> Grounded in `wiki/client-churn-predictor.md` (**PASS**)
- `"Screen 12,000+ schemes and launch your own branded app across six assets"` -> Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md` (Mutual Funds, Bonds, FDs, Pre-IPO, Insurance, LAMF) (**PASS**)
- `"The platform is ours. The clients are yours. About ten thousand rupees flat. Zero share of your AUM. Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md` (~₹10,000/yr flat, not AUM-linked, exact CTA) (**PASS**)

### Final Verdict
**PASS** — Approved for `scripts/auto_produce_reel.py`.
