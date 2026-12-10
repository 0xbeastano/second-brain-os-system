# Reel QA Audit Report — Flat Pricing & AUM-Linked Fee Trap (`obsidian_jarvis`)

**Target File:** `outputs/reel-aum-trap-obsidian_jarvis.md`  
**Audit Skill:** `.agents/skills/reel-qa-audit/SKILL.md`  
**References Checked:** `context/about-wylth.md`, `context/mfd-avatar-pain-points.md`, `context/voice-and-style.md`, `references/kallaway-3-hooks-framework.md`, `wiki/index.md`, `wiki/place-order-2.md`, `wiki/client-churn-predictor.md`, `wiki/research-360.md`, `wiki/white-label-multi-asset.md`.

---

## Final Audit Checklist — **PASS**

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | `98` whitespace words across Beats 1–9 (`6 + 10 + 10 + 13 + 12 + 12 + 12 + 13 + 10`) | **PASS** |
| Duration | 30–45s | `0:00–0:39` target window (`9` beats @ `30fps`, `obsidian_jarvis`) | **PASS** |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w (1:1 match), Visual + Single Subject/Question aligned | Spoken: `6/12w`; Title Text: `6/6w` (`Why split your AUM with software?`, Beat 1 only, 1:1 Spoken match, separate from captions); Visual: Construction grid snap on `#02040A` void | **PASS** |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | Zero invented ROI percentages, zero competitor claims, zero unverified LAMF rates, zero free-tier promises | **PASS** |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM growth, or zero-churn promises | Framed strictly as scoring/preview/flat pricing mechanics | **PASS** |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | Active voice throughout, punchy 5th-grade lines, `0` banned buzzwords, CTA `"Book a demo at wylth.com."` | **PASS** |

---

### Claim-by-Claim Verification
- `"Why split your AUM with software? AUM-linked pricing charges you more whenever your client wealth grows."` -> Grounded in `context/about-wylth.md` (*Not AUM-linked: Wylth does not take a percentage cut of your AUM*) (**PASS**)
- `"Wylth AI scores client churn zero to hundred before silent exits hurt AUM."` -> Grounded in `wiki/client-churn-predictor.md` & `context/mfd-avatar-pain-points.md` (**PASS**)
- `"Offer loans against mutual funds so client cash needs keep wealth compounding."` -> Grounded in `wiki/white-label-multi-asset.md` (**PASS**)
- `"Execute BSE, NSE, and MFU orders together with live tax impact previews."` -> Grounded in `wiki/place-order-2.md` (**PASS**)
- `"Screen 12,000+ schemes and run six assets on your own branded app."` -> Grounded in `wiki/research-360.md` & `wiki/white-label-multi-asset.md` (**PASS**)
- `"The platform is ours. The clients are yours. About ten thousand rupees flat. Never pay an AUM cut. Book a demo at wylth.com."` -> Grounded in `context/about-wylth.md` (**PASS**)

### Final Verdict
**PASS** — Approved for `30fps` `obsidian_jarvis` HyperFrames render (`Export/wylth-aum-trap-obsidian_jarvis.mp4`).
