---
name: saas-explainer-video
description: Self-contained SaaS Explainer Video skill modeled on 8 top SaaS & Apple product motion benchmarks (measured style bible, exact cubic-bezier easing curves, full Remotion React template, and mandatory visual frame-inspection quality check). Explicitly bans stacked bordered boxes and dark grid backgrounds.
---

# SaaS Explainer Video Skill

A complete, self-contained system for building bright, tactile, high-converting SaaS explainer & launch reels in **Remotion** (`1080x1920` vertical or `1920x1080` landscape, `30 fps`). Grounded in empirical frame-by-frame and audio-envelope analysis of 8 benchmark SaaS/Apple product videos (`motion-skill-ref-vid/`).

---

## 1. Hard Bans (Never Ship These)
- **BANNED — Stacked Bordered Boxes:** Never trap scenes inside dark or bright boxes with thick colored/neon outlines (`2px solid #00E5A3`), heavy drop-shadow pill stacks, or persistent top/bottom bordered chrome boxes.
- **BANNED — Dark Grid Backgrounds:** Never use dark-mode wireframe/cyberpunk grids (`<pattern>` grid lines on `#060B19`) as your canvas.
- **BANNED — Linear Interpolation or Cartoon Bounces:** Never use linear `interpolate()` or wiggly overshoot text bounces.

---

## 2. Measured Style Bible (From 8 Benchmark Videos)

| Dimension | Measured Standard Across Benchmarks |
| :--- | :--- |
| **Audio Rhythm & Hits** | `-10.9` to `-19.1 dBFS` RMS; **`1.12–1.93` audio hits/sec** (clicks, pops, typing taps, whooshes every `~0.5–0.9s`). |
| **Shot Pacing** | **`1.8–3.5s`** per visual concept (`54–105` frames @ `30 fps`) so viewers read and absorb UI proofs comfortably. |
| **Primary Canvas** | Airy pearl-white (`#F8FAFC` / `#F5F5F7`) with slow-drifting soft pastel/cobalt radial washes (`#3B82F6` @ `16%`, `#8B5CF6` @ `14%`, `#FB7185` @ `18%`). |
| **Strategic Contrast Flip** | Flip **1–2** middle beats to deep obsidian (`#07090E` + soft radial blue halo) for prompt typing or big metrics, then resolve back to luminous pastel mesh. |
| **Borderless UI Mockups** | Pure white (`#FFFFFF`) or frosted glass (`rgba(255,255,255,0.08)` + `blur(24px)`), hairline `1px solid rgba(15,23,42,0.06)` edge, wide soft shadow `0 30px 80px rgba(15,23,42,0.12)`, `borderRadius: 24–34px`. |
| **Typography Scale & Tracking** | Clean geometric sans (`Inter`, `SF Pro Display`, `Segoe UI`), `fontWeight: 700–800`, tight tracking **`-0.03em`**, `lineHeight: 1.06–1.08`, **`1–4` words per headline** (`64–82px` @ `1080x1920`). |
| **Ink & Accent Hierarchy** | Deep slate `#0F172A` on light; pure white `#FFFFFF` on obsidian; muted `#64748B` for secondary copy; cobalt `#2563EB`, emerald `#10B981`, and blue-to-coral gradient (`#2563EB -> #6366F1 -> #FB7185`) reserved for focal CTAs/actions. |

---

## 3. Exact Easing Curves & Motion Primitives

```ts
import { Easing } from "remotion";

// 1. Primary Entrance, Slot-Wheel, Camera Zoom & SVG Draw Curve (Apple/SaaS exponential settle)
export const EASE_SAAS_OUT = Easing.bezier(0.16, 1, 0.3, 1);

// 2. Crisp Accelerated Scene Exit (6-8 frames @ 30fps)
export const EASE_SAAS_EXIT = Easing.in(Easing.cubic);

// 3. Critically-Damped Spring (zero cartoon overshoot, for UI cards & cursor snaps)
export const SPRING_CRISP = { damping: 20, stiffness: 150, mass: 0.9 };
```

