"""
Template-driven 30fps HyperFrames composition builder.

Reads `work/timings.json`, syncs beat audio + Wylth UI assets into `work/reel/assets/`,
dispatches each beat to its reusable GSAP layout template by `beat["layout"]`,
places SFX hits and word-highlighted captions cleanly without calling `ffprobe`,
and outputs `work/reel/index.html` + `compositions/*.html`.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import shutil
import time
from pathlib import Path

DEFAULT_TIMINGS = Path("work/timings.json")
DEFAULT_REEL_DIR = Path("work/reel")
HARVEST_ASSET_DIR = Path("remotion-studio/public/wylth-assets")
BROLL_DIR = Path("remotion-studio/public/ai-broll")
RAW_FOOTAGE_DIR = Path("Raw Footage")

STAGED_ASSETS = [
    "wylth-logo-alpha.png",
]

TEMPLATE_THEMES = {
    "apple_studio": {
        "is_dark": False,
        "canvas_bg": "#FFFFFF",
        "surface_bg": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "text_main": "#0F172A",
        "text_sub": "#475569",
        "accent": "#2563EB",
        "accent_2": "#10B981",
        "glow_a": "rgba(59,130,246,0.30)",
        "glow_b": "rgba(16,185,129,0.18)",
        "cap_bg": "rgba(15, 23, 42, 0.92)",
        "cap_text": "#F8FAFC",
        "cap_active": "#34D399",
        "tracking": "-0.04em",
        "perspective": "1100px",
        "border": "1px solid rgba(15,23,42,0.06)",
    },
    "obsidian_jarvis": {
        "id": "obsidian_jarvis",
        "is_dark": True,
        "is_obsidian_wealth": True,
        "html_bg": "#0B0E14",
        "canvas_bg": "linear-gradient(160deg, #0B0E14 0%, #0F141E 60%, #0B0E14 100%)",
        "surface_bg": "#151B28",
        "surface_alt": "#111622",
        "text_main": "#F4F6FA",
        "text_sub": "#9CA8BC",
        "accent": "#C8A96A",
        "accent_2": "#3B82F6",
        "accent_ai": "#3B82F6",
        "marker": "#C8A96A",
        "marker_ink": "#0B0E14",
        "hot": "#E5484D",
        "ok": "#22C55E",
        "ok_text": "#4ADE80",
        "ok_bg": "rgba(34,197,94,0.14)",
        "err": "#E5484D",
        "err_text": "#F87171",
        "err_bg": "rgba(229,72,77,0.14)",
        "warn": "#FBBF24",
        "cta_bg": "#C8A96A",
        "cta_text": "#0B0E14",
        "glow_a": "rgba(200,169,106,0.08)",
        "glow_b": "rgba(59,130,246,0.08)",
        "cap_bg": "rgba(17, 22, 34, 0.90)",
        "cap_text": "#F4F6FA",
        "cap_active": "#C8A96A",
        "tracking": "-0.025em",
        "perspective": "1200px",
        "border": "1px solid rgba(255,255,255,0.08)",
        "border_accent": "1px solid rgba(200,169,106,0.35)",
        "display_font": "'Plus Jakarta Sans', 'Inter', 'Mukta', sans-serif",
        "mono_font": "'JetBrains Mono', 'Mukta', monospace",
        "texture_mode": "dot_matrix",
        "progress_track": "rgba(255,255,255,0.08)",
        "progress_fill": "#C8A96A",
    },
    "ivory_advisory": {
        "id": "ivory_advisory",
        "is_dark": False,
        "is_obsidian_wealth": False,
        "html_bg": "#F7F6F2",
        "canvas_bg": "#F7F6F2",
        "surface_bg": "#FCFBF9",
        "surface_alt": "#ECEAE3",
        "text_main": "#0F172A",
        "text_sub": "#475569",
        "accent": "#0F4C81",
        "accent_2": "#15803D",
        "accent_ai": "#0D9488",
        "marker": "#DBEAFE",
        "marker_ink": "#0F4C81",
        "hot": "#DC2626",
        "ok": "#15803D",
        "ok_text": "#15803D",
        "ok_bg": "#ECFDF5",
        "err": "#DC2626",
        "err_text": "#DC2626",
        "err_bg": "#FEE2E2",
        "warn": "#B45309",
        "cta_bg": "#0F4C81",
        "cta_text": "#FCFBF9",
        "glow_a": "rgba(13,148,136,0.10)",
        "glow_b": "rgba(15,76,129,0.08)",
        "cap_bg": "rgba(15, 23, 42, 0.92)",
        "cap_text": "#FCFBF9",
        "cap_active": "#93C5FD",
        "tracking": "-0.02em",
        "perspective": "1200px",
        "border": "1px solid #E2E0D8",
        "border_accent": "1px solid rgba(15,76,129,0.28)",
        "display_font": "'DM Sans', 'Inter', 'Mukta', sans-serif",
        "mono_font": "'IBM Plex Mono', 'JetBrains Mono', 'Mukta', monospace",
        "texture_mode": "arch_grid",
        "progress_track": "#E2E0D8",
        "progress_fill": "#0F4C81",
    },
    "sovereign_pulse": {
        "id": "sovereign_pulse",
        "is_dark": True,
        "is_obsidian_wealth": True,
        "html_bg": "#0A1118",
        "canvas_bg": "radial-gradient(circle at 50% 10%, #132238 0%, #0A1118 75%)",
        "surface_bg": "rgba(22, 36, 51, 0.85)",
        "surface_alt": "#0E1722",
        "text_main": "#F1F5F9",
        "text_sub": "#94A3B8",
        "accent": "#F59E0B",
        "accent_2": "#10B981",
        "accent_ai": "#8B5CF6",
        "marker": "#8B5CF6",
        "marker_ink": "#FFFFFF",
        "hot": "#F43F5E",
        "ok": "#10B981",
        "ok_text": "#34D399",
        "ok_bg": "rgba(16,185,129,0.16)",
        "err": "#F43F5E",
        "err_text": "#FDA4AF",
        "err_bg": "rgba(244,63,94,0.16)",
        "warn": "#F59E0B",
        "cta_bg": "#F97316",
        "cta_text": "#0A1118",
        "glow_a": "rgba(139,92,246,0.12)",
        "glow_b": "rgba(16,185,129,0.10)",
        "cap_bg": "rgba(10, 17, 24, 0.92)",
        "cap_text": "#F1F5F9",
        "cap_active": "#F97316",
        "tracking": "-0.025em",
        "perspective": "1200px",
        "border": "1px solid rgba(148,163,184,0.16)",
        "border_accent": "1px solid rgba(249,115,22,0.45)",
        "display_font": "'Space Grotesk', 'Plus Jakarta Sans', 'Mukta', sans-serif",
        "mono_font": "'JetBrains Mono', 'Mukta', monospace",
        "texture_mode": "micro_mesh",
        "progress_track": "rgba(148,163,184,0.16)",
        "progress_fill": "linear-gradient(90deg, #8B5CF6 0%, #F97316 100%)",
    },
    "spatial_glass_3d": {
        "is_dark": False,
        "canvas_bg": "#FFFFFF",
        "surface_bg": "rgba(255, 255, 255, 0.92)",
        "surface_alt": "#F1F5F9",
        "text_main": "#0F172A",
        "text_sub": "#334155",
        "accent": "#3B82F6",
        "accent_2": "#10B981",
        "glow_a": "rgba(79,125,243,0.34)",
        "glow_b": "rgba(16,185,129,0.22)",
        "cap_bg": "rgba(15, 23, 42, 0.92)",
        "cap_text": "#F8FAFC",
        "cap_active": "#60A5FA",
        "tracking": "-0.045em",
        "perspective": "980px",
        "border": "1px solid rgba(59,130,246,0.18)",
    },
    "kinetic_flash": {
        "is_dark": False,
        "canvas_bg": "#FFFFFF",
        "surface_bg": "#F8FAFC",
        "surface_alt": "#EFF6FF",
        "text_main": "#090D16",
        "text_sub": "#475569",
        "accent": "#2563EB",
        "accent_2": "#059669",
        "glow_a": "rgba(37,99,235,0.36)",
        "glow_b": "rgba(5,150,105,0.24)",
        "cap_bg": "rgba(2, 4, 10, 0.94)",
        "cap_text": "#FFFFFF",
        "cap_active": "#34D399",
        "tracking": "-0.05em",
        "perspective": "1000px",
        "border": "none",
    },
    "hybrid_broll": {
        "is_dark": True,
        "is_editorial": False,
        "canvas_bg": "#060B16",
        "surface_bg": "rgba(15, 23, 42, 0.84)",
        "surface_alt": "rgba(30, 41, 59, 0.78)",
        "text_main": "#FFFFFF",
        "text_sub": "#CBD5E1",
        "accent": "#38BDF8",
        "accent_2": "#34D399",
        "marker": "#34D399",
        "hot": "#FF3B2F",
        "side": "#334155",
        "glow_a": "rgba(56,189,248,0.28)",
        "glow_b": "rgba(16,185,129,0.22)",
        "cap_bg": "rgba(2, 6, 18, 0.90)",
        "cap_text": "#FFFFFF",
        "cap_active": "#34D399",
        "tracking": "-0.03em",
        "perspective": "1150px",
        "border": "1px solid rgba(56,189,248,0.26)",
    },
    "editorial_slab": {
        "is_dark": False,
        "is_editorial": True,
        "canvas_bg": "#F2EFE7",
        "surface_bg": "#FFFFFF",
        "surface_alt": "#EAE6DD",
        "text_main": "#111111",
        "text_sub": "#6E6961",
        "accent": "#2563EB",
        "accent_2": "#16A34A",
        "marker": "#D9FF3F",
        "hot": "#FF3B2F",
        "side": "#CFC7B8",
        "glow_a": "rgba(217,255,63,0.18)",
        "glow_b": "rgba(207,199,184,0.34)",
        "cap_bg": "rgba(17, 17, 17, 0.94)",
        "cap_text": "#FFFFFF",
        "cap_active": "#D9FF3F",
        "tracking": "-0.04em",
        "perspective": "1600px",
        "border": "none",
    },
}


def css_slab(depth: int = 14, edge: str = "#DCD5C8", base: str = "#BDB4A3") -> str:
    layers = [
        f"0 {i + 1}px 0 {base if i == depth - 1 else edge}"
        for i in range(depth)
    ]
    layers.append(f"0 {depth + 30}px 60px -18px rgba(17,17,17,0.35)")
    return ", ".join(layers)


def css_extrude(depth: int = 8, color: str = "#CFC7B8") -> str:
    layers = [f"{(i + 1) * 0.7:.1f}px {i + 1}px 0 {color}" for i in range(depth)]
    layers.append(f"{depth}px {depth + 16}px 28px rgba(17,17,17,0.22)")
    return ", ".join(layers)


def build_shared_css(theme: dict) -> str:
    marker_col = theme.get("marker", "#34D399")
    hot_col = theme.get("hot", "#FF3B2F")
    is_ed = bool(theme.get("is_editorial", False))
    is_obs = bool(theme.get("is_obsidian_wealth", False))
    card_shadow = (
        css_slab(14)
        if is_ed
        else (
            "0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)"
            if is_obs
            else "0 32px 84px rgba(15, 23, 42, 0.16), 0 8px 24px rgba(37, 99, 235, 0.10)"
        )
    )
    head_extrude = css_extrude(6, theme.get("side", "#CFC7B8")) if is_ed else "none"
    display_font = theme.get("display_font") or (
        "'Bricolage Grotesque', 'Inter', 'Mukta', sans-serif"
        if is_ed
        else ("'Plus Jakarta Sans', 'Inter', 'Mukta', sans-serif" if is_obs else "'Inter', 'Mukta', sans-serif")
    )
    mono_font = theme.get("mono_font") or "'JetBrains Mono', 'Mukta', monospace"
    marker_ink = theme.get("marker_ink", "#111111")
    return f"""
  @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@500;600;700&family=Inter:wght@500;600;700;800;900&family=JetBrains+Mono:wght@600;700&family=Mukta:wght@600;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');
  :root {{
    --canvas-bg: {theme['canvas_bg']};
    --surface-bg: {theme['surface_bg']};
    --surface-alt: {theme['surface_alt']};
    --text-main: {theme['text_main']};
    --text-sub: {theme['text_sub']};
    --accent: {theme['accent']};
    --accent-2: {theme['accent_2']};
    --marker: {marker_col};
    --hot: {hot_col};
    --glow-a: {theme['glow_a']};
    --glow-b: {theme['glow_b']};
    --cap-bg: {theme['cap_bg']};
    --cap-text: {theme['cap_text']};
    --cap-active: {theme['cap_active']};
    --track: {theme['tracking']};
    --persp: {theme['perspective']};
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  #root {{
    position: absolute;
    inset: 0;
    overflow: hidden;
    font-family: {display_font};
    perspective: var(--persp);
    transform-style: preserve-3d;
  }}
  .bg-studio {{
    position: absolute;
    inset: 0;
    background: var(--canvas-bg);
    overflow: hidden;
  }}
  .bg-dark {{
    position: absolute;
    inset: 0;
    background: var(--canvas-bg);
    overflow: hidden;
  }}
  .glow-tr {{
    position: absolute;
    right: -180px;
    top: -120px;
    width: 780px;
    height: 780px;
    border-radius: 50%;
    background: radial-gradient(circle, var(--glow-a) 0%, rgba(96,165,250,0.04) 50%, rgba(0,0,0,0) 72%);
    filter: blur(42px);
    pointer-events: none;
  }}
  .glow-bl {{
    position: absolute;
    left: -180px;
    bottom: -120px;
    width: 780px;
    height: 780px;
    border-radius: 50%;
    background: radial-gradient(circle, var(--glow-b) 0%, rgba(59,130,246,0.05) 48%, rgba(0,0,0,0) 72%);
    filter: blur(42px);
    pointer-events: none;
  }}
  .glow-horizon {{
    position: absolute;
    left: 140px;
    bottom: -220px;
    width: 800px;
    height: 540px;
    border-radius: 50%;
    background: radial-gradient(circle, {'rgba(59,130,246,0.12) 0%, rgba(200,169,106,0.06) 45%, rgba(0,0,0,0) 72%' if is_obs else 'rgba(37,99,235,0.52) 0%, rgba(59,130,246,0.18) 45%, rgba(0,0,0,0) 72%'});
    filter: blur(48px);
    pointer-events: none;
  }}
  .broll-scrim {{
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(2,6,18,0.82) 0%, rgba(6,11,24,0.62) 48%, rgba(2,6,18,0.90) 100%);
    pointer-events: none;
  }}
  .tex-dot-matrix {{
    position: absolute;
    inset: 0;
    background-image: radial-gradient(rgba(255, 255, 255, 0.03) 1.5px, transparent 1.5px);
    background-size: 24px 24px;
    pointer-events: none;
  }}
  .tex-arch-grid {{
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(15, 23, 42, 0.035) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(15, 23, 42, 0.035) 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none;
  }}
  .tex-micro-mesh {{
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 50%, transparent 55%, rgba(0, 0, 0, 0.22) 100%),
                repeating-linear-gradient(45deg, rgba(255, 255, 255, 0.025) 0 1px, transparent 1px 18px);
    pointer-events: none;
  }}
  .safe-stage {{
    position: absolute;
    left: 80px;
    top: 288px;
    width: 920px;
    height: 1000px;
    max-height: 1020px;
    display: flex;
    flex-direction: column;
    align-items: center;
    perspective: 1200px;
    transform-style: preserve-3d;
  }}
  .kicker {{
    font-family: {mono_font};
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 12px;
    text-align: center;
  }}
  .headline {{
    font-family: {display_font};
    font-size: 58px;
    font-weight: 700;
    letter-spacing: var(--track);
    line-height: 1.12;
    color: var(--text-main);
    text-shadow: {head_extrude};
    text-align: center;
    margin-bottom: 28px;
  }}
  .headline-dark {{ color: #F4F6FA; text-shadow: none; }}
  .accent-blue {{ color: var(--accent); }}
  .accent-green {{ color: {'var(--accent)' if is_obs else 'var(--accent-2)'}; }}
  .accent-red {{ color: #EF4444; }}
  .hl-wrap {{
    position: relative;
    display: inline-block;
    white-space: nowrap;
    padding: 0 6px;
  }}
  .hl-bar {{
    position: absolute;
    left: -0.04em;
    right: -0.04em;
    top: 0.12em;
    bottom: 0.04em;
    background: var(--marker);
    border-radius: 10px;
    transform-origin: left center;
    z-index: 0;
  }}
  .hl-txt {{
    position: relative;
    z-index: 1;
    color: {marker_ink};
    text-shadow: none;
  }}
  .float-card {{
    width: 860px;
    border-radius: 30px;
    background: var(--surface-bg);
    border: {theme['border']};
    box-shadow: {card_shadow};
    overflow: hidden;
  }}
  .chrome-sphere {{
    position: absolute;
    right: -60px;
    top: 120px;
    pointer-events: none;
    filter: blur(1px);
  }}
  .chrome-ring {{
    position: absolute;
    left: -80px;
    bottom: 360px;
    pointer-events: none;
    filter: blur(2px);
    opacity: 0.92;
  }}
  .film-grain {{
    position: absolute;
    inset: 0;
    mix-blend-mode: multiply;
    opacity: 0.055;
    pointer-events: none;
  }}
"""


def find_word_start(beat: dict, keyword: str, fallback: float) -> float:
    needle = keyword.lower()
    for w in beat["words"]:
        if needle in w["text"].lower():
            return round(float(w["start"]), 3)
    return round(fallback, 3)


def find_any_word_start(beat: dict, keywords: list[str] | tuple[str, ...], fallback: float) -> float:
    for kw in keywords:
        needle = kw.lower()
        for w in beat.get("words", []):
            if needle in w["text"].lower():
                return round(float(w["start"]), 3)
    return round(fallback, 3)


def format_headline_accent(text: str, accent_cls: str = "accent-blue", theme: dict | None = None) -> str:
    raw = text.strip()
    if "*" in raw:
        parts = re.split(r"(\*[^*]+\*)", raw)
        out = []
        for p in parts:
            if not p:
                continue
            if p.startswith("*") and p.endswith("*") and len(p) > 2:
                inner = html.escape(p[1:-1])
                out.append(
                    f'<span class="hl-wrap"><span class="hl-bar"></span><span class="hl-txt">{inner}</span></span>'
                )
            else:
                out.append(html.escape(p))
        return "".join(out)
    clean = html.escape(raw)
    words = clean.split()
    if len(words) <= 2:
        return f'<span class="{accent_cls}">{clean}</span>'
    split_at = max(1, len(words) - 2)
    return " ".join(words[:split_at]) + f' <span class="{accent_cls}">{" ".join(words[split_at:])}</span>'


def wrap_scene(comp_id: str, style: str, body: str, script: str, theme: dict | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    shared_css = build_shared_css(th)
    marker_js = f"""
      const hlBars = document.querySelectorAll("#{comp_id} .hl-bar");
      if (hlBars.length) {{
        tl.fromTo(hlBars, {{ skewX: -7, scaleX: 0 }}, {{ skewX: -7, scaleX: 1, duration: 0.34, stagger: 0.14, ease: "expo.out" }}, 0.14);
      }}
      const cSph = document.getElementById("{comp_id}-csph");
      if (cSph) {{
        tl.to(cSph, {{ y: 24, x: -12, duration: 2.6, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0.0);
      }}
      const cRng = document.getElementById("{comp_id}-crng");
      if (cRng) {{
        tl.to(cRng, {{ rotationZ: 36, y: -18, duration: 2.8, ease: "sine.inOut" }}, 0.0);
      }}
      if (window.MotionSuperpowers && window.MotionSuperpowers.reactBitsPrimitives) {{
        const _tid = "{th.get('id', '')}";
        if (_tid === "apple_studio" || _tid === "spatial_glass_3d") {{
          window.MotionSuperpowers.reactBitsPrimitives.rbAuroraBackdrop("#{comp_id} .bg-studio", tl, {{ duration: Math.max(tl.duration(), 3.0) }});
        }}
      }}
      if ("{comp_id}" !== "captions") {{
        const _rootEl = document.querySelector("#{comp_id} #root") || document.getElementById("root");
        const _driftDur = Math.max(tl.duration(), 2.8);
        if (_rootEl) {{
          tl.fromTo(_rootEl, {{ scale: 1.00 }}, {{ scale: 1.035, duration: _driftDur, ease: "none", transformOrigin: "50% 42%" }}, 0.0);
        }}
      }}
    """
    return f"""<template>
  <style>
{shared_css}
{style}
  </style>
  <div id="root" data-composition-id="{comp_id}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
{marker_js}
    window.__timelines["{comp_id}"] = tl;
  </script>
</template>
"""


def bg_backdrop_html(theme: dict, broll_src: str | None = None, comp_id: str = "scene") -> str:
    if broll_src:
        return (
            f'<video src="{broll_src}" muted playsinline loop '
            f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;"></video>'
            '<div class="broll-scrim"></div>'
        )
    parts = [
        '<div class="glow-tr" data-layout-allow-overflow></div>',
        '<div class="glow-bl" data-layout-allow-overflow></div>',
    ]
    tex_mode = theme.get("texture_mode", "")
    if tex_mode == "dot_matrix":
        parts.append(
            f"""<div class="tex-dot-matrix" data-layout-ignore></div>
            <svg class="film-grain" style="opacity:0.025;" width="1080" height="1920" data-layout-ignore>
              <filter id="{comp_id}-fg"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="3" /></filter>
              <rect width="1080" height="1920" filter="url(#{comp_id}-fg)" />
            </svg>"""
        )
    elif tex_mode == "arch_grid":
        parts.append('<div class="tex-arch-grid" data-layout-ignore></div>')
    elif tex_mode == "micro_mesh":
        parts.append('<div class="tex-micro-mesh" data-layout-ignore></div>')

    if not theme.get("is_dark", False) and tex_mode != "arch_grid":
        parts.append(
            f"""
            <svg id="{comp_id}-csph" class="chrome-sphere" width="230" height="230" viewBox="0 0 100 100" data-layout-ignore>
              <defs>
                <radialGradient id="{comp_id}-csg" cx="0.34" cy="0.3" r="0.75">
                  <stop offset="0" stop-color="#FFFFFF" />
                  <stop offset="0.28" stop-color="#E9EBEE" />
                  <stop offset="0.58" stop-color="#9DA3AB" />
                  <stop offset="0.82" stop-color="#4D535B" />
                  <stop offset="1" stop-color="#C8CCD1" />
                </radialGradient>
              </defs>
              <circle cx="50" cy="50" r="44" fill="url(#{comp_id}-csg)" />
              <ellipse cx="34" cy="28" rx="13" ry="8" fill="rgba(255,255,255,0.88)" transform="rotate(-30 34 28)" />
            </svg>
            <div id="{comp_id}-crng" class="chrome-ring" style="width:270px;height:270px;transform:perspective(900px) rotateX(64deg) rotateZ(-14deg);" data-layout-ignore>
              <svg width="270" height="270" viewBox="0 0 100 100">
                <defs>
                  <linearGradient id="{comp_id}-crg" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0" stop-color="#FFFFFF" />
                    <stop offset="0.25" stop-color="#B9BEC5" />
                    <stop offset="0.50" stop-color="#F4F5F7" />
                    <stop offset="0.72" stop-color="#6E747C" />
                    <stop offset="1" stop-color="#8A9098" />
                  </linearGradient>
                </defs>
                <circle cx="50" cy="50" r="38" fill="none" stroke="url(#{comp_id}-crg)" stroke-width="15" />
              </svg>
            </div>
            <svg class="film-grain" width="1080" height="1920" data-layout-ignore>
              <filter id="{comp_id}-fg"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="3" /></filter>
              <rect width="1080" height="1920" filter="url(#{comp_id}-fg)" />
            </svg>
            """
        )
    return "".join(parts)


def tpl_hook_expand(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_mid = find_word_start(beat, "beat", min(1.5, dur * 0.45))
    t_end = max(1.2, dur - 1.0)
    title_html = format_headline_accent(beat["onScreen"] or "Beat Big Wealth Firms Solo", "accent-blue", th)
    dev_shadow = css_slab(12) if th.get("is_editorial") else "0 34px 90px rgba(15,23,42,0.16), 0 8px 24px rgba(37,99,235,0.10)"
    pill_bg = "#FFFFFF" if th.get("is_editorial") else "#F1F5F9"
    pill_shadow = css_slab(4) if th.get("is_editorial") else "0 6px 18px rgba(15,23,42,0.06)"
    style = f"""
      .b1-grid-box {{
        position: relative;
        width: 840px;
        padding: 24px 20px;
        display: flex;
        flex-direction: column;
        align-items: center;
      }}
      .b1-dash-h {{ position: absolute; left: -120px; right: -120px; height: 1px; border-top: 1.5px dashed rgba(37,99,235,0.34); }}
      .b1-dash-v {{ position: absolute; top: -120px; bottom: -460px; width: 1px; border-left: 1.5px dashed rgba(37,99,235,0.34); }}
      .b1-handle {{ position: absolute; width: 12px; height: 12px; border-radius: 2px; background: var(--accent); }}
      .b1-pills {{
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        justify-content: center;
        margin: 22px 0 24px 0;
      }}
      .b1-pill {{
        padding: 10px 22px;
        border-radius: 999px;
        background: {pill_bg};
        color: #0F172A;
        font-size: 26px;
        font-weight: 760;
        box-shadow: {pill_shadow};
      }}
      .b1-device {{
        width: 860px;
        height: 390px;
        border-radius: 30px;
        overflow: hidden;
        background: #FFFFFF;
        padding: 16px 20px;
        box-shadow: {dev_shadow};
      }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">WYLTH AI OS • BY A3 TECH</div>
        <div id="{comp_id}-grid" class="b1-grid-box">
          <div class="b1-dash-h" style="top:0" data-layout-allow-overflow></div>
          <div class="b1-dash-h" style="bottom:0" data-layout-allow-overflow></div>
          <div class="b1-dash-v" style="left:0" data-layout-allow-overflow></div>
          <div class="b1-dash-v" style="right:0" data-layout-allow-overflow></div>
          <div class="b1-handle" style="top:-6px;left:-6px"></div>
          <div class="b1-handle" style="top:-6px;right:-6px"></div>
          <div class="b1-handle" style="bottom:-6px;left:-6px"></div>
          <div class="b1-handle" style="bottom:-6px;right:-6px"></div>
          <h1 id="{comp_id}-title" class="headline" style="margin-bottom:0;font-size:60px;">{title_html}</h1>
        </div>
        <div class="b1-pills">
          <div id="{comp_id}-p1" class="b1-pill">Mutual Funds</div>
          <div id="{comp_id}-p2" class="b1-pill">Bonds &amp; FDs</div>
          <div id="{comp_id}-p3" class="b1-pill">Pre-IPO</div>
          <div id="{comp_id}-p4" class="b1-pill">Insurance</div>
          <div id="{comp_id}-p5" class="b1-pill">LAMF</div>
          <div id="{comp_id}-p6" class="b1-pill" style="background:var(--marker);color:#111111;">Wylth AI</div>
        </div>
        <div id="{comp_id}-card" class="b1-device">
          <svg id="{comp_id}-chart" style="width:100%;height:100%;display:block;" data-layout-ignore></svg>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-grid", {{ scale: 1.08, opacity: 1, y: 10 }}, {{ scale: 1, opacity: 1, y: 0, duration: 0.36, ease: "power4.out" }}, 0.0);
      tl.fromTo("#{comp_id}-kicker", {{ opacity: 1, y: -6, scale: 0.98 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.24, ease: "power3.out" }}, 0.0);
      tl.fromTo(["#{comp_id}-p1","#{comp_id}-p2","#{comp_id}-p3","#{comp_id}-p4","#{comp_id}-p5","#{comp_id}-p6"],
        {{ opacity: 0, y: 20, scale: 0.88 }},
        {{ opacity: 1, y: 0, scale: 1, duration: 0.26, stagger: 0.05, ease: "back.out(1.4)" }}, 0.14);
      tl.fromTo("#{comp_id}-card",
        {{ opacity: 0, y: 48, scale: 0.92, rotationX: 12 }},
        {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.45, ease: "power4.out" }}, 0.22);
      if (window.MotionSuperpowers) {{
        const _isDrain = {"true" if any(k in f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower() for k in ("drain","silent","losing","leak","redemption")) else "false"};
        const _fn = _isDrain ? "animAumLeakGraph" : "animCompoundingGraph";
        window.MotionSuperpowers[_fn]("#{comp_id}-chart", tl, {min(0.65, t_mid):.2f}, {{ dark: false, duration: {max(1.8, dur - 0.85):.2f} }});
      }}
      tl.to("#{comp_id}-stage", {{ scale: 1.06, y: -18, opacity: 0, duration: 0.20, ease: "power3.in" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_kinetic_wipe(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_leave = find_word_start(beat, "leave", 0.45)
    t_wipe = max(t_leave + 0.65, find_word_start(beat, "excel", dur * 0.52))
    title_html = format_headline_accent(beat["onScreen"] or "Single-Asset + Excel Chaos", "accent-red")
    style = """
      .b2-legacy {
        width: 820px;
        border-radius: 28px;
        background: #F8FAFC;
        padding: 34px 38px;
        box-shadow: 0 28px 72px rgba(15,23,42,0.10);
        position: relative;
      }
      .b2-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 20px 0;
      }
      .b2-name { font-size: 32px; font-weight: 800; color: #0F172A; }
      .b2-badge {
        font-family: 'JetBrains Mono', monospace;
        font-size: 22px;
        font-weight: 700;
        color: #DC2626;
        background: #FEE2E2;
        padding: 8px 18px;
        border-radius: 999px;
      }
      .b2-slash {
        position: absolute;
        left: 36px;
        right: 36px;
        top: 50%;
        height: 6px;
        border-radius: 6px;
        background: #EF4444;
        transform-origin: left center;
      }
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:#DC2626;">WHY CLIENTS WALK AWAY</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div id="{comp_id}-card" class="b2-legacy">
          <div class="b2-row"><span class="b2-name">Mutual-Fund-Only Shelf</span><span class="b2-badge" data-layout-ignore>LIMITED</span></div>
          <div class="b2-row"><span class="b2-name">Manual Excel Reporting</span><span class="b2-badge" data-layout-ignore>SLOW</span></div>
          <div class="b2-row"><span class="b2-name">Scattered WhatsApp Threads</span><span class="b2-badge" data-layout-ignore>MANUAL</span></div>
          <div class="b2-row"><span class="b2-name">BSE / NSE / MFU Logins</span><span class="b2-badge" data-layout-ignore>3 TABS</span></div>
          <div id="{comp_id}-slash" class="b2-slash"></div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-kicker", {{ opacity: 0, y: -14, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.25, ease: "power3.out" }}, 0.03);
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power4.out" }}, 0.08);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 44, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.44, ease: "power4.out" }}, 0.22);
      tl.fromTo("#{comp_id}-slash", {{ scaleX: 0, opacity: 0 }}, {{ scaleX: 1, opacity: 1, duration: 0.34, ease: "expo.out" }}, {t_wipe:.2f});
      tl.to("#{comp_id}-card", {{ opacity: 0, x: -90, rotation: -3, duration: 0.38, ease: "power3.in" }}, {min(dur - 0.45, t_wipe + 0.42):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_multi_shelf(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_fan = find_word_start(beat, "bonds", min(1.3, dur * 0.35))
    title_html = format_headline_accent(beat["onScreen"] or "6 Assets · One Platform", "accent-blue")
    style = """
      .b3-win {
        width: 860px;
        border-radius: 30px;
        overflow: hidden;
        background: #FFFFFF;
        padding: 28px 30px;
        box-shadow: 0 34px 86px rgba(15,23,42,0.15);
      }
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">MULTI-ASSET WEALTH SHELF</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div id="{comp_id}-win" class="b3-win">
          <div id="{comp_id}-matrix"></div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-kicker", {{ opacity: 0, y: -14, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.24, ease: "power3.out" }}, 0.03);
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.93 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.38, ease: "power4.out" }}, 0.08);
      tl.fromTo("#{comp_id}-win", {{ opacity: 0, y: 44, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.44, ease: "power4.out" }}, 0.16);
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.animMultiAssetMatrix("#{comp_id}-matrix", tl, {max(0.22, t_fan * 0.45):.2f}, {{ dark: false }});
      }}
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_slot_cart(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_cart = find_word_start(beat, "cart", 2.2)
    t_tax = find_word_start(beat, "tax", 3.2)
    title_html = format_headline_accent(beat["onScreen"] or "One Cart · Live *Tax Preview*", "accent-blue", th)
    slot_shadow = css_slab(8) if th.get("is_editorial") else "inset 0 2px 12px rgba(15,23,42,0.06)"
    img_shadow = css_slab(12) if th.get("is_editorial") else "0 34px 86px rgba(15,23,42,0.15)"
    slot_bg = "#FFFFFF" if th.get("is_editorial") else "#F1F5F9"
    style = f"""
      .b4-slot-box {{
        width: 820px;
        height: 112px;
        border-radius: 28px;
        background: {slot_bg};
        overflow: hidden;
        position: relative;
        margin-bottom: 24px;
        box-shadow: {slot_shadow};
      }}
      .b4-track {{
        display: flex;
        flex-direction: column;
        align-items: center;
      }}
      .b4-item {{
        height: 112px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
        font-weight: 850;
        color: #0F172A;
        letter-spacing: -0.03em;
      }}
      .b4-item-win {{ color: #2563EB; }}
      .b4-tags {{ display: flex; gap: 16px; margin-bottom: 22px; flex-wrap: wrap; justify-content: center; }}
      .b4-tag {{
        padding: 12px 26px;
        border-radius: 999px;
        font-size: 27px;
        font-weight: 800;
        background: #ECFDF5;
        color: #047857;
        box-shadow: 0 8px 22px rgba(16,185,129,0.14);
      }}
      .b4-img-wrap {{
        position: relative;
        width: 860px;
        height: 410px;
        border-radius: 30px;
        overflow: hidden;
        padding: 18px 22px;
        background: #FFFFFF;
        box-shadow: {img_shadow};
      }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">PLACE ORDER 2.0</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div class="b4-slot-box">
          <div id="{comp_id}-track" class="b4-track">
            <div class="b4-item" data-layout-ignore>BSE Star MF</div>
            <div class="b4-item" data-layout-ignore>NSE MF</div>
            <div class="b4-item" data-layout-ignore>MFU Portal</div>
            <div class="b4-item b4-item-win">1 Unified Cart</div>
          </div>
        </div>
        <div class="b4-tags">
          <div id="{comp_id}-t1" class="b4-tag">Live LTCG / STCG Impact</div>
          <div id="{comp_id}-t2" class="b4-tag" style="background:var(--marker);color:#111111;">Live XIRR Preview</div>
        </div>
        <div id="{comp_id}-card" class="b4-img-wrap">
          <svg id="{comp_id}-flow" style="width:100%;height:100%;display:block;" data-layout-ignore></svg>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power4.out" }}, 0.04);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 50, scale: 0.92, rotationX: 12 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.50, ease: "power4.out" }}, 0.20);
      tl.to("#{comp_id}-track", {{ y: -112, duration: 0.28, ease: "power3.out" }}, 0.55);
      tl.to("#{comp_id}-track", {{ y: -224, duration: 0.28, ease: "power3.out" }}, 1.15);
      tl.to("#{comp_id}-track", {{ y: -336, duration: 0.36, ease: "back.out(1.3)" }}, {max(1.5, t_cart - 0.15):.2f});
      tl.fromTo(["#{comp_id}-t1","#{comp_id}-t2"], {{ opacity: 0, y: 18, scale: 0.90 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.30, stagger: 0.12, ease: "back.out(1.4)" }}, {max(2.2, t_tax - 0.12):.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.animOrderFlowGraph("#{comp_id}-flow", tl, 0.26, {{ dark: false }});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-card", tl, 0.50);
      }}
      tl.to("#{comp_id}-stage", {{ scale: 1.06, y: -18, opacity: 0, duration: 0.20, ease: "power3.in" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_churn_deck(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_churn = find_word_start(beat, "churn", 0.9)
    t_deck = find_word_start(beat, "pitch", min(3.0, dur * 0.52))
    title_html = html.escape(beat["onScreen"] or "AI Churn + AI Pitch Decks")
    style = """
      .b5-scan-card {
        position: relative;
        width: 860px;
        border-radius: 30px;
        background: #FFFFFF;
        padding: 24px 28px;
        box-shadow: 0 36px 90px rgba(37,99,235,0.28);
        overflow: hidden;
      }
      .b5-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 16px;
      }
      .b5-label { font-size: 28px; font-weight: 850; color: #0F172A; }
      .b5-badge {
        padding: 10px 22px;
        border-radius: 999px;
        background: #F1F5F9;
        color: #475569;
        font-size: 26px;
        font-weight: 850;
      }
      .b5-shot { width: 100%; height: 280px; border-radius: 18px; object-fit: cover; display: block; }
      .b5-laser {
        position: absolute;
        left: 0;
        right: 0;
        top: 0;
        height: 6px;
        background: linear-gradient(90deg, rgba(59,130,246,0), #3B82F6 35%, #60A5FA 50%, #3B82F6 65%, rgba(59,130,246,0));
        box-shadow: 0 0 28px 8px rgba(59,130,246,0.65);
        opacity: 0;
      }
      .b5-deck {
        width: 860px;
        margin-top: 22px;
        border-radius: 28px;
        background: rgba(255,255,255,0.08);
        padding: 26px 32px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        color: #FFFFFF;
      }
      .b5-deck-title { font-size: 32px; font-weight: 850; margin-bottom: 4px; }
      .b5-deck-sub { font-size: 24px; color: #CBD5E1; }
      .b5-deck-pill {
        padding: 12px 24px;
        border-radius: 999px;
        background: #10B981;
        color: #FFFFFF;
        font-size: 24px;
        font-weight: 850;
      }
    """
    body = f"""
    <div class="bg-dark">
      <div class="glow-horizon" data-layout-allow-overflow></div>
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.14;" data-layout-ignore></canvas>
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:#60A5FA;">WYLTH AI RETENTION &amp; PITCH</div>
        <h2 id="{comp_id}-title" class="headline headline-dark">{title_html}</h2>
        <div id="{comp_id}-card" class="b5-scan-card">
          <div class="b5-top">
            <span class="b5-label">Client Churn Score + LAMF Compounding</span>
            <span id="{comp_id}-score" class="b5-badge">0–100 AI Risk</span>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1.15fr;gap:14px;align-items:center;">
            <svg id="{comp_id}-gauge" style="width:100%;height:260px;display:block;" data-layout-ignore></svg>
            <svg id="{comp_id}-comp" style="width:100%;height:260px;display:block;" data-layout-ignore></svg>
          </div>
          <div id="{comp_id}-laser" class="b5-laser"></div>
        </div>
        <div id="{comp_id}-deck" class="b5-deck">
          <div>
            <div class="b5-deck-title">AI Client Pitch Decks</div>
            <div class="b5-deck-sub">Ready without spending hours in slides</div>
          </div>
          <div class="b5-deck-pill" data-layout-ignore>PROPOSAL</div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power4.out" }}, 0.04);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 50, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power4.out" }}, 0.18);
      tl.fromTo("#{comp_id}-laser", {{ opacity: 0, y: 0 }}, {{ opacity: 1, duration: 0.10 }}, {t_churn:.2f});
      tl.to("#{comp_id}-laser", {{ y: 340, duration: 0.72, ease: "power2.inOut" }}, {t_churn + 0.04:.2f});
      tl.to("#{comp_id}-laser", {{ opacity: 0, duration: 0.14 }}, {t_churn + 0.78:.2f});
      tl.to("#{comp_id}-score", {{ backgroundColor: "#FEF2F2", color: "#DC2626", scale: 1.07, duration: 0.24, ease: "back.out(1.4)" }}, {t_churn + 0.32:.2f});
      tl.fromTo("#{comp_id}-deck", {{ opacity: 0, y: 36, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power4.out" }}, {max(1.8, t_deck - 0.15):.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0x00f0ff, coreColor: 0x2563eb, haloColor: 0x38bdf8 }});
        window.MotionSuperpowers.animChurnGauge("#{comp_id}-gauge", 87, tl, 0.22, {{ dark: false }});
        window.MotionSuperpowers.animCompoundingGraph("#{comp_id}-comp", tl, 0.38, {{ dark: false }});
      }}
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_counter_app(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_app = find_word_start(beat, "app", min(3.2, dur * 0.56))
    style = """
      .b6-counter-row {
        display: flex;
        align-items: baseline;
        justify-content: center;
        gap: 18px;
        margin-bottom: 18px;
      }
      .b6-num {
        font-size: 96px;
        font-weight: 900;
        letter-spacing: -0.05em;
        color: #2563EB;
        font-variant-numeric: tabular-nums;
      }
      .b6-unit { font-size: 38px; font-weight: 850; color: #0F172A; }
      .b6-r360 {
        width: 860px;
        height: 410px;
        border-radius: 30px;
        overflow: hidden;
        background: #FFFFFF;
        box-shadow: 0 32px 84px rgba(15,23,42,0.14);
      }
      .b6-r360 img { width: 100%; height: 100%; object-fit: cover; display: block; }
      #""" + comp_id + """-step2 {
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        opacity: 0;
      }
      .b6-phone {
        width: 600px;
        border-radius: 44px;
        background: #0F172A;
        padding: 30px;
        color: #FFFFFF;
        box-shadow: 0 40px 96px rgba(15,23,42,0.28);
      }
      .b6-app-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
      }
      .b6-brand { font-size: 32px; font-weight: 850; }
      .b6-live { font-size: 20px; font-weight: 700; color: #34D399; background: rgba(16,185,129,0.16); padding: 6px 14px; border-radius: 999px; }
      .b6-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
      .b6-tile {
        background: rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 20px 18px;
        font-size: 26px;
        font-weight: 760;
      }
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div class="safe-stage">
        <div id="{comp_id}-step1" style="width:100%;display:flex;flex-direction:column;align-items:center;">
          <div class="kicker">RESEARCH 360 + OVERLAP</div>
          <div id="{comp_id}-scring" style="display:flex;justify-content:center;margin:14px 0 22px 0;"></div>
          <div style="width:820px;background:#FFFFFF;border-radius:26px;padding:20px 24px;box-shadow:0 24px 60px rgba(15,23,42,0.12);">
            <svg id="{comp_id}-comp" style="width:100%;height:260px;display:block;" data-layout-ignore></svg>
          </div>
        </div>
        <div id="{comp_id}-step2">
          <div class="kicker">WHITE-LABEL MOBILE APP</div>
          <h2 class="headline" style="margin-bottom:24px;">Your Own <span class="accent-blue">Branded App</span></h2>
          <div id="{comp_id}-matrix" style="width:840px;background:#FFFFFF;border-radius:30px;padding:28px;box-shadow:0 30px 76px rgba(15,23,42,0.14);"></div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-step1", {{ opacity: 0, y: 28, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power4.out" }}, 0.03);
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.animSchemeCounterRing("#{comp_id}-scring", tl, 0.12, {{ dark: false }});
        window.MotionSuperpowers.animCompoundingGraph("#{comp_id}-comp", tl, 0.25, {{ dark: false }});
        window.MotionSuperpowers.animMultiAssetMatrix("#{comp_id}-matrix", tl, {max(0.4, t_app):.2f}, {{ dark: false }});
      }}
      tl.to("#{comp_id}-step1", {{ opacity: 0, scale: 0.94, y: -22, duration: 0.24, ease: "power3.in" }}, {t_app - 0.18:.2f});
      tl.fromTo("#{comp_id}-step2", {{ opacity: 0, scale: 0.92, y: 36 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.44, ease: "power4.out" }}, {t_app - 0.02:.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_obsidian_price(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["obsidian_jarvis"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_obs = bool(th.get("is_obsidian_wealth", False))
    t_yours = find_any_word_start(beat, ("clients", "yours"), 1.65)
    t_price = find_any_word_start(beat, ("about", "ten", "thousand"), min(3.4, dur * 0.56))
    t_l2 = max(0.85, min(dur - 2.35, t_yours - 0.15))
    t_pr = max(t_l2 + 0.70, min(dur - 1.35, t_price - 0.08))
    style = f"""
      .b7-wrap {{ position: relative; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding-top: 28px; height: 100%; }}
      .b7-stack {{ display: flex; flex-direction: column; align-items: center; margin-top: {'360px' if is_obs else '0px'}; }}
      .b7-line {{ font-size: {'68px' if is_obs else '62px'}; font-weight: 700; letter-spacing: -0.025em; color: #F4F6FA; line-height: 1.12; text-align: center; }}
      .b7-hide {{ opacity: 0; }}
      .b7-price-block {{ position: absolute; left: 0; right: 0; top: {'250px' if is_obs else '190px'}; display: flex; flex-direction: column; align-items: center; }}
      .b7-price {{ font-family: 'JetBrains Mono', 'Inter', 'Mukta', sans-serif; font-variant-numeric: tabular-nums; font-size: 84px; font-weight: 700; letter-spacing: -0.03em; color: {'#C8A96A' if is_obs else '#34D399'}; text-align: center; opacity: 0; }}
      .b7-sub {{ font-size: 28px; font-weight: 600; color: #94A3B8; text-align: center; margin-top: 8px; opacity: 0; }}
    """
    body = f"""
    <div class="bg-dark">
      <div class="glow-tr" data-layout-allow-overflow></div>
      <div class="glow-horizon" data-layout-allow-overflow></div>
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-wrap" class="safe-stage b7-wrap">
        <div id="{comp_id}-stack" class="b7-stack">
          <div id="{comp_id}-l1" class="b7-line">The platform is <span class="accent-blue">ours.</span></div>
          <div id="{comp_id}-l2" class="b7-line b7-hide">The clients are <span style="color:#3B82F6;">yours.</span></div>
        </div>
        <div class="b7-price-block">
          <div id="{comp_id}-pr" class="b7-price">~&#8377;10,000</div>
          <div id="{comp_id}-sub" class="b7-sub">Per year flat • Not AUM-linked</div>
          <div id="{comp_id}-feebar" style="width:920px;margin-top:22px;"></div>
        </div>
      </div>
    </div>
    """
    stack_shift = f"tl.to('#{comp_id}-stack', {{ y: -360, scale: 0.86, duration: 0.56, ease: 'expo.out' }}, {max(2.0, t_pr - 0.14):.2f});" if is_obs else ""
    script = f"""
      tl.fromTo("#{comp_id}-l1", {{ opacity: 0, y: 26, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.06);
      tl.fromTo("#{comp_id}-l2", {{ opacity: 0, y: 26, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out", immediateRender: false }}, {t_l2:.2f});
      {stack_shift}
      tl.fromTo(["#{comp_id}-pr","#{comp_id}-sub"], {{ opacity: 0, y: 28, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.48, stagger: 0.10, ease: "expo.out", immediateRender: false }}, {t_pr:.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0xc8a96a, coreColor: 0x3b82f6, haloColor: 0x94a3b8 }});
        window.MotionSuperpowers.animFeeBarChart("#{comp_id}-feebar", tl, {max(1.2, t_pr - 0.04):.2f}, {{ dark: true }});
      }}
      tl.to("#{comp_id}-wrap", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_cta_search(beat: dict, theme: dict | None = None, broll_src: str | None = None) -> str:
    th = theme or TEMPLATE_THEMES["apple_studio"]
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_book = find_word_start(beat, "book", min(1.8, dur * 0.42))
    t_url = find_word_start(beat, "wylth.com", min(3.0, dur * 0.68))
    pill_shadow = css_slab(10) if th.get("is_editorial") else "0 28px 72px rgba(15,23,42,0.14), 0 8px 20px rgba(37,99,235,0.14)"
    style = f"""
      .b8-flash {{
        position: absolute;
        inset: 0;
        background: linear-gradient(135deg, #2563EB 0%, #10B981 100%);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 0 110px;
        opacity: 0;
      }}
      .b8-flash-txt {{ font-size: 64px; font-weight: 900; letter-spacing: -0.04em; color: #FFFFFF; text-align: center; }}
      .b8-cut-pill {{
        margin-top: 22px;
        padding: 12px 28px;
        border-radius: 999px;
        background: rgba(0,0,0,0.22);
        color: #FECACA;
        font-size: 32px;
        font-weight: 800;
        text-decoration: line-through;
      }}
      .b8-cta-pill {{
        display: inline-flex;
        align-items: center;
        gap: 16px;
        padding: 18px 34px;
        border-radius: 999px;
        background: #FFFFFF;
        box-shadow: {pill_shadow};
        margin-top: 28px;
      }}
      .b8-url {{ font-size: 40px; font-weight: 850; color: #0F172A; letter-spacing: -0.03em; }}
      .b8-btn {{
        background: linear-gradient(120deg, #2563EB 0%, #10B981 100%);
        color: #FFFFFF;
        padding: 14px 30px;
        border-radius: 999px;
        font-size: 30px;
        font-weight: 800;
      }}
    """
    is_dark = bool(th.get("is_dark"))
    logo_wrap_style = "background:#FFFFFF;padding:14px 30px;border-radius:22px;margin-bottom:24px;" if is_dark else "margin-bottom:24px;"
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <div id="{comp_id}-flash" class="b8-flash">
        <div class="b8-flash-txt">Zero Share of Your AUM</div>
        <div class="b8-cut-pill">% of AUM Fee</div>
      </div>
      <div id="{comp_id}-end" class="safe-stage" style="justify-content:center;opacity:0;">
        <div style="{logo_wrap_style}">
          <img src="assets/wylth/wylth-logo-alpha.png" style="height:88px;width:auto;display:block;" alt="Wylth" />
        </div>
        <div class="headline {'headline-dark' if is_dark else ''}" style="font-size:50px;margin-bottom:8px;">{format_headline_accent("Zero AUM Cut. *Your Brand.*", "accent-blue", th)}</div>
        <div id="{comp_id}-pill" class="b8-cta-pill" style="position:relative;">
          <span id="{comp_id}-url" class="b8-url">wylth.com</span>
          <span id="{comp_id}-btn" class="b8-btn" data-layout-ignore>Book a demo</span>
        </div>
      </div>
    </div>
    """
    t_hold = max(2.2, t_url - 0.10)
    script = f"""
      tl.fromTo("#{comp_id}-flash", {{ opacity: 0, scale: 1.04 }}, {{ opacity: 1, scale: 1, duration: 0.16, ease: "power4.out" }}, 0.02);
      tl.to("#{comp_id}-flash", {{ opacity: 0, scale: 0.96, duration: 0.22, ease: "power3.in" }}, {max(0.85, t_book - 0.22):.2f});
      tl.fromTo("#{comp_id}-end", {{ opacity: 0, scale: 0.92, y: 24 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.42, ease: "power4.out" }}, {max(1.05, t_book - 0.04):.2f});
      tl.fromTo("#{comp_id}-pill", {{ scale: 0.94 }}, {{ scale: 1.04, duration: 0.30, ease: "back.out(1.4)" }}, {t_hold:.2f});
      tl.to("#{comp_id}-btn", {{ scale: 0.92, duration: 0.10, yoyo: true, repeat: 1 }}, {min(dur - 0.38, t_hold + 0.35):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_cursor_zoom(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_click = find_word_start(beat, "cart", min(1.8, dur * 0.48))
    title_html = format_headline_accent(beat["onScreen"] or "Unified Execution Flow", "accent-blue")
    style = f"""
      .cz-board {{
        position: relative;
        width: 860px;
        height: 520px;
        border-radius: 30px;
        background: var(--surface-bg);
        padding: 20px;
        box-shadow: 0 36px 92px rgba(15,23,42,0.18);
        transform-style: preserve-3d;
        overflow-x: hidden;
        overflow-y: auto;
        scrollbar-width: none;
      }}
      .cz-board::-webkit-scrollbar {{ display: none; }}
      .cz-board img {{ width: 100%; height: 640px; object-fit: cover; border-radius: 20px; display: block; }}
      .cz-btn {{
        position: absolute;
        right: 46px;
        bottom: 46px;
        background: var(--accent);
        color: #FFFFFF;
        font-size: 26px;
        font-weight: 800;
        padding: 14px 28px;
        border-radius: 999px;
        box-shadow: 0 12px 30px rgba(37,99,235,0.34);
      }}
      .cz-pointer {{
        position: absolute;
        left: 160px;
        top: 120px;
        width: 44px;
        height: 44px;
        pointer-events: none;
        filter: drop-shadow(0 6px 12px rgba(0,0,0,0.35));
      }}
      .cz-ripple {{
        position: absolute;
        right: 110px;
        bottom: 66px;
        width: 36px;
        height: 36px;
        border-radius: 50%;
        border: 4px solid var(--accent-2);
        opacity: 0;
        pointer-events: none;
      }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.24;" data-layout-ignore></canvas>
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">INTERACTIVE CAMERA ZOOM</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div id="{comp_id}-board" class="cz-board">
          <svg id="{comp_id}-flow" style="width:100%;height:460px;display:block;" data-layout-ignore></svg>
          <div id="{comp_id}-btn" class="cz-btn" data-layout-ignore>Preview Impact</div>
          <div id="{comp_id}-ripple" class="cz-ripple"></div>
          <svg id="{comp_id}-ptr" class="cz-pointer" viewBox="0 0 24 24">
            <path d="M4 2L20 11L12.5 13.5L9.5 21L4 2Z" fill="#0F172A" stroke="#FFFFFF" stroke-width="2"/>
          </svg>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 26, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power4.out" }}, 0.04);
      tl.fromTo("#{comp_id}-board", {{ opacity: 0, y: 54, scale: 0.90, rotationX: 10, rotationY: -6 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, rotationY: 0, duration: 0.52, ease: "power4.out" }}, 0.16);
      tl.to("#{comp_id}-ptr", {{ left: "670px", top: "450px", duration: 0.56, ease: "power2.inOut" }}, {max(0.55, t_click - 0.58):.2f});
      tl.to("#{comp_id}-btn", {{ scale: 0.92, duration: 0.10, yoyo: true, repeat: 1 }}, {t_click:.2f});
      tl.fromTo("#{comp_id}-ripple", {{ scale: 0.4, opacity: 0.95 }}, {{ scale: 2.8, opacity: 0, duration: 0.46, ease: "power2.out" }}, {t_click + 0.04:.2f});
      tl.to("#{comp_id}-board", {{ scale: 1.08, y: -16, duration: 0.72, ease: "power2.inOut" }}, {t_click + 0.10:.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.animOrderFlowGraph("#{comp_id}-flow", tl, 0.24, {{ dark: false }});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-board", tl, 0.35);
      }}
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_construction_grid(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_drain = any(k in f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower() for k in ("drain", "silent", "losing", "leak", "redemption"))
    title_html = format_headline_accent(beat["onScreen"] or "Wylth Wealth OS", "accent-red" if is_drain else "accent-blue", th)
    is_dark = bool(th.get("is_dark"))
    is_obs = bool(th.get("is_obsidian_wealth", False))
    kicker_txt = "SILENT AUM LEAK ALERT" if is_drain else "PRECISION WEALTH ARCHITECTURE"
    kicker_col = "#C8A96A" if is_obs else ("#F87171" if is_drain else ("#00F0FF" if is_dark else "var(--accent)"))
    graph_fn = "animAumLeakGraph" if is_drain else "animCompoundingGraph"
    card_shadow = "0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_obs else "0 34px 86px rgba(15,23,42,0.16)"
    style = f"""
      .cg-frame {{
        position: relative;
        width: 920px;
        padding: 12px 16px;
        margin-bottom: 24px;
      }}
      .cg-nano-wrap {{
        position: relative;
        width: 920px;
        height: 520px;
        border-radius: 28px;
        background: var(--surface-bg);
        border: {th.get('border', '1px solid rgba(255,255,255,0.08)')};
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: {card_shadow};
        overflow: hidden;
      }}
    """
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:{kicker_col};">{kicker_txt}</div>
        <div id="{comp_id}-frame" class="cg-frame">
          <h1 class="headline {'headline-dark' if is_dark else ''}" style="margin-bottom:0;">{title_html}</h1>
        </div>
        <div id="{comp_id}-card" class="cg-nano-wrap" style="padding:28px 32px;">
          <svg id="{comp_id}-comp" style="width:100%;height:100%;display:block;" data-layout-ignore></svg>
        </div>
      </div>
    </div>
    """
    t_p1 = find_any_word_start(beat, ("chasing", "while"), 0.10)
    t_p2 = find_any_word_start(beat, ("redemptions", "drain"), max(0.85, 1.45))
    t_p3 = find_any_word_start(beat, ("aum", "existing"), max(t_p2 + 0.45, dur - 0.85))
    curve_dur = 2.50 if is_obs else max(1.6, min(dur - 0.55, t_p3 + 0.25))
    graph_opts = (
        f"{{ dark: {'true' if is_dark else 'false'}, preDrawFrac: 0.30, duration: {curve_dur:.2f}, pinTimes: [{t_p1:.2f}, {t_p2:.2f}, {t_p3:.2f}] }}"
        if is_drain
        else f"{{ dark: {'true' if is_dark else 'false'}, duration: {max(1.8, dur - 0.90):.2f} }}"
    )
    script = f"""
      tl.fromTo("#{comp_id}-frame", {{ opacity: 1, scale: 1.03, y: 8 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.40, ease: "expo.out" }}, 0.0);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0.95, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, 0.0);
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: {'0xef4444' if is_drain else '0xc8a96a'}, coreColor: 0x3b82f6, haloColor: 0xc8a96a }});
        window.MotionSuperpowers.{graph_fn}("#{comp_id}-comp", tl, 0.0, {graph_opts});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-card", tl, {max(0.55, t_p2 - 0.25):.2f});
      }}
      tl.to("#{comp_id}-stage", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_laser_scan(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_obs = bool(th.get("is_obsidian_wealth", False))
    t_zero = find_any_word_start(beat, ("scores", "every", "zero"), 0.55)
    t_hundred = find_any_word_start(beat, ("hundred", "100"), max(t_zero + 0.85, 1.85))
    t_flag = find_any_word_start(beat, ("flag", "likely", "redemptions", "early"), max(t_hundred + 0.18, 2.45))
    sweep_dur = max(1.25, min(2.1, t_hundred - t_zero + 0.25))
    t_scan = max(0.65, min(dur - 1.35, t_flag - 0.30))
    title_html = format_headline_accent(beat["onScreen"] or "0-100 AI Churn Alert", "accent-blue", th)
    card_bg = "#131822" if is_obs else "#FFFFFF"
    card_border = th.get("border", "1px solid rgba(255,255,255,0.08)") if is_obs else "none"
    card_shadow = "0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_obs else "0 36px 90px rgba(0,240,255,0.22)"
    name_col = "#F4F6FA" if is_obs else "#0F172A"
    pill_bg = "rgba(200,169,106,0.14)" if is_obs else "#EFF6FF"
    pill_col = "#C8A96A" if is_obs else "#2563EB"
    row_bg = "#1A2130" if is_obs else "#FFFFFF"
    feed_bg = "#0E131C" if is_obs else "#F8FAFC"
    style = f"""
      .ls-card {{
        position: relative;
        width: 920px;
        border-radius: 28px;
        background: {card_bg};
        border: {card_border};
        padding: 32px 36px;
        box-shadow: {card_shadow};
        overflow: hidden;
      }}
      .ls-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
      .ls-name {{ font-size: 34px; font-weight: 600; color: {name_col}; }}
      .ls-pill {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700; padding: 8px 18px; border-radius: 999px; background: {pill_bg}; color: {pill_col}; }}
      .ls-feed-vp {{
        height: 158px;
        overflow: hidden;
        border-radius: 18px;
        background: {feed_bg};
        margin-top: 12px;
        padding: 12px 14px;
      }}
      .ls-feed-inner {{ display: flex; flex-direction: column; gap: 12px; }}
      .ls-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 18px;
        border-radius: 14px;
        background: {row_bg};
        border: 1px solid rgba(255,255,255,0.06);
        font-size: 26px;
        font-weight: 500;
        color: {name_col};
      }}
      .ls-badge-hi {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; padding: 6px 14px; border-radius: 999px; background: rgba(239,68,68,0.14); color: #FCA5A5; font-weight: 700; font-size: 22px; }}
      .ls-badge-md {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; padding: 6px 14px; border-radius: 999px; background: #131822; color: #FBBF24; font-weight: 700; font-size: 22px; }}
      .ls-badge-ok {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; padding: 6px 14px; border-radius: 999px; background: rgba(34,197,94,0.14); color: #4ADE80; font-weight: 700; font-size: 22px; }}
      .ls-beam {{
        position: absolute;
        left: 0;
        right: 0;
        top: 0;
        height: 6px;
        background: linear-gradient(90deg, rgba(200,169,106,0), #C8A96A 45%, #3B82F6 65%, rgba(200,169,106,0));
        box-shadow: 0 0 28px 8px rgba(200,169,106,0.45);
        opacity: 0;
      }}
    """
    body = f"""
    <div class="bg-dark">
      <div class="glow-tr" data-layout-allow-overflow></div>
      <div class="glow-bl" data-layout-allow-overflow></div>
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:var(--accent);">REAL-TIME PORTFOLIO SCAN</div>
        <h2 id="{comp_id}-title" class="headline headline-dark">{title_html}</h2>
        <div id="{comp_id}-card" class="ls-card">
          <div class="ls-top">
            <span class="ls-name">Wylth AI Telemetry</span>
            <span id="{comp_id}-pill" class="ls-pill">SCANNING 0-100</span>
          </div>
          <svg id="{comp_id}-gauge" style="width:100%;height:265px;display:block;" data-layout-ignore></svg>
          <div id="{comp_id}-vp" class="ls-feed-vp">
            <div class="ls-feed-inner">
              <div class="ls-row"><span>Portfolio A • SIP Paused</span><span class="ls-badge-hi">87/100</span></div>
              <div class="ls-row"><span>Portfolio B • Idle App 45d</span><span class="ls-badge-md">64/100</span></div>
              <div class="ls-row"><span>Portfolio C • Steady SIPs</span><span class="ls-badge-ok">14/100</span></div>
            </div>
          </div>
          <div id="{comp_id}-beam" class="ls-beam"></div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.04);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, 0.12);
      tl.fromTo("#{comp_id}-beam", {{ opacity: 0, y: 0 }}, {{ opacity: 1, duration: 0.10, immediateRender: false }}, {t_scan:.2f});
      tl.to("#{comp_id}-beam", {{ y: 450, duration: 0.72, ease: "power2.inOut" }}, {t_scan + 0.05:.2f});
      tl.to("#{comp_id}-pill", {{ backgroundColor: "rgba(239,68,68,0.14)", color: "#FCA5A5", scale: 1.05, duration: 0.24, ease: "back.out(1.4)" }}, {min(dur - 0.55, t_flag):.2f});
      tl.set("#{comp_id}-pill", {{ textContent: "HIGH EXIT RISK" }}, {min(dur - 0.55, t_flag):.2f});
      tl.to("#{comp_id}-beam", {{ opacity: 0, duration: 0.14 }}, {t_scan + 0.78:.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0xc8a96a, coreColor: 0x3b82f6, haloColor: 0x94a3b8 }});
        window.MotionSuperpowers.animChurnGauge("#{comp_id}-gauge", 87, tl, {min(0.85, t_zero):.2f}, {{ dark: {'true' if is_obs else 'false'}, duration: {sweep_dur:.2f}, alertAt: {min(dur - 0.45, t_flag):.2f} }});
        window.MotionSuperpowers.lenisScrollWalkthrough("#{comp_id}-vp", tl, 76, {min(dur - 1.2, t_zero + 0.35):.2f}, {max(1.2, dur - 1.15):.2f});
        window.MotionSuperpowers.reactBitsPrimitives.rbDecryptedText("#{comp_id}-kicker", tl, 0.04, {{ seed: 19 }});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-card", tl, {max(0.24, t_scan):.2f});
      }}
      tl.to("#{comp_id}-stage", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_split_compare(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    spk_low = f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower()
    if any(k in spk_low for k in ("lamf", "compounding", "loans against")):
        return tpl_compounding_dual(beat, th, broll_src)
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    title_html = format_headline_accent(beat["onScreen"] or "Chaos vs Unified System", "accent-blue", th)
    style = f"""
      .sc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; width: 880px; margin-bottom: 24px; }}
      .sc-col {{ border-radius: 28px; padding: 30px 26px; background: var(--surface-bg); box-shadow: 0 28px 72px rgba(15,23,42,0.14); }}
      .sc-tag {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 800; padding: 7px 16px; border-radius: 999px; display: inline-block; margin-bottom: 18px; }}
      .sc-bad {{ background: #FEE2E2; color: #DC2626; }}
      .sc-good {{ background: #ECFDF5; color: #047857; }}
      .sc-item {{ font-size: 28px; font-weight: 760; color: var(--text-main); padding: 14px 0; }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.24;" data-layout-ignore></canvas>
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">SIDE-BY-SIDE COMPARISON</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div class="sc-grid">
          <div id="{comp_id}-left" class="sc-col">
            <span class="sc-tag sc-bad">BEFORE WYLTH</span>
            <div class="sc-item">3 Separate Logins</div>
            <div class="sc-item">Manual Excel Tracking</div>
            <div class="sc-item">Unwarned Exits</div>
          </div>
          <div id="{comp_id}-right" class="sc-col">
            <span class="sc-tag sc-good">WITH WYLTH AI</span>
            <div class="sc-item">Unified Order Cart</div>
            <div class="sc-item">0-100 Churn Alerts</div>
            <div class="sc-item">Branded MFD App</div>
          </div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power4.out" }}, 0.04);
      tl.fromTo("#{comp_id}-left", {{ opacity: 0, x: -44, scale: 0.94 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.44, ease: "power4.out" }}, 0.16);
      tl.fromTo("#{comp_id}-right", {{ opacity: 0, x: 44, scale: 0.94 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.46, ease: "back.out(1.2)" }}, {min(1.1, dur * 0.32):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_bento_kpi(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    title_html = format_headline_accent(beat["onScreen"] or "Grounded Wylth Metrics", "accent-blue", th)
    style = f"""
      .bk-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; width: 860px; }}
      .bk-card {{ border-radius: 28px; background: var(--surface-bg); padding: 26px 28px; box-shadow: 0 26px 72px rgba(15,23,42,0.14); }}
      .bk-span {{ grid-column: span 2; display: flex; flex-direction: column; gap: 16px; }}
      .bk-val {{ font-size: 64px; font-weight: 900; letter-spacing: -0.04em; color: var(--accent); }}
      .bk-lbl {{ font-size: 26px; font-weight: 760; color: var(--text-sub); margin-top: 6px; }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.24;" data-layout-ignore></canvas>
      <div class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">VERIFIED WYLTH TELEMETRY</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div class="bk-grid">
          <div id="{comp_id}-c1" class="bk-card">
            <div class="bk-val">12,000+</div>
            <div class="bk-lbl">Screened MF Schemes</div>
          </div>
          <div id="{comp_id}-c2" class="bk-card">
            <div class="bk-val" style="color:var(--accent-2);">0–100</div>
            <div class="bk-lbl">AI Churn Risk Score</div>
          </div>
          <div id="{comp_id}-c3" class="bk-card bk-span">
            <div style="display:flex;justify-content:space-between;align-items:baseline;">
              <div class="bk-val" style="font-size:52px;">~&#8377;10,000 / yr</div>
              <div class="bk-lbl" style="margin-top:0;">6 Asset Classes • 0% AUM Cut</div>
            </div>
            <div id="{comp_id}-feebar" style="width:100%;"></div>
          </div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power4.out" }}, 0.04);
      tl.fromTo(["#{comp_id}-c1","#{comp_id}-c2","#{comp_id}-c3"],
        {{ opacity: 0, y: 34, scale: 0.92 }},
        {{ opacity: 1, y: 0, scale: 1, duration: 0.42, stagger: 0.14, ease: "back.out(1.2)" }}, 0.18);
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.animFeeBarChart("#{comp_id}-feebar", tl, 0.36, {{ dark: false }});
      }}
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_kinetic_slam(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    words = (beat["onScreen"] or "Zero Tool Chaos").split()
    spans = "".join(f'<div id="{comp_id}-kw{i}" class="ks-word">{html.escape(w)}</div>' for i, w in enumerate(words[:5]))
    style = f"""
      .ks-bg {{ position: absolute; inset: 0; background: linear-gradient(145deg, var(--accent) 0%, var(--accent-2) 100%); }}
      .ks-stack {{ display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; gap: 14px; }}
      .ks-word {{ font-size: 92px; font-weight: 900; letter-spacing: -0.05em; color: #FFFFFF; line-height: 0.98; text-align: center; text-shadow: 0 12px 32px rgba(0,0,0,0.22); }}
    """
    body = f"""
    <div class="ks-bg">
      <div class="safe-stage ks-stack">
        <div class="kicker" style="color:rgba(255,255,255,0.85);">KINETIC BEAT</div>
        {spans}
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id} .ks-word",
        {{ opacity: 0, y: 42, scale: 1.18 }},
        {{ opacity: 1, y: 0, scale: 1.0, duration: 0.28, stagger: 0.12, ease: "expo.out" }}, 0.04);
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_versus_depth(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_dark = bool(th.get("is_dark"))
    is_obs = bool(th.get("is_obsidian_wealth", False))
    is_ed = bool(th.get("is_editorial"))
    low_sp = f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower()
    is_churn_pain = any(k in low_sp for k in ("quietly", "without warning", "before", "retention"))
    t_row2 = find_any_word_start(beat, ("quietly", "before", "money"), 0.85)
    t_judge = min(max(1.40, dur * 0.50), find_any_word_start(beat, ("retention", "call", "trapping", "ever"), 2.00))
    title_html = format_headline_accent(beat["onScreen"] or "The Hidden AUM Leak", "accent-red" if is_churn_pain else "accent-blue", theme)

    card_bg = "#131822" if is_obs else ("rgba(15, 23, 42, 0.92)" if is_dark else "#FFFFFF")
    card_bg_hi = "#1A2130" if is_obs else card_bg
    hd_col = "#F4F6FA" if is_dark else "#111111"
    pt_col = "#94A3B8" if is_obs else ("#CBD5E1" if is_dark else "#57534E")
    slab_l = css_slab(10) if is_ed else ("0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_dark else "0 24px 56px rgba(15,23,42,0.12)")
    slab_r = css_slab(14) if is_ed else ("0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_dark else "0 28px 64px rgba(15,23,42,0.16)")
    border_l = "1px solid rgba(255,255,255,0.08)" if is_dark else "none"
    border_r = "1px solid rgba(200,169,106,0.35)" if is_obs else ("1.5px solid rgba(52,211,153,0.48)" if is_dark else "none")

    if is_churn_pain:
        l_head = "Silent Exit Blindspot"
        l_pts = [
            "&ndash; Zero warning before redemption",
            "&ndash; Clients pull SIP cash quietly",
            "&ndash; Too late for a retention call",
        ]
        r_head = f'Early <span style="background:rgba(200,169,106,0.18);color:#C8A96A;padding:4px 14px;border-radius:10px;">Retention Signal</span>'
        r_pts = [
            "&#10003; Live 0–100 exit risk score",
            "&#10003; Flags paused SIPs proactively",
            "&#10003; Reach clients before they leave",
        ]
    else:
        l_head = "Legacy 5-App Stack"
        l_pts = [
            "&ndash; Charges a slice of your AUM",
            "&ndash; 5 disconnected portals &amp; logins",
            "&ndash; Zero early redemption warning",
        ]
        r_head = f'Wylth <span style="background:rgba(200,169,106,0.18);color:#C8A96A;padding:4px 14px;border-radius:10px;">1-Login OS</span>'
        r_pts = [
            "&#10003; ~&#8377;10,000/yr flat (0% AUM fee)",
            "&#10003; BSE, NSE &amp; MFU in one cart",
            "&#10003; 0–100 AI churn score + LAMF",
        ]

    style = f"""
      .vd-card {{
        position: relative;
        width: 920px;
        background: {card_bg};
        border-radius: 28px;
        padding: 34px 40px;
        margin-bottom: 24px;
      }}
      .vd-left {{ box-shadow: {slab_l}; border: {border_l}; }}
      .vd-right {{ background: {card_bg_hi}; box-shadow: {slab_r}; border: {border_r}; opacity: 0; }}
      .vd-hd {{ font-size: 34px; font-weight: 600; color: {hd_col}; letter-spacing: -0.02em; margin-bottom: 14px; }}
      .vd-pt {{ font-size: 28px; font-weight: 500; color: {pt_col}; padding: 5px 0; }}
      .vd-stamp {{
        position: absolute;
        right: 34px;
        top: 28px;
        width: 78px;
        height: 78px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 44px;
        font-weight: 700;
        opacity: 0;
      }}
      .vd-bad {{ background: rgba(239,68,68,0.16); color: #FCA5A5; border: 1.5px solid #EF4444; }}
      .vd-good {{ background: rgba(34,197,94,0.16); color: #4ADE80; border: 1.5px solid #22C55E; }}
    """
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker">BEFORE VS. AFTER</div>
        <h2 id="{comp_id}-title" class="headline {'headline-dark' if is_dark else ''}">{title_html}</h2>
        <div id="{comp_id}-lcard" class="vd-card vd-left">
          <div class="vd-hd">{l_head}</div>
          <div class="vd-pt vd-lpt">{l_pts[0]}</div>
          <div class="vd-pt vd-lpt">{l_pts[1]}</div>
          <div class="vd-pt vd-lpt">{l_pts[2]}</div>
          <div id="{comp_id}-x" class="vd-stamp vd-bad" data-layout-ignore>&times;</div>
        </div>
        <div id="{comp_id}-rcard" class="vd-card vd-right">
          <div class="vd-hd">{r_head}</div>
          <div class="vd-pt vd-rpt" style="color:#F4F6FA;">{r_pts[0]}</div>
          <div class="vd-pt vd-rpt" style="color:#F4F6FA;">{r_pts[1]}</div>
          <div class="vd-pt vd-rpt" style="color:#F4F6FA;">{r_pts[2]}</div>
          <div id="{comp_id}-ok" class="vd-stamp vd-good" data-layout-ignore>&#10003;</div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.03);
      tl.fromTo("#{comp_id}-lcard", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, 0.10);
      tl.fromTo("#{comp_id} .vd-lpt", {{ opacity: 0, x: -16 }}, {{ opacity: 1, x: 0, duration: 0.28, stagger: 0.24, ease: "power3.out" }}, 0.24);
      tl.fromTo("#{comp_id}-x", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.26, ease: "back.out(1.6)", immediateRender: false }}, {max(0.75, t_row2):.2f});
      tl.fromTo("#{comp_id}-rcard", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out", immediateRender: false }}, {max(1.10, t_judge - 0.15):.2f});
      tl.to("#{comp_id}-lcard", {{ scale: 0.94, y: -16, opacity: 0.45, filter: "blur(1.5px)", duration: 0.45, ease: "power2.out" }}, {t_judge:.2f});
      tl.fromTo("#{comp_id} .vd-rpt", {{ opacity: 0, x: -14 }}, {{ opacity: 1, x: 0, duration: 0.28, stagger: 0.22, ease: "power3.out", immediateRender: false }}, {t_judge + 0.14:.2f});
      tl.fromTo("#{comp_id}-ok", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.26, ease: "back.out(1.7)", immediateRender: false }}, {min(dur - 0.55, t_judge + 0.42):.2f});
      tl.to("#{comp_id}-stage", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_odometer_ring(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    txt_low = f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower()
    is_churn = "churn" in txt_low or "hundred" in txt_low or "87" in txt_low
    circumference = round(2 * math.pi * 155, 2)
    title_html = format_headline_accent(
        beat["onScreen"] or ("0–100 *Churn Risk*" if is_churn else "*12,000+* Schemes · App"),
        "accent-blue",
        theme,
    )
    slab_shadow = css_slab(12)
    digit_h = 128

    if is_churn:
        kicker = "CLIENT CHURN PREDICTOR"
        unit_label = "/ 100 RISK SCORE (SAMPLE)"
        digit_cols = "".join(
            f'<span class="od-win"><span id="{comp_id}-d{i}" class="od-strip" data-layout-ignore>'
            + "".join(f'<span class="od-cell">{n % 10}</span>' for n in range(21))
            + "</span></span>"
            for i in range(2)
        )
        targets = [8, 7]
        right_panel = f"""
          <svg id="{comp_id}-comp" style="width:100%;height:220px;display:block;" data-layout-ignore></svg>
          <div class="od-subrow">
            <span class="od-chip" style="background:var(--marker);color:#111111;">LAMF Retention Option</span>
            <span class="od-chip">0–100 Early Score</span>
          </div>
        """
    else:
        kicker = "RESEARCH 360 + WHITE-LABEL APP"
        unit_label = "SCREENABLE SCHEMES • 6 ASSETS"
        digit_cols = "".join(
            f'<span class="od-win"><span id="{comp_id}-d{i}" class="od-strip" data-layout-ignore>'
            + "".join(f'<span class="od-cell">{n % 10}</span>' for n in range(21))
            + "</span></span>"
            for i in range(5)
        ) + '<span class="od-plus">+</span>'
        targets = [1, 2, 0, 0, 0]
        right_panel = """
          <div class="od-app-grid">
            <div class="od-tile">Mutual Funds</div>
            <div class="od-tile">Bonds</div>
            <div class="od-tile">Fixed Deposits</div>
            <div class="od-tile">Pre-IPO</div>
            <div class="od-tile">Insurance</div>
            <div class="od-tile" style="background:var(--marker);color:#111111;">LAMF</div>
          </div>
        """

    style = f"""
      .od-ring-card {{
        width: 860px;
        background: #FFFFFF;
        border-radius: 32px;
        padding: 30px 36px;
        box-shadow: {slab_shadow};
        display: flex;
        align-items: center;
        gap: 32px;
      }}
      .od-ring-box {{ position: relative; width: 340px; height: 340px; flex: none; display: flex; align-items: center; justify-content: center; }}
      .od-val {{
        position: relative;
        display: inline-flex;
        align-items: center;
        font-size: 90px;
        line-height: 1;
        font-weight: 900;
        color: #111111;
        letter-spacing: -0.04em;
        font-variant-numeric: tabular-nums;
      }}
      .od-win {{ display: inline-block; height: {digit_h}px; line-height: {digit_h}px; overflow: hidden; }}
      .od-strip {{ display: block; }}
      .od-cell {{ display: block; height: {digit_h}px; line-height: {digit_h}px; text-align: center; }}
      .od-plus {{ font-size: 74px; color: var(--accent); margin-left: 2px; }}
      .od-side {{ flex: 1; display: flex; flex-direction: column; gap: 14px; }}
      .od-unit {{ font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 800; color: #57534E; letter-spacing: 0.06em; }}
      .od-shot {{ width: 100%; height: 220px; border-radius: 18px; object-fit: cover; display: block; }}
      .od-subrow {{ display: flex; gap: 10px; flex-wrap: wrap; }}
      .od-chip {{ padding: 8px 18px; border-radius: 999px; background: #F1F5F9; color: #0F172A; font-size: 22px; font-weight: 800; }}
      .od-app-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; width: 100%; }}
      .od-tile {{ background: #F4F1EA; color: #111111; border-radius: 16px; padding: 14px 16px; font-size: 24px; font-weight: 800; text-align: center; }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <div id="{comp_id}-stage" class="safe-stage">
        <div class="kicker">{kicker}</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div id="{comp_id}-card" class="od-ring-card">
          <div class="od-ring-box">
            <svg width="340" height="340" style="position:absolute;inset:0;">
              <circle cx="170" cy="170" r="155" fill="none" stroke="#E5E0D5" stroke-width="18" />
              <circle id="{comp_id}-arc" cx="170" cy="170" r="155" fill="none" stroke="var(--accent)" stroke-width="18"
                stroke-linecap="round" stroke-dasharray="{circumference}" stroke-dashoffset="{circumference}" transform="rotate(-90 170 170)" />
            </svg>
            <div class="od-val">{digit_cols}</div>
          </div>
          <div class="od-side">
            <div class="od-unit">{unit_label}</div>
            {right_panel}
          </div>
        </div>
      </div>
    </div>
    """
    digit_tweens = "".join(
        f'tl.fromTo("#{comp_id}-d{i}", {{ y: 0 }}, {{ y: -{(10 + d) * digit_h}, duration: {0.72 + i * 0.09:.2f}, ease: "power3.out" }}, 0.14);\n'
        for i, d in enumerate(targets)
    )
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power4.out" }}, 0.03);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 46, scale: 0.92, rotationX: 12 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.46, ease: "power4.out" }}, 0.10);
      tl.to("#{comp_id}-arc", {{ strokeDashoffset: 0, duration: 1.25, ease: "power2.out" }}, 0.16);
      {digit_tweens}
      if (window.MotionSuperpowers && document.getElementById("{comp_id}-comp")) {{
        window.MotionSuperpowers.animCompoundingGraph("#{comp_id}-comp", tl, 0.25, {{ dark: false }});
      }}
      tl.to("#{comp_id}-stage", {{ scale: 1.06, y: -18, opacity: 0, duration: 0.20, ease: "power3.in" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_stamp_slam(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    t_hit = min(max(1.15, find_word_start(beat, "ten", min(dur * 0.44, 1.85))), max(1.35, dur - 1.55))
    title_html = format_headline_accent(beat["onScreen"] or "Platform: Ours. *Clients: Yours.*", "accent-blue", theme)
    slab_shadow = css_slab(14)
    burst_divs = "".join(
        f'<div id="{comp_id}-b{i}" class="ss-dot" style="background:{"#FF3B2F" if i % 3 == 0 else ("#D9FF3F" if i % 3 == 1 else "#111111")};"></div>'
        for i in range(12)
    )
    style = f"""
      .ss-wrap {{ position: relative; width: 840px; }}
      .ss-card {{
        width: 840px;
        background: #FFFFFF;
        border-radius: 34px;
        padding: 42px 46px;
        box-shadow: {slab_shadow};
      }}
      .ss-meta {{ display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #77726A; padding-bottom: 18px; border-bottom: 2px solid #EAE6DD; }}
      .ss-item {{ display: flex; justify-content: space-between; font-size: 36px; font-weight: 700; color: #111111; padding: 20px 0; border-bottom: 2px dashed #EAE6DD; }}
      .ss-total {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 24px; }}
      .ss-tlbl {{ font-size: 44px; font-weight: 900; color: #111111; }}
      .ss-tval {{ position: relative; font-size: 62px; font-weight: 900; color: #111111; }}
      .ss-strike {{
        position: absolute;
        left: -10px;
        right: -10px;
        top: 50%;
        height: 10px;
        border-radius: 6px;
        background: #FF3B2F;
        transform-origin: left center;
      }}
      .ss-stamp {{
        position: absolute;
        right: 8px;
        top: 175px;
        padding: 18px 34px;
        border: 10px solid #16A34A;
        border-radius: 26px;
        background: rgba(255,255,255,0.95);
        color: #16A34A;
        font-family: 'Bricolage Grotesque', 'Mukta', 'Inter', sans-serif;
        font-size: 72px;
        font-weight: 900;
        line-height: 1.05;
        text-align: center;
        box-shadow: 0 28px 52px -16px rgba(22,163,74,0.38);
        opacity: 0;
      }}
      .ss-ring {{
        position: absolute;
        left: 520px;
        top: 210px;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        border: 12px solid #D9FF3F;
        opacity: 0;
        pointer-events: none;
      }}
      .ss-dot {{
        position: absolute;
        left: 540px;
        top: 230px;
        width: 16px;
        height: 16px;
        border-radius: 4px;
        opacity: 0;
        pointer-events: none;
      }}
    """
    body = f"""
    <div class="bg-studio">
      {bg_backdrop_html(theme, broll_src, comp_id)}
      <div id="{comp_id}-stage" class="safe-stage">
        <div class="kicker">FLAT PRICING BREAKDOWN</div>
        <h2 id="{comp_id}-title" class="headline">{title_html}</h2>
        <div id="{comp_id}-wrap" class="ss-wrap">
          <div class="ss-card">
            <div class="ss-meta"><span>MFD SOFTWARE COST</span><span>WYLTH AI OS</span></div>
            <div class="ss-item"><span>The platform is</span><span style="color:#2563EB;">Ours</span></div>
            <div class="ss-item"><span>The clients are</span><span style="color:#16A34A;">Yours</span></div>
            <div class="ss-total">
              <span class="ss-tlbl">Pricing Model</span>
              <span class="ss-tval">% of AUM Fee<span id="{comp_id}-str" class="ss-strike"></span></span>
            </div>
          </div>
          <div id="{comp_id}-stamp" class="ss-stamp" data-layout-allow-overlap>~&#8377;10,000/yr<div style="font-size:28px;color:#111111;">FLAT • 0% AUM CUT</div></div>
          <div id="{comp_id}-ring" class="ss-ring" data-layout-ignore></div>
          {burst_divs}
        </div>
      </div>
    </div>
    """
    burst_tweens = "".join(
        f'tl.fromTo("#{comp_id}-b{i}", {{ x: 0, y: 0, scale: 1, opacity: 1 }}, '
        f'{{ x: {round(math.cos(i * math.pi / 6) * 220)}, y: {round(math.sin(i * math.pi / 6) * 220)}, scale: 0, opacity: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, {t_hit + 0.05:.2f});\n'
        for i in range(12)
    )
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power4.out" }}, 0.03);
      tl.fromTo("#{comp_id}-wrap", {{ opacity: 0, y: 50, rotationX: 16 }}, {{ opacity: 1, y: 0, rotationX: 0, duration: 0.46, ease: "power4.out" }}, 0.12);
      tl.fromTo("#{comp_id}-str", {{ rotation: -4, scaleX: 0 }}, {{ rotation: -4, scaleX: 1, duration: 0.28, ease: "expo.out", immediateRender: false }}, {max(0.5, t_hit - 0.32):.2f});
      tl.fromTo("#{comp_id}-stamp", {{ opacity: 0, scale: 2.4, rotation: -14 }}, {{ opacity: 1, scale: 1, rotation: -8, duration: 0.26, ease: "back.out(1.7)", immediateRender: false }}, {t_hit:.2f});
      tl.to("#{comp_id}-wrap", {{ x: -12, duration: 0.05 }}, {t_hit + 0.04:.2f})
        .to("#{comp_id}-wrap", {{ x: 10, duration: 0.05 }}, {t_hit + 0.09:.2f})
        .to("#{comp_id}-wrap", {{ x: -6, duration: 0.05 }}, {t_hit + 0.14:.2f})
        .to("#{comp_id}-wrap", {{ x: 0, duration: 0.06 }}, {t_hit + 0.19:.2f});
      tl.fromTo("#{comp_id}-ring", {{ scale: 0.5, opacity: 0.95 }}, {{ scale: 10, opacity: 0, duration: 0.48, ease: "power2.out", immediateRender: false }}, {t_hit + 0.04:.2f});
      {burst_tweens}
      tl.to("#{comp_id}-stage", {{ scale: 1.06, y: -18, opacity: 0, duration: 0.20, ease: "power3.in" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_compounding_dual(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_dark = bool(th.get("is_dark"))
    is_obs = bool(th.get("is_obsidian_wealth", False))
    t_curve = find_any_word_start(beat, ("loans", "mutual", "offer"), 0.35)
    t_comp = find_any_word_start(beat, ("compounding", "alive", "needs"), max(1.6, dur * 0.52))
    draw_dur = 2.00 if is_obs else max(1.9, min(dur - 0.55, t_comp + 0.85) - t_curve)
    title_html = format_headline_accent(beat["onScreen"] or "Keep *Compounding* Alive", "accent-green", th)
    card_bg = th.get("surface_bg", "#151B28") if is_obs else th.get("surface_bg", "#FFFFFF")
    card_border = th.get("border", "1px solid rgba(255,255,255,0.08)")
    card_shadow = css_slab(12) if th.get("is_editorial") else ("0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_obs else "0 24px 64px rgba(15,23,42,0.10)")
    ok_bg = th.get("ok_bg", "rgba(34,197,94,0.14)" if is_obs else "#ECFDF5")
    ok_col = th.get("ok_text", "#4ADE80" if is_obs else "#15803D")
    err_bg = th.get("err_bg", "rgba(229,72,77,0.14)" if is_obs else "#FEE2E2")
    err_col = th.get("err_text", "#F87171" if is_obs else "#DC2626")
    style = f"""
      .dc-card {{
        width: 920px;
        border-radius: 28px;
        background: {card_bg};
        border: {card_border};
        padding: 32px 36px;
        box-shadow: {card_shadow};
      }}
      .dc-badges {{ display: flex; gap: 18px; justify-content: center; margin-top: 20px; flex-wrap: wrap; }}
      .dc-pill {{
        padding: 12px 26px;
        border-radius: 999px;
        font-size: 26px;
        font-weight: 600;
        background: {ok_bg};
        color: {ok_col};
        opacity: 0;
      }}
    """
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:{'#C8A96A' if is_obs else '#10B981'};">LOANS AGAINST MUTUAL FUNDS</div>
        <h2 id="{comp_id}-title" class="headline {'headline-dark' if is_dark else ''}">{title_html}</h2>
        <div id="{comp_id}-card" class="dc-card">
          <svg id="{comp_id}-svg" style="width:100%;height:370px;display:block;" data-layout-ignore></svg>
          <div class="dc-badges">
            <span id="{comp_id}-p1" class="dc-pill">Stay Invested via LAMF</span>
            <span id="{comp_id}-p2" class="dc-pill" style="background:{err_bg};color:{err_col};">vs Early Redemption</span>
          </div>
        </div>
      </div>
    </div>
    """
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.04);
      tl.fromTo("#{comp_id}-card", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, 0.12);
      tl.fromTo("#{comp_id}-p1", {{ opacity: 0, y: 14, scale: 0.90 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.30, ease: "back.out(1.4)", immediateRender: false }}, {min(dur - 1.2, max(0.55, t_curve + 0.45)):.2f});
      tl.fromTo("#{comp_id}-p2", {{ opacity: 0, y: 14, scale: 0.90 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.30, ease: "back.out(1.4)", immediateRender: false }}, {min(dur - 0.85, t_comp):.2f});
      tl.to("#{comp_id}-p1", {{ scale: 1.06, duration: 0.24, yoyo: true, repeat: 1, ease: "power2.out" }}, {min(dur - 0.65, t_comp + 0.15):.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0xc8a96a, coreColor: 0x3b82f6, haloColor: 0x22c55e }});
        window.MotionSuperpowers.animCompoundingGraph("#{comp_id}-svg", tl, {min(0.65, t_curve):.2f}, {{ dark: {'true' if is_obs else 'false'}, duration: {draw_dur:.2f} }});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-card", tl, {min(dur - 0.85, t_comp):.2f});
      }}
      tl.to("#{comp_id}-stage", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_pitch_whatsapp(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_dark = bool(th.get("is_dark"))
    is_obs = bool(th.get("is_obsidian_wealth", False))
    t_deck = find_any_word_start(beat, ("pitch", "decks", "send"), 0.25)
    t_follow = find_any_word_start(beat, ("follow", "right", "inside"), 1.55)
    t_wa = find_any_word_start(beat, ("whatsapp", "crm", "built-in"), max(t_follow + 0.45, 2.35))
    title_html = format_headline_accent(beat["onScreen"] or "AI Pitch Decks + *WhatsApp CRM*", "accent-green", th)
    card_shadow = css_slab(12) if th.get("is_editorial") else ("0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_obs else "0 24px 64px rgba(15,23,42,0.12)")
    deck_bg = th.get("surface_alt", "#111622") if is_obs else th.get("surface_bg", "#FFFFFF")
    deck_border = th.get("border", "1px solid rgba(255,255,255,0.08)")
    deck_title_col = th.get("text_main", "#F4F6FA" if is_obs else "#0F172A")
    deck_sub_col = th.get("text_sub", "#9CA8BC" if is_obs else "#475569")
    badge_bg = f"rgba(13,148,136,0.12)" if th.get("id") == "ivory_advisory" else ("rgba(200,169,106,0.16)" if is_obs else "#EFF6FF")
    badge_col = th.get("accent_ai", "#0D9488") if th.get("id") == "ivory_advisory" else (th.get("accent", "#C8A96A") if is_obs else "#2563EB")
    wa_bg = th.get("surface_bg", "#151B28") if is_obs else "#0F172A"
    wa_border = th.get("border_accent", "1px solid rgba(200,169,106,0.35)") if is_obs else "1.5px solid rgba(16,185,129,0.45)"
    style = f"""
      .pw-wrap {{ width: 920px; display: flex; flex-direction: column; gap: 20px; }}
      .pw-deck {{
        background: {deck_bg};
        border: {deck_border};
        border-radius: 28px;
        padding: 26px 34px;
        box-shadow: {card_shadow};
      }}
      .pw-dhead {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
      .pw-dtitle {{ font-size: 34px; font-weight: 600; color: {deck_title_col}; }}
      .pw-dbadge {{ padding: 8px 18px; border-radius: 999px; background: {badge_bg}; color: {badge_col}; font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700; }}
      .pw-bars {{ display: grid; grid-template-columns: 1.5fr 1fr 0.8fr; gap: 10px; height: 22px; border-radius: 12px; overflow: hidden; margin-top: 14px; }}
      .pw-wa {{
        background: {wa_bg};
        border: {wa_border};
        border-radius: 28px;
        padding: 24px 32px;
        box-shadow: {card_shadow};
        color: #F4F6FA;
        opacity: 0;
      }}
      .pw-wa-head {{ display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #C8A96A; margin-bottom: 12px; }}
      .pw-crm-vp {{
        height: 215px;
        overflow: hidden;
        border-radius: 16px;
        -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000000 14%, #000000 86%, transparent 100%);
        mask-image: linear-gradient(180deg, transparent 0%, #000000 14%, #000000 86%, transparent 100%);
      }}
      .pw-crm-inner {{ display: flex; flex-direction: column; gap: 12px; padding: 14px 0; }}
      .pw-bubble {{
        background: rgba(34,197,94,0.14);
        border: 1px solid rgba(74,222,128,0.28);
        border-radius: 18px;
        padding: 16px 20px;
        font-size: 28px;
        font-weight: 500;
        color: #F4F6FA;
        line-height: 1.28;
      }}
      .pw-bubble-alt {{
        background: #1A2130;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 16px 20px;
        font-size: 27px;
        font-weight: 500;
        color: #F4F6FA;
      }}
      .pw-ticks {{ text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700; color: #4ADE80; margin-top: 10px; opacity: 0; }}
    """
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:var(--accent);">AI PITCH DECKS + WHATSAPP CRM</div>
        <h2 id="{comp_id}-title" class="headline {'headline-dark' if is_dark else ''}">{title_html}</h2>
        <div class="pw-wrap">
          <div id="{comp_id}-deck" class="pw-deck">
            <div class="pw-dhead">
              <span class="pw-dtitle">Family Portfolio Pitch Deck</span>
              <span class="pw-dbadge">AI GENERATED</span>
            </div>
            <div style="font-size:26px;font-weight:500;color:{deck_sub_col};">Multi-Asset Allocation &bull; Overlap &amp; Rebalance Insights</div>
            <div class="pw-bars" data-layout-ignore>
              <div style="background:#3B82F6;"></div>
              <div style="background:#22C55E;"></div>
              <div style="background:#C8A96A;"></div>
            </div>
          </div>
          <div id="{comp_id}-wa" class="pw-wa">
            <div class="pw-wa-head"><span>WHATSAPP FOLLOW-UP THREAD</span><span>CRM LOGGED</span></div>
            <div id="{comp_id}-vp" class="pw-crm-vp">
              <div class="pw-crm-inner">
                <div class="pw-bubble-alt">Attached: Family Portfolio Pitch Deck (PDF)</div>
                <div class="pw-bubble">Shared LAMF retention options so your mutual funds keep compounding &mdash; quick call at 4 PM?</div>
                <div class="pw-bubble-alt">Client Reply: Looks helpful, let's proceed without redeeming.</div>
              </div>
            </div>
            <div id="{comp_id}-ticks" class="pw-ticks">&#10003;&#10003; Delivered &bull; Read &bull; CRM Logged</div>
          </div>
        </div>
      </div>
    </div>
    """
    t_wa_in = max(0.55, min(dur - 2.1, t_follow - 0.15))
    t_ticks_in = max(t_wa_in + 0.70, min(dur - 0.65, t_wa))
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.04);
      tl.fromTo("#{comp_id}-deck", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, {min(0.45, t_deck):.2f});
      tl.fromTo("#{comp_id}-wa", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out", immediateRender: false }}, {t_wa_in:.2f});
      tl.fromTo("#{comp_id}-ticks", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(1.6)", immediateRender: false }}, {t_ticks_in:.2f});
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0xc8a96a, coreColor: 0x3b82f6, haloColor: 0x22c55e }});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-deck", tl, 0.24);
        window.MotionSuperpowers.lenisScrollWalkthrough("#{comp_id}-vp", tl, 86, {t_wa_in + 0.24:.2f}, {max(1.2, dur - t_wa_in - 0.60):.2f});
      }}
      tl.to("#{comp_id}-stage", {{ opacity: 0, duration: 0.20, ease: "power2.out" }}, {max(0.5, dur - 0.22):.2f});
    """
    return wrap_scene(comp_id, style, body, script, th)


def tpl_whitelabel_brand(beat: dict, theme: dict, broll_src: str | None = None) -> str:
    th = theme
    comp_id = beat["id"]
    dur = float(beat["durationSec"])
    is_dark = bool(th.get("is_dark"))
    is_obs = bool(th.get("is_obsidian_wealth", False))
    has_cta = "wylth.com" in f"{beat.get('spoken','')} {beat.get('onScreen','')}".lower()
    t_brand = find_any_word_start(beat, ("brand", "practice", "under"), 0.85)
    t_cta_early = max(0.85, min(dur - 2.65, 2.70))
    raw_screen = (beat["onScreen"] or "Your Brand → *wylth.com*").replace("->", "→")
    title_html = format_headline_accent(raw_screen, "accent-blue", th)
    card_shadow = css_slab(12) if th.get("is_editorial") else ("0 24px 64px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)" if is_obs else "0 24px 64px rgba(15,23,42,0.12)")
    app_bg = th.get("surface_bg", "#151B28") if is_obs else th.get("surface_bg", "#FFFFFF")
    app_border = th.get("border", "1px solid rgba(255,255,255,0.08)")
    head_div = "1px solid rgba(255,255,255,0.08)" if is_obs else "1px solid #E2E0D8"
    logo_bg = th.get("surface_alt", "#111622") if is_obs else "#0F172A"
    logo_col = th.get("accent", "#C8A96A") if is_obs else "#FCFBF9"
    dom_col = th.get("text_main", "#F4F6FA") if is_obs else "#475569"
    wl_bg = th.get("ok_bg", "rgba(34,197,94,0.14)" if is_obs else "#ECFDF5")
    wl_col = th.get("ok_text", "#4ADE80" if is_obs else "#15803D")
    tile_bg = th.get("surface_alt", "#111622") if is_obs else "#F1F5F9"
    tile_col = th.get("text_main", "#F4F6FA") if is_obs else "#0F172A"
    lamf_bg = th.get("cta_bg", "#C8A96A" if is_obs else "#0F4C81")
    lamf_col = th.get("cta_text", "#0B0E14" if is_obs else "#FCFBF9")
    cta_bg = th.get("surface_bg", "#151B28") if is_obs else th.get("surface_bg", "#FFFFFF")
    cta_border = th.get("border_accent", "1px solid rgba(200,169,106,0.35)")
    cta_url_col = th.get("text_main", "#F4F6FA") if is_obs else "#0F172A"
    cta_btn_bg = th.get("cta_bg", "#C8A96A" if is_obs else "#0F4C81")
    cta_btn_col = th.get("cta_text", "#0B0E14" if is_obs else "#FCFBF9")
    style = f"""
      .wl-app {{
        width: 920px;
        border-radius: 28px;
        background: {app_bg};
        border: {app_border};
        padding: 28px 34px;
        box-shadow: {card_shadow};
      }}
      .wl-head {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 14px; border-bottom: {head_div}; margin-bottom: 14px; }}
      .wl-brand {{ display: flex; align-items: center; gap: 14px; }}
      .wl-logo-box {{ padding: 8px 16px; border-radius: 12px; background: {logo_bg}; color: {logo_col}; border: 1px solid rgba(200,169,106,0.28); font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700; }}
      .wl-domain {{ font-size: 26px; font-weight: 600; color: {dom_col}; }}
      .wl-badge {{ padding: 8px 18px; border-radius: 999px; background: {wl_bg}; color: {wl_col}; font-family: 'JetBrains Mono', monospace; font-size: 18px; font-weight: 700; }}
      .wl-vp {{ height: 224px; overflow: hidden; }}
      .wl-vp-inner {{ display: flex; flex-direction: column; gap: 12px; }}
      .wl-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
      .wl-tile {{ background: {tile_bg}; border: 1px solid rgba(255,255,255,0.06); border-radius: 16px; padding: 16px 12px; text-align: center; font-size: 25px; font-weight: 600; color: {tile_col}; }}
      .wl-extra {{ display: flex; justify-content: space-between; align-items: center; background: #1A2130; border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 14px 20px; font-size: 24px; font-weight: 600; color: #F4F6FA; }}
      .wl-cta {{
        display: inline-flex;
        align-items: center;
        gap: 20px;
        background: {cta_bg};
        border: {cta_border};
        padding: 18px 34px;
        border-radius: 999px;
        box-shadow: {card_shadow};
        margin-top: 28px;
        position: relative;
        opacity: 0;
      }}
      .wl-url {{ font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; font-size: 38px; font-weight: 700; color: {cta_url_col}; letter-spacing: -0.02em; }}
      .wl-btn {{ background: {cta_btn_bg}; color: {cta_btn_col}; padding: 14px 30px; border-radius: 999px; font-size: 28px; font-weight: 700; }}
      .wl-ptr {{ position: absolute; right: 48px; bottom: -18px; width: 38px; height: 38px; opacity: 0; pointer-events: none; }}
    """
    cta_block = f"""
        <div id="{comp_id}-cta" class="wl-cta">
          <span id="{comp_id}-url" class="wl-url">wylth.com</span>
          <span id="{comp_id}-btn" class="wl-btn" data-layout-ignore>Book a demo</span>
          <svg id="{comp_id}-ptr" class="wl-ptr" viewBox="0 0 24 24" data-layout-ignore>
            <path d="M4 2L20 11L12.5 13.5L9.5 21L4 2Z" fill="#F4F6FA" stroke="#0B0E14" stroke-width="2"/>
          </svg>
        </div>
    """ if has_cta else ""
    body = f"""
    <div class="{'bg-dark' if is_dark else 'bg-studio'}">
      {bg_backdrop_html(th, broll_src, comp_id)}
      <canvas id="{comp_id}-three" style="position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none;opacity:0.12;" data-layout-ignore></canvas>
      <div id="{comp_id}-stage" class="safe-stage">
        <div id="{comp_id}-kicker" class="kicker" style="color:{'#C8A96A' if is_obs else 'var(--accent)'};">YOUR BRAND &bull; CLIENT APP + WEB OS</div>
        <h2 id="{comp_id}-title" class="headline {'headline-dark' if is_dark else ''}">{title_html}</h2>
        <div id="{comp_id}-app" class="wl-app">
          <div class="wl-head">
            <div class="wl-brand">
              <span class="wl-logo-box">YOUR LOGO</span>
              <span class="wl-domain">yourbrandwealth.in</span>
            </div>
            <span class="wl-badge" data-layout-ignore>WHITE-LABEL</span>
          </div>
          <div id="{comp_id}-vp" class="wl-vp">
            <div class="wl-vp-inner">
              <div class="wl-grid">
                <div class="wl-tile">Mutual Funds</div>
                <div class="wl-tile">Bonds</div>
                <div class="wl-tile">Fixed Deposits</div>
                <div class="wl-tile">Pre-IPO</div>
                <div class="wl-tile">Insurance</div>
                <div class="wl-tile" style="background:{lamf_bg};color:{lamf_col};font-weight:700;">LAMF</div>
              </div>
              <div class="wl-extra"><span>Unified BSE · NSE · MFU Cart</span><span style="color:#C8A96A;">Live Tax + XIRR</span></div>
            </div>
          </div>
        </div>
        {cta_block}
      </div>
    </div>
    """
    cta_tweens = f"""
      tl.fromTo("#{comp_id}-cta", {{ opacity: 0, y: 24, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out", immediateRender: false }}, {t_cta_early:.2f});
      tl.fromTo("#{comp_id}-ptr", {{ opacity: 0, x: 34, y: 24 }}, {{ opacity: 1, x: 0, y: -12, duration: 0.34, ease: "power3.out", immediateRender: false }}, {max(t_cta_early + 0.55, dur - 1.15):.2f});
      tl.to("#{comp_id}-btn", {{ scale: 0.92, duration: 0.10, yoyo: true, repeat: 1 }}, {max(t_cta_early + 0.95, dur - 0.72):.2f});
    """ if has_cta else ""
    script = f"""
      tl.fromTo("#{comp_id}-title", {{ opacity: 0, y: 22, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "expo.out" }}, 0.04);
      tl.fromTo("#{comp_id}-app", {{ opacity: 0, y: 50, scale: 0.94, rotationX: 10 }}, {{ opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.60, ease: "expo.out" }}, 0.12);
      tl.fromTo("#{comp_id} .wl-tile", {{ opacity: 0, scale: 0.88 }}, {{ opacity: 1, scale: 1, duration: 0.26, stagger: 0.06, ease: "back.out(1.4)" }}, 0.24);
      {cta_tweens}
      if (window.MotionSuperpowers) {{
        window.MotionSuperpowers.threeStageInit("#{comp_id}-three", tl, {{ duration: {dur:.2f}, wireColor: 0xc8a96a, coreColor: 0x3b82f6, haloColor: 0x94a3b8 }});
        window.MotionSuperpowers.lenisScrollWalkthrough("#{comp_id}-vp", tl, 64, {min(1.10, t_brand):.2f}, {max(1.2, t_cta_early - min(1.10, t_brand) + 0.45):.2f});
        window.MotionSuperpowers.reactBitsPrimitives.rbSpotlightCard("#{comp_id}-app", tl, {max(0.45, t_brand):.2f});
      }}
    """
    return wrap_scene(comp_id, style, body, script, th)


LAYOUT_BUILDERS = {
    "hook_expand": tpl_hook_expand,
    "aum_leak_hook": lambda b, t, br=None: tpl_construction_grid(b, t, br),
    "cursor_zoom": tpl_cursor_zoom,
    "construction_grid": tpl_construction_grid,
    "laser_scan": tpl_laser_scan,
    "split_compare": tpl_split_compare,
    "compounding_dual": tpl_compounding_dual,
    "versus_depth": tpl_versus_depth,
    "kinetic_wipe": lambda b, t, br=None: tpl_kinetic_wipe(b, t),
    "multi_shelf": lambda b, t, br=None: tpl_multi_shelf(b, t),
    "slot_cart": tpl_slot_cart,
    "churn_deck": lambda b, t, br=None: tpl_churn_deck(b, t),
    "pitch_whatsapp": tpl_pitch_whatsapp,
    "whitelabel_brand": tpl_whitelabel_brand,
    "odometer_ring": tpl_odometer_ring,
    "bento_kpi": tpl_bento_kpi,
    "kinetic_slam": tpl_kinetic_slam,
    "counter_app": lambda b, t, br=None: tpl_counter_app(b, t, br),
    "obsidian_price": lambda b, t, br=None: tpl_obsidian_price(b, t),
    "stamp_slam": tpl_stamp_slam,
    "cta_search": tpl_cta_search,
}


def build_captions_scene(timings: dict, theme: dict | None = None) -> str:
    th = theme or TEMPLATE_THEMES["obsidian_jarvis"]
    is_obs = bool(th.get("is_obsidian_wealth", False))
    style = f"""
      .cap-wrap {{
        position: absolute;
        left: 80px;
        right: 130px;
        bottom: 520px;
        height: 112px;
        display: flex;
        align-items: center;
        justify-content: center;
        pointer-events: none;
      }}
      .cap-pill {{
        position: absolute;
        max-width: 870px;
        padding: 14px 26px;
        border-radius: 18px;
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        align-items: center;
        gap: 8px 14px;
        font-family: 'Inter', 'Mukta', sans-serif;
        font-size: 46px;
        font-weight: 600;
        letter-spacing: -0.02em;
        line-height: 1.25;
        visibility: hidden;
        opacity: 0;
        border: 1px solid rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        box-shadow: 0 18px 42px rgba(0, 0, 0, 0.45);
      }}
      .cap-light {{ background: {th['cap_bg']}; color: {th['cap_text']}; }}
      .cap-dark {{ background: rgba(19, 24, 34, 0.88); color: #F4F6FA; }}
      .cap-w {{ display: inline-block; color: inherit; }}
    """
    pills_html = []
    compact_chunks = []
    dark_layouts = {"churn_deck", "obsidian_price", "laser_scan", "pitch_whatsapp", "whitelabel_brand", "compounding_dual", "aum_leak_hook"}
    active_word_col = th.get("cap_active", "#C8A96A")

    all_chunks = []
    for b in timings["beats"]:
        is_dark = bool(th.get("is_dark")) or b.get("layout") in dark_layouts
        cls = "cap-dark" if (is_dark or is_obs) else "cap-light"
        for c_idx, chunk in enumerate(b["captionChunks"]):
            all_chunks.append((b["index"], c_idx, cls, is_dark, chunk))

    for flat_idx, (b_idx, c_idx, cls, is_dark, chunk) in enumerate(all_chunks):
        gid = f"cg-{b_idx}-{c_idx}"
        spans = []
        words_spec = []
        for w_idx, w in enumerate(chunk["words"]):
            wid = f"{gid}-w{w_idx}"
            spans.append(f'<span id="{wid}" class="cap-w">{html.escape(w["text"])}</span>')
            words_spec.append([wid, w["absStart"], max(w["absStart"] + 0.13, w["absEnd"])])
        pills_html.append(f'<div id="{gid}" class="cap-pill {cls}" data-layout-allow-safe-zone>{" ".join(spans)}</div>')

        next_start = (
            all_chunks[flat_idx + 1][4]["absStartSec"]
            if flat_idx + 1 < len(all_chunks)
            else timings["totalDurationSec"]
        )
        st = round(max(0.0, chunk["absStartSec"] - 0.01), 3)
        en = round(min(max(chunk["absEndSec"] + 0.14, words_spec[-1][2] + 0.04), next_start - 0.01), 3)
        if en <= st + 0.16:
            en = round(st + 0.18, 3)
        compact_chunks.append([gid, st, en, 1 if is_dark else 0, words_spec])

    chunks_json = json.dumps(compact_chunks, separators=(",", ":"))
    script = f"""
      const CHUNKS = {chunks_json};
      for (const [gid, st, en, isDark, words] of CHUNKS) {{
        tl.set("#" + gid, {{ visibility: "visible", opacity: 1 }}, st);
        tl.fromTo("#" + gid, {{ y: 8, scale: 0.96 }}, {{ y: 0, scale: 1, duration: 0.12, ease: "power3.out" }}, st);
        tl.set("#" + gid, {{ visibility: "hidden", opacity: 0 }}, en);
        const baseCol = isDark ? "#F4F6FA" : "#F8FAFC";
        const doneCol = isDark ? "#F4F6FA" : "#E2E8F0";
        for (const [wid, ws, we] of words) {{
          tl.fromTo("#" + wid, {{ color: baseCol, scale: 1 }}, {{ color: "{active_word_col}", scale: 1.06, duration: 0.13, ease: "power2.out" }}, ws);
          tl.to("#" + wid, {{ color: doneCol, scale: 1, duration: 0.08 }}, we);
        }}
      }}
    """
    body = f'    <div class="cap-wrap">\n      {"".join(pills_html)}\n    </div>'
    return wrap_scene("captions", style, body, script, th)


def build_progress_scene(timings: dict, theme: dict | None = None) -> str:
    """Global 4px @y260 progress bar tracking 0 -> 100% linearly across the full reel."""
    th = theme or TEMPLATE_THEMES["obsidian_jarvis"]
    dur = float(timings.get("totalDurationSec", 33.0))
    track_col = th.get("progress_track", "rgba(255,255,255,0.08)")
    fill_bg = th.get("progress_fill", th.get("accent", "#C8A96A"))
    return f"""<template>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    .prog-track {{
      position: absolute;
      left: 80px;
      top: 260px;
      width: 920px;
      height: 4px;
      border-radius: 999px;
      background: {track_col};
      overflow: hidden;
      pointer-events: none;
    }}
    .prog-fill {{
      width: 100%;
      height: 100%;
      background: {fill_bg};
      transform-origin: left center;
      transform: scaleX(0);
    }}
  </style>
  <div id="root" data-composition-id="progress" data-width="1080" data-height="1920">
    <div class="prog-track" data-layout-ignore>
      <div id="prog-fill" class="prog-fill"></div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#prog-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.3f}, ease: "none", transformOrigin: "left center" }}, 0);
    window.__timelines["progress"] = tl;
  </script>
</template>
"""


def sync_assets(reel_dir: Path) -> None:
    audio_dst = reel_dir / "assets" / "audio"
    wylth_dst = reel_dir / "assets" / "wylth"
    audio_dst.mkdir(parents=True, exist_ok=True)
    wylth_dst.mkdir(parents=True, exist_ok=True)

    for mp3 in Path("work/audio").glob("beat_*.mp3"):
        shutil.copy2(mp3, audio_dst / mp3.name)

    for asset in STAGED_ASSETS:
        src = HARVEST_ASSET_DIR / asset
        dst = wylth_dst / asset
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)

    js_dst = reel_dir / "assets" / "js"
    js_dst.mkdir(parents=True, exist_ok=True)
    sp_src = Path("scripts/motion-superpowers.js")
    if sp_src.exists():
        shutil.copy2(sp_src, js_dst / "motion-superpowers.js")

    broll_dst = reel_dir / "assets" / "broll"
    broll_clips = []
    for folder in (BROLL_DIR, RAW_FOOTAGE_DIR):
        if folder.exists():
            broll_clips.extend(sorted(folder.glob("*.mp4")))
    if broll_clips:
        broll_dst.mkdir(parents=True, exist_ok=True)
        for clip in broll_clips[:4]:
            shutil.copy2(clip, broll_dst / clip.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 30fps multi-template HyperFrames composition")
    parser.add_argument("--timings", default=str(DEFAULT_TIMINGS), help="Path to work/timings.json")
    parser.add_argument("--reel-dir", default=str(DEFAULT_REEL_DIR), help="Target HyperFrames project dir")
    args = parser.parse_args()

    t0 = time.perf_counter()
    timings = json.loads(Path(args.timings).read_text(encoding="utf-8"))
    template_id = timings.get("templateId", "apple_studio")
    theme = TEMPLATE_THEMES.get(template_id, TEMPLATE_THEMES["apple_studio"])
    reel_dir = Path(args.reel_dir)
    comp_dir = reel_dir / "compositions"
    comp_dir.mkdir(parents=True, exist_ok=True)

    sync_assets(reel_dir)

    broll_dir = reel_dir / "assets" / "broll"
    broll_files = sorted(broll_dir.glob("*.mp4")) if broll_dir.exists() else []
    broll_src = f"assets/broll/{broll_files[0].name}" if (template_id == "hybrid_broll" and broll_files) else None

    fps = int(timings.get("fps", 30))
    total_dur = timings["totalDurationSec"]
    sfx_durations: dict[str, float] = timings.get("sfxDurations", {})

    hosts_html = []
    audio_html = [
        f'<audio id="bgm" src="assets/sfx/music.wav" data-start="0" data-duration="{total_dur}" data-track-index="2" data-volume="0.14" data-fade-out="1.2"></audio>'
    ]

    for idx, beat in enumerate(timings["beats"]):
        comp_id = beat["id"]
        layout = beat.get("layout", "multi_shelf")
        builder = LAYOUT_BUILDERS.get(layout, LAYOUT_BUILDERS["multi_shelf"])
        (comp_dir / f"{comp_id}.html").write_text(builder(beat, theme, broll_src), encoding="utf-8")

        hosts_html.append(
            f'<div id="{comp_id}" data-composition-id="{comp_id}" data-composition-src="compositions/{comp_id}.html" '
            f'data-start="{beat["startSec"]}" data-duration="{beat["durationSec"]}" data-track-index="0" '
            f'data-track-kind="graphics" data-width="1080" data-height="1920"></div>'
        )
        vo_dur = beat["audioDurationSec"]
        audio_html.append(
            f'<audio id="vo_{idx + 1}" src="{beat["audioFile"]}" data-start="{beat["startSec"]}" '
            f'data-duration="{vo_dur}" data-track-index="3" data-volume="1"></audio>'
        )

        sfx_name = beat.get("sfx", "")
        if sfx_name and sfx_name in sfx_durations:
            sfx_offset = 0.04 if idx > 0 else 0.35
            st = round(beat["startSec"] + sfx_offset, 3)
            sdur = min(sfx_durations[sfx_name], max(0.28, beat["durationSec"] - 0.28))
            audio_html.append(
                f'<audio id="sfx_{idx + 1}" src="assets/sfx/{sfx_name}" data-start="{st}" '
                f'data-duration="{sdur:.3f}" data-track-index="4" data-volume="0.30"></audio>'
            )
        mid_map = {
            "aum_leak_hook": (("drain", "redemptions"), "pop.wav"),
            "laser_scan": (("flag", "hundred"), "chime.wav"),
            "compounding_dual": (("compounding", "alive"), "pop.wav"),
            "pitch_whatsapp": (("whatsapp", "crm"), "click.wav"),
            "obsidian_price": (("ten", "thousand"), "pop.wav"),
            "whitelabel_brand": (("wylth.com", "book"), "click.wav"),
        }
        if layout in mid_map and sfx_durations.get(mid_map[layout][1]):
            kws, msfx = mid_map[layout]
            m_rel = find_any_word_start(beat, kws, min(beat["durationSec"] - 0.45, beat["durationSec"] * 0.58))
            m_st = round(beat["startSec"] + m_rel, 3)
            m_dur = min(sfx_durations[msfx], max(0.12, beat["durationSec"] - m_rel - 0.12))
            if m_dur > 0.08:
                audio_html.append(
                    f'<audio id="msfx_{idx + 1}" src="assets/sfx/{msfx}" data-start="{m_st}" '
                    f'data-duration="{m_dur:.3f}" data-track-index="4" data-volume="0.24"></audio>'
                )

    (comp_dir / "captions.html").write_text(build_captions_scene(timings, theme), encoding="utf-8")
    hosts_html.append(
        f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
        f'data-start="0" data-duration="{total_dur}" data-track-index="1" data-track-kind="captions" '
        f'data-width="1080" data-height="1920"></div>'
    )
    (comp_dir / "progress.html").write_text(build_progress_scene(timings, theme), encoding="utf-8")
    hosts_html.append(
        f'<div id="progress" data-composition-id="progress" data-composition-src="compositions/progress.html" '
        f'data-start="0" data-duration="{total_dur}" data-track-index="5" '
        f'data-width="1080" data-height="1920"></div>'
    )

    index_html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@500;600;700&family=Inter:wght@500;600;700;800;900&family=JetBrains+Mono:wght@600;700&family=Mukta:wght@600;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/lenis@1.3.26/dist/lenis.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"></script>
    <script src="assets/js/motion-superpowers.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: {theme.get('html_bg', theme['canvas_bg'])};
        font-family: 'Inter', 'Mukta', sans-serif;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total_dur}"
      data-width="1080"
      data-height="1920"
      data-fps="{fps}"
    >
      {"".join(hosts_html)}
      {"".join(audio_html)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    (reel_dir / "index.html").write_text(index_html, encoding="utf-8")
    elapsed = time.perf_counter() - t0
    print(f"Built HyperFrames composition in {elapsed:.2f}s ({total_dur}s @ {fps}fps) -> {reel_dir}", flush=True)


if __name__ == "__main__":
    main()
