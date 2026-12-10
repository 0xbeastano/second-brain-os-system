# Reel QA Audit Report (SaaS Explainer) — PASS

**Target File:** `outputs/saas-explainer-script.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Audit Checklist Summary

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `102 words` across all 6 spoken rows | **PASS** |
| Duration | 30–45s | `0:00–0:40` (40 seconds; ~2.55 words/sec) | **PASS** |
| 3-Hook Alignment & Bike Method Rules | Spoken ≤12w, Title ≤6w, 1:1 Title/Spoken match, split-screen contrast (0 generic B-roll) | Spoken & Title Text match 1:1 (`Still juggling five tools?`, 4 words); split-screen 5-tools vs. slot-wheel + orbital collapse | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | Every feature, number (`0 to 100`, `12,000+`, `~₹10,000`), and platform traced to `wiki/` & `context/` | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | Flags *likely* redemptions, *previews* tax/XIRR, zero return/AUM/retention guarantees | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice, short punchy sentences, 0 banned buzzwords, CTA `"Book a demo at wylth.com."` | **PASS** |

---

## Claim-by-Claim Verification
- `"Stop switching between Excel sheets, WhatsApp, BSE Star MF, NSE MF, and MFU."` -> Grounded in `context/mfd-avatar-pain-points.md`. **(PASS)**
- `"Wylth connects everything in one clean workspace."` -> Grounded in `wiki/index.md` & `context/about-wylth.md`. **(PASS)**
- `"Wylth AI scores every client 0 to 100 to flag likely redemptions early."` -> Grounded in `wiki/client-churn-predictor.md`. **(PASS)**
- `"Offer Loans Against Mutual Funds instead, so clients get cash without breaking compounding."` -> Grounded in `wiki/white-label-multi-asset.md`. **(PASS)**
- `"Place orders in one cart with live LTCG, STCG, and XIRR previews."` -> Grounded in `wiki/place-order-2.md`. **(PASS)**
- `"Screen 12,000+ schemes, check fund overlap, and run follow-ups from your own branded app."` -> Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md`. **(PASS)**
- `"You pay about ₹10,000 a year flat, never a cut of your AUM."` -> Grounded in `context/about-wylth.md`. **(PASS)**
- `"The platform is ours. The clients are yours."` & `"Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md`. **(PASS)**
