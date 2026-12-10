# Reel QA Audit Report — PASS

**Target File:** `outputs/reel-v1.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Audit Checklist Summary

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `104 words` across all 6 spoken rows | **PASS** |
| Duration | 30–45s | `0:00–0:40` (40 seconds; ~2.60 words/sec) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | Spoken Hook: 11/12w; Title Text: 5/6w (`5 Tools Into 1 OS`, separate from captions); Negative-space canvas above bottom-framed creator; all 3 align on 5-tools-to-1-OS | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | All 10 factual claims verified against `wiki/` and `context/`; 0 `Do not claim` violations | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | Flags *likely* redemptions, *previews* tax/XIRR; zero return/AUM/churn guarantees | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice throughout, short 5th-grade sentences, 0 banned buzzwords, CTA `"Book a demo at wylth.com."` | **PASS** |

---

## Claim-by-Claim Verification

- `"You jump from Excel sheets to WhatsApp, then switch logins across BSE Star MF, NSE MF, and MFU."` -> Grounded in `context/mfd-avatar-pain-points.md` ("Excel sheets for reporting, WhatsApp for manual client follow-ups, and separate logins for BSE Star MF, NSE MF, and MFU"). **(PASS)**
- `"Wylth puts all three in one cart."` -> Grounded in `wiki/place-order-2.md` ("Place mutual fund orders across BSE Star MF, NSE MF, and MFU from a single cart"). **(PASS)**
- `"Preview LTCG, STCG, and XIRR live."` -> Grounded in `wiki/place-order-2.md` ("Live LTCG/STCG Tax Impact Preview" & "Live XIRR Preview"). **(PASS)**
- `"Screen 12,000+ schemes and check fund overlap fast."` -> Grounded in `wiki/research-360.md` ("12,000+ Scheme Screener" & "Check fund overlap across a client's portfolio in seconds"). **(PASS)**
- `"Wylth AI scores every client 0 to 100 to flag likely redemptions early."` -> Grounded in `wiki/client-churn-predictor.md` ("Wylth AI scores every client from 0 to 100 to flag likely redemptions before they happen"). **(PASS)**
- `"You also get your own branded mobile app, WhatsApp CRM, and Loans Against Mutual Funds."` -> Grounded in `wiki/white-label-multi-asset.md` ("Branded MFD Mobile App", "Built-in WhatsApp / Email CRM", "Loans Against Mutual Funds (LAMF)"). **(PASS)**
- `"You pay about ₹10,000 a year flat, never a cut of your AUM."` -> Grounded in `context/about-wylth.md` ("~₹10,000/year flat pricing", "Not AUM-linked", "Wylth does not take a percentage cut of your AUM"). **(PASS)**
- `"The platform is ours. The clients are yours."` -> Grounded in `context/about-wylth.md` & `wiki/white-label-multi-asset.md`. **(PASS)**
- `"Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md`. **(PASS)**

---

## Pre-Final Fix Applied During Pipeline
- During initial word-count verification on `outputs/reel-v1.md`, the header count read `103 words` while the programmatic count of the `Spoken Line` column was `104 words`. Updated the header in `outputs/reel-v1.md` to `104 words` before issuing this final **PASS** report.

## Final Decision
**PASS** — `outputs/reel-v1.md` passes all 6 checks and is approved for production.
