# Wylth Reel — After Effects–Grade Kinetic Motion Directive

- **Source Script (QA-Passed):** `outputs/reel-final.md` (`outputs/qa-final.md` = PASS, 104 spoken words, 40s)
- **Director Skill:** `.agents/skills/kinetic-motion-director/SKILL.md`
- **Target Format:** 1080×1920 Vertical • 60fps • Continuous Camera Motion + Motion Blur + Glassmorphism + SFX Track

---

## Scene 1: 3-Hook Slam (`0:00–0:03` | Duration: `3.0s`)
- **Timestamp & Duration:** `0:00–0:03` (`3.0s` total; 0.4s card slam + 2.6s continuous drift)
- **Visual Composition:** Bottom-third creator cutout (`z=30`) rim-lit with `#00E5A3` neon outer glow over a deep `#070C18` parallax grid (`z=0`). Above in negative space (`z=20`), a split-depth glassmorphic comparison: Left frosted card (`#0F172A` 78% alpha, `backdrop-filter: blur(18px)`, `1px solid #F43F5E`) shows `Example: ₹8,00,000 Surprise Exit`; Right frosted card (`1px solid #00E5A3`) shows `Wylth AI: 88/100 Alert`.
- **Kinetic Motion & AE Keyframes:**
  - Camera: Continuous `100% -> 108%` push-in + `±1.2°` damped micro-shake at `0:00.25` impact.
  - Left card slams from `X: -650 -> 0` using `easeOutBack(overshoot=1.4)` with directional horizontal motion blur (`180°` shutter).
  - Right card springs up from `Y: +420 -> 0` (`easeOutExpo`), live counter ticks `40 -> 88` in `0.45s`.
- **Kinetic Typography & Text FX:**
  - Top Title Hook (1:1 with Spoken Hook): **`Who's about to redeem?`** — Bold Impact / Inter Black (`76px`), tilted `-3°`, `#FFFFFF` with `4px #000000` stroke, subtle 3D bevel, soft `#00E5A3` outer glow, with **`redeem?`** flashing `#D9FF00` -> `#00E5A3` on beat (`easeOutBack` scale `0.65 -> 1.08 -> 1.0`).
- **Audio & Sound Design:** Sub-bass thud (`60Hz` drop) on Left card impact + high-pitched digital alert chime on `88/100` lock + sharp riser sweep into `0:03`.
- **Spoken Voiceover:** `"Who's about to redeem?"`

---

## Scene 2: Surprise Exit Whip-Pan (`0:03–0:06` | Duration: `3.0s`)
- **Timestamp & Duration:** `0:03–0:06` (`3.0s`)
- **Visual Composition:** Camera whip-pans left to isolate the red glassmorphic exit notice (`-₹8,00,000` red border `#F43F5E`, inner red glow, floating red alert badges) in foreground depth over blurred legacy spreadsheet rows.
- **Kinetic Motion & AE Keyframes:**
  - Transition: Whip-pan crash zoom (`easeInQuint` out of Scene 1 -> `easeOutExpo` lock) with heavy vertical/horizontal motion blur.
  - `-₹8,00,000` card floats with continuous Z-axis tilt (`rotateY: -6° -> +2°`) and sharp `3px` glitch jitter at `0:04.2`.
- **Kinetic Typography & Text FX:**
  - Word-by-word punch captions in lower third: **`₹8,00,000`** scales `1.0 -> 1.28 -> 1.0` (`easeOutBack`), colored `#F43F5E` with `5px #000000` stroke; **`ZERO WARNING`** stamps in `#FBBF24` at `-2°`.
- **Audio & Sound Design:** Directional whoosh at `0:03.0` + metallic clank + brief glitch buzz on `-₹8,00,000` + subtle tension drone swell.
- **Spoken Voiceover:** `"Say an ₹8,00,000 redemption hits with zero warning."`

---