### Signature Visual Story Devices
1. **Blur-Fade Text Reveal:** `opacity: 0->1`, `translateY: 28px->0px`, `filter: blur(10px->0px)` over `12–14` frames using `EASE_SAAS_OUT`.
2. **Vertical Slot-Wheel (`Beat 1`):** Static lead word + icon badge next to a masked `3`-row vertical track (`maskImage: linear-gradient(to bottom, transparent 0%, black 28%, black 72%, transparent 100%)`) stepping cleanly across `3–4` capabilities.
3. **Borderless Orbital Hub Collapse (`Beat 2`):** `4` clean white tool cards (`0 20px 50px rgba(15,23,42,0.09)`) connected by animated SVG bezier curves (`strokeDashoffset`) converging into a central product hub.
4. **3D Tilted UI Camera Zoom-In (`Beat 3`):** Angled borderless white dashboard (`perspective(1400px) rotateX(7deg->1.5deg) rotateY(-4deg) scale(0.94->1.15)`) zooming smoothly onto the active row while an SVG pointer cursor clicks the action button.
5. **Obsidian Live Typing Prompt Pill (`Beat 4`):** Deep `#07090E` contrast flip with frosted search/command bar typing character-by-character with caret (`|`), lifting two borderless white metric cards in Z-depth.
6. **Pastel Mesh + Cursor Gradient CTA (`Beat 5`):** Return to `#F8FAFC` with sky-blue/coral radial washes; cursor clicks a gradient CTA pill (`scale 1->0.94->1`), emitting concentric ripple rings.

---

## 4. Self-Contained Remotion Template

Drop this into `remotion-studio/src/SaasExplainerTemplate.tsx` and register `<Composition id="SaasExplainer" component={SaasExplainer} durationInFrames={360} fps={30} width={1080} height={1920} />`:

