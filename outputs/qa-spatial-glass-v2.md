# Reel QA Audit Report (`outputs/reel-spatial-glass-v2.md`) — PASS

**Target File:** `outputs/reel-spatial-glass-v2.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Audit Checklist Summary

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `86` whitespace / `90` dash-and-hyphen-split words across 8 rows | **PASS** |
| Duration | 30–45s | `0:00–0:38` (38s target runtime; ~2.3–2.4 words/sec) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | Spoken Hook: 9/12w (`"Replace five messy back-office tools with one AI."` / 10 split); Title Text Hook: 4/6w (`Five Tools → One AI`, separate from captions, mirrors Spoken Hook phrasing); Visual: `GradientSweepText` + `ConstructionGridReveal` locking Wylth logo inside Figma selection guides | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | All claims traced to `wiki/` and `context/` (`5` tools, Excel/WhatsApp/exchange logins, BSE/NSE/MFU one cart + tax previews, `12,000+` schemes overlap, AI pitch decks, `0–100` churn scores, LAMF without breaking compounding, branded app, `~₹10,000/yr` flat, `"The platform is ours. The clients are yours."`) | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | Flags clients *likely* to redeem early, *previews* tax impact, zero return/AUM/retention guarantees | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active verbs (`Replace`, `Ditch`, `Place`, `Spot`, `Catch`, `Offer`, `Book`), 5th-grade readability, `0` banned buzzwords, CTA `"Book a demo at wylth.com."` | **PASS** |

---

## Claim-by-Claim Verification

- `"Replace five messy back-office tools with one AI."` → Grounded in `context/mfd-avatar-pain-points.md` & `context/about-wylth.md`. **(PASS)**
- `"Ditch messy Excel sheets, manual WhatsApp reminders, and separate logins."` → Grounded in `context/mfd-avatar-pain-points.md` ("Excel reporting, WhatsApp follow-ups, separate BSE/NSE/MFU logins"). **(PASS)**
- `"Place BSE, NSE, and MFU orders in one cart with tax previews."` → Grounded in `wiki/place-order-2.md` (BSE Star MF, NSE MF, MFU; live LTCG/STCG & XIRR preview). **(PASS)**
- `"Spot overlap across 12,000+ schemes and generate client pitch decks fast."` → Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md`. **(PASS)**
- `"Catch clients likely to redeem early with zero-to-hundred AI churn scores."` → Grounded in `wiki/client-churn-predictor.md` ("scores every client on a 0–100 scale to flag likely redemptions"). **(PASS)**
- `"Offer Loans Against Mutual Funds without breaking compounding on your branded app."` → Grounded in `wiki/white-label-multi-asset.md`. **(PASS)**
- `"The platform is ours. The clients are yours. Ten thousand rupees flat yearly."` → Grounded in `context/about-wylth.md` (~₹10,000/year flat pricing, not AUM-linked). **(PASS)**
- `"Stop doing back-office work. Book a demo at wylth.com."` → Grounded in `context/about-wylth.md`. **(PASS)**

## Final Decision
**PASS** — `outputs/reel-spatial-glass-v2.md` passes all 6 `reel-qa-audit` checks.