## Scene 3: 0–100 Churn Radar Snap (`0:06–0:10` | Duration: `4.0s` — split into two `2.0s` micro-beats)
- **Timestamp & Duration:** `0:06–0:08` (`2.0s` gauge lock) + `0:08–0:10` (`2.0s` watchlist snap)
- **Visual Composition:** Frosted `#0F172A` Wylth Client Churn Predictor panel (`1px solid #00E5A3` border, inner cyan glow) slides forward in 3D space (`perspective: 1200px`), featuring a real-time circular radial gauge drawing from `0 -> 88/100` and 3 stacked client risk pills (`88/100`, `64/100`, `14/100`).
- **Kinetic Motion & AE Keyframes:**
  - `0:06–0:08`: Radial SVG arc draws `0% -> 88%` (`easeOutExpo`), live counter ticks `0 -> 88` with trailing `#00E5A3` neon sparks.
  - `0:08–0:10`: Camera punches in `1.0 -> 1.15` (`easeOutBack`) onto the top `88/100` alert row while background cards rack-focus blur.
- **Kinetic Typography & Text FX:**
  - **`0 to 100`** bounces in `#00E5A3` (`easeOutBack`, `4px #000000` stroke, soft cyan glow); **`EARLY`** highlights in `#D9FF00`.
- **Audio & Sound Design:** Camera shutter swoosh at `0:06` + rapid UI ratchet clicks during `0 -> 88` tick-up + crisp confirmation chime at `0:08`.
- **Spoken Voiceover:** `"Wylth AI scores every client 0 to 100 to flag likely redemptions early."`

---

## Scene 4: Two-Line Compounding Race (`0:10–0:15.5` | Duration: `5.5s` — `2.5s` chart race + `3.0s` payoff zoom)
- **Timestamp & Duration:** `0:10–0:12.5` (`2.5s` break point) + `0:12.5–0:15.5` (`3.0s` compounding surge)
- **Visual Composition:** Full-stage glassmorphic chart (`#0F172A`, `1px solid #38BDF8` border, `Illustrative Comparison` pill): Two SVG splines race from left to right—Red (`Sell MF: Compounding Stops`) vs. Neon Emerald (`LAMF Cash: Compounding Continues`) with glowing particle heads.
- **Kinetic Motion & AE Keyframes:**
  - Camera tracks the leading green particle head horizontally + zooms `1.0 -> 1.14` (`easeInQuint` acceleration as the green line pulls away).
  - Red spline stalls and drops flat at `0:12.2` with a red spark burst; Green spline accelerates upward trailing glowing `#00E5A3` particles (`easeOutExpo`).
- **Kinetic Typography & Text FX:**
  - **`LAMF`** pops (`-3°`, `#00E5A3`, `5px` black stroke, outer glow) as the green curve crosses above; **`COMPOUNDING`** scales `1.22x` on beat with `#D9FF00` flash.
- **Audio & Sound Design:** Rising synth sweep matching the climbing green curve + dull thud when red curve stalls + high-pitched pop on `LAMF`.
- **Spoken Voiceover:** `"Then you offer Loans Against Mutual Funds instead of selling. Clients get cash without breaking compounding."`

---

## Scene 5: Branded App & WhatsApp CRM Stack (`0:15.5–0:19` | Duration: `3.5s` — `1.75s` phone flip + `1.75s` CRM pop)
- **Timestamp & Duration:** `0:15.5–0:17.25` (`1.75s`) + `0:17.25–0:19` (`1.75s`)
- **Visual Composition:** Split-depth 3D phone mockup (your branded MFD mobile app UI, tilted `rotateY: -12°`) paired with a floating frosted WhatsApp & Email CRM message card (`1px solid #38BDF8` glow) snapping out in front.
- **Kinetic Motion & AE Keyframes:**
  - Phone flips in from `rotateY: 65° -> -12°` (`easeOutBack`) with subtle vertical levitation; CRM pill pops from `scale: 0.4 -> 1.0` (`easeOutBack`) with directional motion blur.
- **Kinetic Typography & Text FX:**
  - **`WHATSAPP CRM`** (`#38BDF8`) and **`BRANDED APP`** (`#00E5A3`) bounce in with `4px` black stroke and drop shadow.
- **Audio & Sound Design:** Whoosh into 3D phone spin + crisp chat-pop SFX when CRM card snaps forward.
- **Spoken Voiceover:** `"Run follow-ups in your WhatsApp CRM and branded mobile app."`

---

