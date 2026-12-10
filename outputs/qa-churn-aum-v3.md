# Reel QA Audit Report (V3 — Silent Churn & AUM Fee Trap) — PASS

**Target File:** `outputs/reel-churn-aum-v3.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md` & `.agents/skills/spatial-glass-motion/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/client-churn-predictor.md`, `wiki/white-label-multi-asset.md`, `wiki/place-order-2.md`, `wiki/research-360.md`.

---

## Audit Checklist Summary

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `97` whitespace words / `99` `\w+` tokens across all 8 rows | **PASS** |
| Duration | 30–45s | `0:00–0:37` (`36.3s`, `1089 frames @ 30fps` verified in `timeline-v3.json`) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | Spoken Hook: 11/12w (`"Why do mutual fund distributors lose their best clients without warning?"`); Title Text: 5/6w (`Losing Best Clients Without Warning?`, Beat 1 only, separate from captions); Visual: `ConstructionGridReveal` + crimson `87/100` exit alert | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | All claims traced verbatim to `wiki/` and `context/` (`0–100` churn score flagging likely exits early, LAMF keeping wealth compounding, `BSE/NSE/MFU` 1 cart + live LTCG/STCG & XIRR preview, `12,000+` schemes, branded multi-asset app, *"The platform is ours. The clients are yours."*, `~₹10,000/yr` flat non-AUM pricing, `"Book a demo at wylth.com."`); zero invented rupee amounts on UI cards | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | Flags exit risks *early*, offers LAMF to preserve compounding, *previews* tax impact—zero guaranteed returns or zero-churn promises | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice across every sentence, conversational 5th-grade wording, `0` banned buzzwords, verified CTA `"Book a demo at wylth.com."` | **PASS** |

---

## Claim-by-Claim Verification

- `"Why do mutual fund distributors lose their best clients without warning?"` -> Grounded in `context/mfd-avatar-pain-points.md`. **(PASS)**
- `"By the time a redemption hits, it is already too late."` -> Grounded in `wiki/client-churn-predictor.md`. **(PASS)**
- `"Wylth AI scores every client from zero to hundred to flag exit risks early."` -> Grounded in `wiki/client-churn-predictor.md`. **(PASS)**
- `"Offer a loan against mutual funds instead, so their wealth keeps compounding."` -> Grounded in `wiki/white-label-multi-asset.md` (LAMF). **(PASS)**
- `"Run BSE, NSE, and MFU orders in one cart with live tax previews."` -> Grounded in `wiki/place-order-2.md`. **(PASS)**
- `"Screen 12,000+ schemes and give clients your own branded multi-asset app."` -> Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md`. **(PASS)**
- `"The platform is ours. The clients are yours. About ten thousand rupees flat."` -> Grounded in `context/about-wylth.md`. **(PASS)**
- `"Never pay a share of your AUM. Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md`. **(PASS)**

## Final Decision
**PASS** — `outputs/reel-churn-aum-v3.md` passes every `reel-qa-audit` check and renders purely through `spatial-glass-motion` components + `wylth.com` UI assets.
