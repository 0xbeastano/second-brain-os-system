---
name: reel-qa-audit
description: Mandatory QA gate that verifies Wylth reel scripts for spoken word count (85-110), duration (30-45s), 3-hook alignment, zero ungrounded claims, zero guaranteed outcomes, and voice rules, outputting a Pass/Fail QA report.
---

# Reel QA Audit Skill (Mandatory Final Gate)

Per `AGENTS.md`, **no Wylth reel script may be finalized without passing this audit**. Run every check below rigorously—do not rubber-stamp a draft.

## Required Inputs to Load First
1. Read `context/about-wylth.md` and `context/voice-and-style.md`.
2. Read `references/kallaway-3-hooks-framework.md`.
3. Read every `wiki/*.md` page referenced by (or relevant to) the script, paying special attention to each page's **`Script-safe claims`** and **`Do not claim`** sections.

## Audit Checklist (Every Check Must Pass)

1. **Spoken Word Count (85–110 words):**
   - Count every word in the `Spoken Line` column only.
   - Must be **≥ 85** and **≤ 110** words. State the exact count.
2. **Duration (30–45 seconds):**
   - Check the storyboard timestamps start at `0:00` and end between `0:30` and `0:45`.
   - Confirm pacing is realistic (~2.3–2.8 words/second) with no rushed segments.
3. **3-Hook Alignment (0–3s):**
   - Spoken Hook is **≤ 12 words**.
   - Dedicated Title Text Hook is **≤ 6 words**, separated from captions, and **matches the Spoken Hook phrasing 1:1**.
   - Visual Hook uses negative-space canvas above a bottom-framed creator or stark split-screen UI contrast (zero generic B-roll like "late-night desk" or "single growth line").
   - Visual + Spoken + Title Text align on **one Single Subject** and **one Single Question** (passes Kallaway's 4-question playback audit).
4. **Zero Ungrounded Claims (`wiki/` & `context/` Check):**
   - Map every factual claim, feature name, number, and integration in the script to an explicit line in `wiki/` or `context/`.
   - Flag any invented metric, missing disclaimer, or violation of a `Do not claim` rule.
5. **Zero Guaranteed Outcomes:**
   - Verify no promises of guaranteed returns, guaranteed AUM growth, zero redemptions, or instant approvals.
6. **Voice, Reading Level & Buzzword Check:**
   - Active voice throughout.
   - 5th-grade reading level in spoken lines (short words, short sentences).
   - Zero corporate buzzwords (*synergy, leverage, seamless, holistic, empower, revolutionize, cutting-edge, game-changer, next-gen, ecosystem, robust, unlock, streamline, elevate*).
   - Correct CTA (`"Book a demo at wylth.com"`).

## Output Format

Return a structured Pass/Fail QA Report:

```markdown
## Reel QA Audit Report — [PASS / FAIL]

| Check | Requirement | Observed | Status |
| :--- | :--- | :--- | :--- |
| Spoken Word Count | 85–110 words | [X words] | PASS / FAIL |
| Duration | 30–45s | [0:00–0:XX] | PASS / FAIL |
| 3-Hook Alignment | Spoken ≤12w, Title ≤6w, Visual + Single Subject/Question aligned | [Summary] | PASS / FAIL |
| Grounded Claims | 100% traced to `wiki/` & `context/`, zero `Do not claim` violations | [Summary] | PASS / FAIL |
| Zero Guaranteed Outcomes | No guaranteed returns, AUM, or churn promises | [Summary] | PASS / FAIL |
| Voice & Buzzwords | Active voice, 5th-grade level, 0 banned buzzwords, valid CTA | [Summary] | PASS / FAIL |

### Claim-by-Claim Verification
- "[Claim from script]" -> Grounded in `[file.md]` (PASS) / Ungrounded (FAIL)

### Required Fixes (if FAIL)
- [Exact line-level fix instructions]
```

If any single check is **FAIL**, fix the script and re-run `reel-qa-audit` until the report reads **PASS** across all rows.