## Scene 6: 3-Login Collapse -> Place Order 2.0 & Research 360 (`0:19–0:29` | Duration: `10.0s` — four `2.5s` rapid cuts)
- **Timestamp & Duration:** `0:19–0:21.5` (`2.5s` cart collapse) + `0:21.5–0:24` (`2.5s` tax/XIRR) + `0:24–0:26.5` (`2.5s` 12,000+ schemes) + `0:26.5–0:29` (`2.5s` overlap check)
- **Visual Composition:**
  - `0:19–0:21.5`: Three floating frosted login pills (`BSE Star MF`, `NSE MF`, `MFU`) magnet-snap into one glowing `Place Order 2.0` cart card (`#0F172A`, `#00E5A3` border).
  - `0:21.5–0:24`: Two live telemetry badges (`LTCG / STCG` & `XIRR`) flip up with real-time ticking numbers.
  - `0:24–0:29`: `Research 360` frosted overlay zooms in showing `12,000+` counter ticking up rapidly + animated dual-circle Venn fund-overlap bars sliding cleanly into view.
- **Kinetic Motion & AE Keyframes:**
  - `easeInQuint` magnetic collapse of the 3 exchange badges -> `0:20.4` micro camera shake on cart lock -> `easeOutExpo` flip of Tax/XIRR badges -> `easeOutBack` slide-in of `12,000+` counter and overlap progress bars.
- **Kinetic Typography & Text FX:**
  - **`1 CART`**, **`LTCG • STCG • XIRR`**, and **`12,000+ SCHEMES`** hit on vocal beats with `#D9FF00` / `#00E5A3` emphasis flashes and thick black outlines.
- **Audio & Sound Design:** Triple rapid click (`BSE / NSE / MFU`) -> magnetic sub-bass lock thud -> crisp pops on `LTCG`, `STCG`, `XIRR` -> fast ratchet roll into `12,000+`.
- **Spoken Voiceover:** `"Place orders across BSE Star MF, NSE MF, and MFU in one cart. Preview LTCG, STCG, and XIRR live. Screen 12,000+ schemes and check fund overlap fast."`

---

## Scene 7: Pricing Slash & Ownership Lock (`0:29–0:36` | Duration: `7.0s` — `3.5s` price + `3.5s` promise)
- **Timestamp & Duration:** `0:29–0:32.5` (`3.5s`) + `0:32.5–0:36` (`3.5s`)
- **Visual Composition:** Split-screen glassmorphic contrast: Left card (`% AUM Fee Cut`) cracks/slashes with neon `#F43F5E` X-beam; Right card (`~₹10,000 / Year Flat • 0% AUM Cut`) expands with `#00E5A3` inner glow, transitioning into full-width hero typography: `"The platform is ours. The clients are yours."`
- **Kinetic Motion & AE Keyframes:**
  - Neon red slash animates across Left card in `0.25s` (`easeOutExpo`) pushing Left card to `40%` opacity and `Z: -120`; Right card springs forward (`scale: 0.85 -> 1.06`, `easeOutBack`); continuous slow push-in through `0:36`.
- **Kinetic Typography & Text FX:**
  - **`~₹10,000/YR FLAT`** (`#00E5A3`, `-2°`, `5px` stroke) + **`THE CLIENTS ARE YOURS.`** slams onto screen at `0:34.2` with slight rotational camera shake.
- **Audio & Sound Design:** Sharp blade/whoosh slice on `% AUM` slash + warm sub-bass drop + clean chord swell under the core promise.
- **Spoken Voiceover:** `"You pay about ₹10,000 a year flat, never a cut of your AUM. The platform is ours. The clients are yours."`

---

## Scene 8: Neon CTA End-Card (`0:36–0:40` | Duration: `4.0s`)
- **Timestamp & Duration:** `0:36–0:40` (`4.0s`)
- **Visual Composition:** High-contrast `#070C18` end-card with animated glassmorphic feature chips orbiting softly behind a glowing `#00E5A3` pill CTA button: `Book a demo at wylth.com`.
- **Kinetic Motion & AE Keyframes:**
  - Crash zoom transition (`easeInQuint` -> `easeOutBack`) onto the CTA pill (`scale: 0.7 -> 1.04 -> 1.0`), followed by a rhythmic glow pulse (`1.0 -> 1.03`) and subtle floating parallax until `0:40`.
- **Kinetic Typography & Text FX:**
  - **`Book a demo at wylth.com`** in bold `#070C18` inside a glowing `#00E5A3` capsule with `#FFFFFF` rim stroke + soft outer neon bloom.
- **Audio & Sound Design:** Camera shutter swoosh into final beat + crisp high-pitched chime on `wylth.com` + clean tail fade.
- **Spoken Voiceover:** `"Book a demo at wylth.com."`