```tsx
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Check, Globe, Layers, MousePointer2, Search, ShieldAlert, TrendingUp } from "lucide-react";

const FONT = '"Inter", "SF Pro Display", "Segoe UI", system-ui, sans-serif';
const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

const BlurReveal: React.FC<{
  children: React.ReactNode;
  start: number;
  dur?: number;
  yOffset?: number;
  style?: React.CSSProperties;
}> = ({ children, start, dur = 14, yOffset = 28, style }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: EASE_OUT,
  });
  return (
    <div
      style={{
        opacity: p,
        transform: `translateY(${(1 - p) * yOffset}px)`,
        filter: p < 0.99 ? `blur(${((1 - p) * 10).toFixed(1)}px)` : "none",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

// Beat 1 (0..70): Airy Pearl-White + Vertical Slot-Wheel
const Beat1SlotWheel: React.FC<{ brand: string; items: string[] }> = ({ brand, items }) => {
  const frame = useCurrentFrame();
  const rowH = 104;
  const slotIndex = interpolate(frame, [14, 28, 42, 56], [0, 1, 2, 3], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: EASE_OUT,
  });
  const exitFade = interpolate(frame, [62, 70], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  return (
    <AbsoluteFill style={{ background: "#F8FAFC", opacity: exitFade, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: -140 + Math.sin(frame / 18) * 50, top: 160, width: 780, height: 780, borderRadius: "50%", background: "radial-gradient(circle, rgba(59,130,246,0.16) 0%, transparent 68%)", filter: "blur(32px)" }} />
      <div style={{ position: "absolute", right: -120, bottom: 240 + Math.cos(frame / 20) * 40, width: 720, height: 720, borderRadius: "50%", background: "radial-gradient(circle, rgba(139,92,246,0.14) 0%, transparent 68%)", filter: "blur(32px)" }} />
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "0 64px" }}>
        <BlurReveal start={0} dur={12}>
          <div style={{ fontFamily: FONT, fontSize: 32, fontWeight: 700, letterSpacing: "0.08em", color: "#2563EB", marginBottom: 28 }}>{brand}</div>
        </BlurReveal>
        <BlurReveal start={4} dur={14}>
          <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
            <span style={{ fontFamily: FONT, fontSize: 82, fontWeight: 800, letterSpacing: "-0.03em", color: "#0F172A" }}>Run</span>
            <div style={{ width: 68, height: 68, borderRadius: 20, background: "linear-gradient(135deg, #2563EB, #4F46E5)", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 36px rgba(37,99,235,0.28)" }}>
              <Check size={40} color="#FFFFFF" strokeWidth={3.2} />
            </div>
            <div style={{ position: "relative", height: rowH * 3, width: 470, overflow: "hidden", WebkitMaskImage: "linear-gradient(to bottom, transparent 0%, black 28%, black 72%, transparent 100%)", maskImage: "linear-gradient(to bottom, transparent 0%, black 28%, black 72%, transparent 100%)" }}>
              <div style={{ position: "absolute", left: 0, right: 0, top: rowH, transform: `translateY(${-slotIndex * rowH}px)` }}>
                {items.map((item, idx) => {
                  const dist = Math.abs(idx - slotIndex);
                  return (
                    <div key={item} style={{ height: rowH, display: "flex", alignItems: "center", fontFamily: FONT, fontSize: 78, fontWeight: 800, letterSpacing: "-0.03em", color: dist < 0.45 ? "#0F172A" : "#94A3B8", opacity: Math.max(0.25, 1 - dist * 0.45) }}>
                      {item}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </BlurReveal>
      </div>
    </AbsoluteFill>
  );
};

// Beat 2 (70..145): Borderless Orbital Hub Collapse
const Beat2OrbitalHub: React.FC<{ hubName: string; tools: string[] }> = ({ hubName, tools }) => {
  const frame = useCurrentFrame();
  const local = frame - 70;
  const lineDraw = interpolate(local, [10, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const hubPop = interpolate(local, [22, 42], [0.88, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const exitAlpha = interpolate(local, [64, 75], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const coords = [
    { x: 160, y: 610, delay: 4, path: "M 300 665 Q 420 790, 540 930" },
    { x: 640, y: 610, delay: 8, path: "M 780 665 Q 660 790, 540 930" },
    { x: 160, y: 1290, delay: 12, path: "M 300 1345 Q 420 1200, 540 1030" },
    { x: 640, y: 1290, delay: 16, path: "M 780 1345 Q 660 1200, 540 1030" },
  ];

  return (
    <AbsoluteFill style={{ background: "#F8FAFC", opacity: exitAlpha }}>
      <BlurReveal start={72} dur={12} style={{ position: "absolute", top: 240, left: 64, right: 64, textAlign: "center" }}>
        <div style={{ fontFamily: FONT, fontSize: 66, fontWeight: 800, letterSpacing: "-0.03em", color: "#0F172A", lineHeight: 1.08 }}>
          Five tools.<br /><span style={{ color: "#2563EB" }}>One workspace.</span>
        </div>
      </BlurReveal>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {coords.map((c, i) => (
          <path key={i} d={c.path} fill="none" stroke="#3B82F6" strokeOpacity={0.35} strokeWidth={4} strokeLinecap="round" strokeDasharray={520} strokeDashoffset={520 * (1 - lineDraw)} />
        ))}
      </svg>
      {tools.slice(0, 4).map((label, i) => {
        const c = coords[i];
        const p = interpolate(local, [c.delay, c.delay + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
        return (
          <div key={label} style={{ position: "absolute", left: c.x, top: c.y, width: 280, padding: "28px 24px", borderRadius: 24, backgroundColor: "#FFFFFF", border: "1px solid rgba(15,23,42,0.06)", boxShadow: "0 20px 50px rgba(15,23,42,0.09)", textAlign: "center", fontFamily: FONT, fontSize: 30, fontWeight: 700, color: "#334155", opacity: p, transform: `translateY(${(1 - p) * 24}px)` }}>
            {label}
          </div>
        );
      })}
      <div style={{ position: "absolute", left: "50%", top: 980, width: 390, padding: "42px 32px", borderRadius: 32, backgroundColor: "#FFFFFF", border: "1px solid rgba(37,99,235,0.14)", boxShadow: "0 30px 80px rgba(37,99,235,0.18)", textAlign: "center", transform: `translate(-50%, -50%) scale(${hubPop})` }}>
        <div style={{ width: 68, height: 68, margin: "0 auto 16px", borderRadius: 20, background: "linear-gradient(135deg, #2563EB, #10B981)", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Layers size={36} color="#FFFFFF" />
        </div>
        <div style={{ fontFamily: FONT, fontSize: 40, fontWeight: 800, color: "#0F172A", letterSpacing: "-0.02em" }}>{hubName}</div>
        <div style={{ marginTop: 6, fontFamily: FONT, fontSize: 23, fontWeight: 600, color: "#64748B" }}>Connected end-to-end</div>
      </div>
    </AbsoluteFill>
  );
};

// Beat 3 (145..225): 3D Tilted Borderless UI Camera Zoom-In + Cursor Click
const Beat3UiZoom: React.FC = () => {
  const frame = useCurrentFrame();
  const local = frame - 145;
  const enter = interpolate(local, [0, 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const zoom = interpolate(local, [18, 66], [0.94, 1.15], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const tilt = interpolate(local, [0, 66], [7, 1.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const cursorX = interpolate(local, [24, 52], [680, 580], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const cursorY = interpolate(local, [24, 52], [940, 748], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const exitAlpha = interpolate(local, [72, 80], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ background: "linear-gradient(165deg, #EFF6FF 0%, #F8FAFC 55%, #EEF2FF 100%)", opacity: exitAlpha }}>
      <BlurReveal start={147} dur={12} style={{ position: "absolute", top: 200, left: 64, right: 64, textAlign: "center" }}>
        <div style={{ fontFamily: FONT, fontSize: 64, fontWeight: 800, letterSpacing: "-0.03em", color: "#0F172A", lineHeight: 1.08 }}>
          Spot redemptions<br /><span style={{ color: "#10B981" }}>before they happen.</span>
        </div>
      </BlurReveal>
      <div style={{ position: "absolute", left: 84, right: 84, top: 520, borderRadius: 34, backgroundColor: "#FFFFFF", border: "1px solid rgba(15,23,42,0.06)", boxShadow: "0 36px 90px rgba(15,23,42,0.14)", padding: "40px 42px", opacity: enter, transform: `perspective(1400px) rotateX(${tilt}deg) rotateY(-4deg) scale(${zoom})` }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 28 }}>
          <div>
            <div style={{ fontFamily: FONT, fontSize: 20, fontWeight: 700, color: "#2563EB", letterSpacing: "0.06em" }}>CLIENT CHURN PREDICTOR</div>
            <div style={{ fontFamily: FONT, fontSize: 36, fontWeight: 800, color: "#0F172A", marginTop: 4 }}>Early Risk Signals</div>
          </div>
          <div style={{ padding: "10px 20px", borderRadius: 999, backgroundColor: "#ECFDF5", color: "#059669", fontFamily: FONT, fontSize: 22, fontWeight: 700, display: "flex", alignItems: "center", gap: 8 }}>
            <ShieldAlert size={20} />0–100 AI Score
          </div>
        </div>
        <div style={{ borderRadius: 24, backgroundColor: "#F8FAFC", border: "1px solid rgba(15,23,42,0.06)", padding: "26px 28px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <div style={{ fontFamily: FONT, fontSize: 28, fontWeight: 800, color: "#0F172A" }}>Portfolio A • 88 / 100</div>
            <div style={{ fontFamily: FONT, fontSize: 22, fontWeight: 600, color: "#E11D48", marginTop: 4 }}>High Risk • Likely Redemption</div>
          </div>
          <div style={{ padding: "16px 26px", borderRadius: 16, backgroundColor: "#10B981", color: "#FFFFFF", fontFamily: FONT, fontSize: 23, fontWeight: 800 }}>Offer LAMF</div>
        </div>
        <div style={{ position: "absolute", left: cursorX, top: cursorY - 520, pointerEvents: "none", filter: "drop-shadow(0 8px 16px rgba(15,23,42,0.28))" }}>
          <MousePointer2 size={46} color="#0F172A" fill="#FFFFFF" />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Beat 4 (225..290): Obsidian Contrast Flip + Live Typing Glass Bar
const Beat4ObsidianGlass: React.FC<{ query: string }> = ({ query }) => {
  const frame = useCurrentFrame();
  const local = frame - 225;
  const nChars = Math.floor(interpolate(local, [4, 34], [0, query.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT }));
  const card1 = interpolate(local, [20, 38], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const card2 = interpolate(local, [28, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const exitAlpha = interpolate(local, [58, 65], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ background: "#07090E", opacity: exitAlpha }}>
      <div style={{ position: "absolute", left: "50%", top: "42%", width: 820, height: 820, transform: "translate(-50%, -50%)", borderRadius: "50%", background: "radial-gradient(circle, rgba(37,99,235,0.28) 0%, transparent 70%)", filter: "blur(36px)" }} />
      <BlurReveal start={226} dur={12} style={{ position: "absolute", top: 240, left: 64, right: 64, textAlign: "center" }}>
        <div style={{ fontFamily: FONT, fontSize: 64, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.03em", lineHeight: 1.08 }}>
          Execute &amp; research<br /><span style={{ color: "#60A5FA" }}>in seconds.</span>
        </div>
      </BlurReveal>
      <div style={{ position: "absolute", left: 88, right: 88, top: 620, padding: "28px 34px", borderRadius: 28, background: "rgba(255,255,255,0.08)", backdropFilter: "blur(24px)", border: "1px solid rgba(255,255,255,0.16)", display: "flex", alignItems: "center", gap: 18 }}>
        <Search size={34} color="#60A5FA" />
        <span style={{ fontFamily: FONT, fontSize: 34, fontWeight: 600, color: "#F8FAFC" }}>{query.slice(0, nChars)}<span style={{ color: "#34D399" }}>|</span></span>
      </div>
      <div style={{ position: "absolute", left: 88, right: 88, top: 800, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        <div style={{ borderRadius: 28, backgroundColor: "#FFFFFF", padding: "36px 30px", opacity: card1, transform: `translateY(${(1 - card1) * 32}px)` }}>
          <TrendingUp size={34} color="#2563EB" />
          <div style={{ marginTop: 18, fontFamily: FONT, fontSize: 34, fontWeight: 800, color: "#0F172A" }}>LTCG &amp; STCG</div>
          <div style={{ marginTop: 8, fontFamily: FONT, fontSize: 24, fontWeight: 600, color: "#64748B" }}>Live tax &amp; XIRR preview</div>
        </div>
        <div style={{ borderRadius: 28, backgroundColor: "#FFFFFF", padding: "36px 30px", opacity: card2, transform: `translateY(${(1 - card2) * 32}px)` }}>
          <Globe size={34} color="#10B981" />
          <div style={{ marginTop: 18, fontFamily: FONT, fontSize: 34, fontWeight: 800, color: "#0F172A" }}>12,000+ Funds</div>
          <div style={{ marginTop: 8, fontFamily: FONT, fontSize: 24, fontWeight: 600, color: "#64748B" }}>Overlap &amp; signals</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Beat 5 (290..360): Pastel Mesh + Gradient CTA + Ripple Click
const Beat5MeshCTA: React.FC<{ pillText: string; ctaText: string }> = ({ pillText, ctaText }) => {
  const frame = useCurrentFrame();
  const local = frame - 290;
  const enter = interpolate(local, [0, 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const cursorX = interpolate(local, [12, 34], [810, 725], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const cursorY = interpolate(local, [12, 34], [1290, 1142], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });
  const ripple = interpolate(local, [34, 62], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT });

  return (
    <AbsoluteFill style={{ background: "#F8FAFC", opacity: enter }}>
      <div style={{ position: "absolute", left: -160, bottom: -140, width: 920, height: 920, borderRadius: "50%", background: "radial-gradient(circle, rgba(59,130,246,0.22) 0%, transparent 68%)", filter: "blur(42px)" }} />
      <div style={{ position: "absolute", right: -140, top: 180, width: 840, height: 840, borderRadius: "50%", background: "radial-gradient(circle, rgba(251,113,133,0.18) 0%, transparent 68%)", filter: "blur(42px)" }} />
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "0 64px", textAlign: "center" }}>
        <BlurReveal start={292} dur={12}>
          <div style={{ padding: "12px 26px", borderRadius: 999, backgroundColor: "#FFFFFF", border: "1px solid rgba(15,23,42,0.08)", boxShadow: "0 10px 28px rgba(15,23,42,0.06)", fontFamily: FONT, fontSize: 26, fontWeight: 700, color: "#0F172A", marginBottom: 34 }}>{pillText}</div>
        </BlurReveal>
        <BlurReveal start={296} dur={14}>
          <div style={{ fontFamily: FONT, fontSize: 74, fontWeight: 800, letterSpacing: "-0.03em", color: "#0F172A", lineHeight: 1.08 }}>
            The platform is ours.<br /><span style={{ color: "#2563EB" }}>The clients are yours.</span>
          </div>
        </BlurReveal>
        <div style={{ position: "relative", marginTop: 58 }}>
          {ripple > 0 && ripple < 1 ? <div style={{ position: "absolute", left: "50%", top: "50%", width: 480 + ripple * 280, height: 112 + ripple * 200, borderRadius: 999, border: "3px solid rgba(37,99,235,0.55)", opacity: 1 - ripple, transform: "translate(-50%, -50%)" }} /> : null}
          <div style={{ padding: "30px 64px", borderRadius: 999, background: "linear-gradient(90deg, #2563EB 0%, #6366F1 55%, #FB7185 100%)", color: "#FFFFFF", fontFamily: FONT, fontSize: 40, fontWeight: 800, letterSpacing: "-0.02em", boxShadow: "0 24px 56px rgba(37,99,235,0.32)" }}>{ctaText}</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: cursorX, top: cursorY, pointerEvents: "none", filter: "drop-shadow(0 8px 18px rgba(15,23,42,0.28))" }}>
        <MousePointer2 size={52} color="#0F172A" fill="#FFFFFF" />
      </div>
    </AbsoluteFill>
  );
};

export const SaasExplainer: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#F8FAFC" }}>
      {frame < 70 && <Beat1SlotWheel brand="WYLTH OS" items={["Orders", "Research", "Churn AI", "Your Brand"]} />}
      {frame >= 70 && frame < 145 && <Beat2OrbitalHub hubName="Wylth OS" tools={["Excel Sheets", "WhatsApp", "BSE / NSE", "MFU Logins"]} />}
      {frame >= 145 && frame < 225 && <Beat3UiZoom />}
      {frame >= 225 && frame < 290 && <Beat4ObsidianGlass query="Place BSE + NSE + MFU in 1 cart" />}
      {frame >= 290 && <Beat5MeshCTA pillText="~₹10,000 / year flat • Not AUM-linked" ctaText="Book a demo at wylth.com" />}
    </AbsoluteFill>
  );
};
```

