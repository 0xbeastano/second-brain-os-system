# Reel QA Audit Report — Client Churn Predictor + LAMF Retention

**Target File:** `outputs/reel-churn-lamf.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/client-churn-predictor.md`, `wiki/white-label-multi-asset.md`, `wiki/place-order-2.md`, `wiki/research-360.md`.

---

## Final Audit Checklist — **PASS**

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `97` whitespace words across Beats 1–8 (`10 + 11 + 13 + 13 + 12 + 12 + 14 + 12`) | **PASS** |
| Duration | 30–45s | `0:00–0:39` target window (`30fps` audio-locked) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w (1:1 match), Visual + Single Subject/Question aligned | Spoken: `10/12w`; Title Text: `5/6w` (`Who is about to redeem?`, Beat 1 only, 1:1 Spoken match, separate from captions); Visual: Construction-grid snap over Wylth UI + capability pills | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | Zero accuracy percentages, zero LAMF interest/LTV rates, zero invented asset classes or timelines | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or zero-churn promises | Zero return guarantees, zero automatic retention guarantees | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice throughout, punchy 5th-grade sentences, `0` banned buzzwords, CTA `"Book a demo at wylth.com."` | **PASS** |

---

### Claim-by-Claim Verification
- `"Who is about to redeem? Spot exit risks before withdrawal."` -> Grounded in `wiki/client-churn-predictor.md` (**PASS**)
- `"Silent redemptions hurt AUM when you find out after money leaves."` -> Grounded in `context/mfd-avatar-pain-points.md` & `wiki/client-churn-predictor.md` (**PASS**)
- `"Wylth AI scores every client zero to hundred to flag likely redemptions early."` -> Grounded in `wiki/client-churn-predictor.md` (**PASS**)
- `"Offer loans against mutual funds instead, giving cash without breaking their long-term compounding."` -> Grounded in `wiki/white-label-multi-asset.md` (**PASS**)
- `"Check live tax impact and execute across BSE, NSE, and MFU together."` -> Grounded in `wiki/place-order-2.md` (**PASS**)
- `"Follow up inside built-in WhatsApp CRM and serve clients on your app."` -> Grounded in `wiki/white-label-multi-asset.md` (**PASS**)
- `"The platform is ours. The clients are yours. About ten thousand rupees a year. Keep client wealth compounding under your brand. Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md` & `wiki/white-label-multi-asset.md` (**PASS**)

### Final Verdict
**PASS** — Approved for `scripts/auto_produce_reel.py`.