---

## 5. Mandatory Visual Frame-Inspection Quality Check

Never ship an uninspected render. Run this 3-step loop before delivering any MP4:

1. **Extract 1 keyframe per beat** directly from Remotion:
   ```powershell
   Set-Location remotion-studio
   npx.cmd remotion render <CompId> ../build/check-frames --frames=28,105,185,258,335 --image-format=png --concurrency=2
   ```
2. **Inspect every PNG with `read_file`** against this 6-point checklist:
   - **Zero Dark Grids / Zero Stacked Bordered Boxes:** Confirm airy `#F8FAFC` mesh washes (and obsidian `#07090E` contrast beats only where intentional) with hairline `1px` borders and soft ambient shadows.
   - **Generous Whitespace:** At least `25%–35%` clean open space around headlines and cards.
   - **Zero Text/Cursor Overlap:** Check that animated pointers never obscure headline or CTA text and slot-wheel masks fade cleanly at top/bottom.
   - **Phone-Scale Legibility:** Every card label (`>= 22px`) and headline (`>= 60px`) reads effortlessly on a mobile viewport.
   - **Zero Clipping:** No edge of any tilted 3D card or orbital node is cut off by the `1080px` frame edges.
   - **Audio Sync (when voiced):** Voiceover (`en-IN-PrabhatNeural`) + tactile SFX (`1.2–1.9` hits/sec) land within `1–2` frames of UI pops and cursor clicks.
3. **Fix → Re-render → Re-inspect** any failing frame before encoding the final MP4 (`npx.cmd remotion render <CompId> ../outputs/<name>.mp4 --codec=h264 --concurrency=2`).


---

## 6. Per-Beat Audio Sync, Real UI Assets & Caption Rules (Bike Method)

1. **Per-Beat Audio Synthesis (`scripts/generate_audio.py`):** Never rely on one long concatenated MP3 with guessed timestamps. Synthesize **one separate MP3 clip per storyboard beat** (`remotion-studio/public/audio/beat_N.mp3`) with trailing edge-tts silence trimmed cleanly (`lastWordEnd + 0.12s`), set `durationInFrames = Math.ceil((audioDurationSec + 0.18) * 30)` in `remotion-studio/src/data/timeline.json`, and play each beat inside its own Remotion `<Sequence from={beat.startFrame} durationInFrames={beat.durationInFrames}>` with `<Html5Audio src={staticFile(beat.audioFile)} />` so audio-to-visual drift is mathematically impossible.
2. **Word-Cue Animation Triggers:** Bind intra-scene reveals, strikes, toggles, and counters to `localStartFrame` from `timeline.json` (`cueLocalFrame(beat, "keyword")`) instead of hardcoded frame guesses.
3. **Real Harvested UI Assets:** Use `.agents/skills/wylth-asset-harvester/SKILL.md` (`remotion-studio/public/wylth-assets/`) for authentic product logos and UI screens inside borderless floating iPhones—zero empty phone shells, zero hallucinated AI UI images, and **zero ungrounded numbers** outside `wiki/`.
4. **Clean Single Hook & Safe Captions:** Show the Title Text Hook ONLY in Beat 1 (`0:00–0:03`), avoid redundant persistent top headers on Beats 2–8, join formatted numbers/domains into single tokens (`12,000+`, `~₹10,000`, `wylth.com`), and never mix two sentences inside one caption pill.
5. **Phonetic TTS Mapping (`TTS_PHONETIC_MAP`):** Apply pronunciation overrides strictly to the text sent to `edge-tts` (`"Wylth"` → `"Wealth"`, `"cart"` → `"kart"`) while preserving exact brand spellings inside `timeline.json` and on-screen caption pills. Also highlight the active spoken word in `#10B981` across its `[localStartFrame, localEndFrame]` window.
