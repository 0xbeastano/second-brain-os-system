"""
Unified Topic-to-MP4 Orchestrator for Wylth AI Second Brain Reels:
  1. Grounded Context Retrieval (`context/*.md` + `wiki/*.md` Script-safe claims & Do not claim)
  2. Deterministic QA Gate (word count 85-110, Kallaway 3-hook header, buzzwords,
     Do not claim checks, and valid HyperFrames Layout tags)
  3. End-to-End Execution (`scripts/run_reel_pipeline.py` -> optional `--sync-brain`)
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from generate_hyperframes_timings import parse_storyboard

ROOT = Path(__file__).resolve().parent.parent

VALID_LAYOUTS = {
    "hook_expand",
    "aum_leak_hook",
    "cursor_zoom",
    "construction_grid",
    "laser_scan",
    "split_compare",
    "compounding_dual",
    "versus_depth",
    "kinetic_wipe",
    "multi_shelf",
    "slot_cart",
    "churn_deck",
    "pitch_whatsapp",
    "whitelabel_brand",
    "odometer_ring",
    "bento_kpi",
    "kinetic_slam",
    "counter_app",
    "obsidian_price",
    "stamp_slam",
    "cta_search",
}

DEFAULT_BANNED_BUZZWORDS = [
    "synergy",
    "leverage",
    "seamless",
    "holistic",
    "empower",
    "revolutionize",
    "cutting-edge",
    "game-changer",
    "next-gen",
    "ecosystem",
    "robust",
    "unlock",
    "streamline",
    "elevate",
    "paradigm",
    "best-in-class",
]

FORBIDDEN_CLAIM_PATTERNS: list[tuple[str, str]] = [
    (r"\bguaranteed?\s+(?:returns?|alpha|outperformance|growth|approval|savings?|retention)\b", "Guaranteed financial/outcome claim prohibited by wiki/voice rules"),
    (r"\bzero\s+(?:churn|redemptions?|exit\s+loads?)\b", "Zero churn / zero exit load claim prohibited by wiki"),
    (r"\b(?:100%|95%)\s*accura", "Unverified AI prediction accuracy percentage prohibited by wiki/client-churn-predictor.md"),
    (r"\b(?:15|fifteen)\s+products\b", "Ungrounded '15 products' claim (wiki/white-label-multi-asset.md lists 6 asset classes)"),
    (r"\bautomated\s+tax\s+filing\b|\bCA\s+tax\s+advice\b", "Prohibited by wiki/place-order-2.md"),
    (r"\blive\s+in\s+24\s+hours\b", "Custom app-store launch timeline prohibited by wiki/white-label-multi-asset.md"),
    (r"\bexecutes?\s+in\s+\d+\s+seconds?\b", "Invented execution speed prohibited by wiki/place-order-2.md"),
    (r"\bstock[- ]tip\b", "Stock-tip advisory prohibited by wiki/research-360.md"),
]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "wylth-reel"


def load_banned_buzzwords() -> list[str]:
    voice_path = ROOT / "context" / "voice-and-style.md"
    if not voice_path.exists():
        return DEFAULT_BANNED_BUZZWORDS
    raw = voice_path.read_text(encoding="utf-8")
    m = re.search(r"\*\*Banned words:\*\*\s*\*?([^*\n]+)\*?", raw, re.IGNORECASE)
    if not m:
        return DEFAULT_BANNED_BUZZWORDS
    words = [w.strip().lower().rstrip(".") for w in m.group(1).split(",") if w.strip()]
    return words or DEFAULT_BANNED_BUZZWORDS


def extract_section_bullets(md_text: str, heading: str) -> list[str]:
    pattern = rf"^##\s+{re.escape(heading)}\s*\r?\n(.*?)(?=^##\s|\Z)"
    m = re.search(pattern, md_text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if not m:
        return []
    bullets = []
    for line in m.group(1).splitlines():
        clean = line.strip()
        if clean.startswith("-"):
            bullets.append(clean.lstrip("- ").strip())
    return bullets


def retrieve_grounded_context(query_text: str) -> list[dict]:
    tokens = {
        tok
        for tok in re.findall(r"[a-z0-9]{3,}", query_text.lower())
        if tok not in {"the", "and", "for", "with", "how", "are", "from", "into", "your", "wylth"}
    }
    docs: list[dict] = []
    for folder in ("context", "wiki"):
        for p in sorted((ROOT / folder).glob("*.md")):
            raw = p.read_text(encoding="utf-8")
            lowered = raw.lower()
            score = sum(lowered.count(tok) for tok in tokens)
            if p.name in {"about-wylth.md", "voice-and-style.md", "index.md"}:
                score += 2
            docs.append(
                {
                    "path": p.relative_to(ROOT).as_posix(),
                    "score": score,
                    "safe_claims": extract_section_bullets(raw, "Script-safe claims"),
                    "do_not_claim": extract_section_bullets(raw, "Do not claim"),
                }
            )
    docs.sort(key=lambda d: (-d["score"], d["path"]))
    return docs[:6]


def run_deterministic_qa(script_path: Path) -> tuple[bool, list[tuple[str, bool, str]]]:
    raw = script_path.read_text(encoding="utf-8")
    title_hook, beats = parse_storyboard(script_path)
    checks: list[tuple[str, bool, str]] = []

    if not beats:
        return False, [("Storyboard Parse", False, f"No spoken beats found in {script_path.as_posix()}")]

    # 1. Spoken Word Count (85-110 words)
    all_spoken = " ".join(b["spoken"] for b in beats)
    words = re.findall(r"\S+", all_spoken)
    wc = len(words)
    checks.append(("Spoken Word Count (85-110)", 85 <= wc <= 110, f"{wc} words across {len(beats)} beats"))

    # 2. Kallaway 3-Hook Alignment Header & Beat 1 Constraints
    has_subject = bool(re.search(r"\*\*Single Subject\b", raw, re.IGNORECASE))
    has_question = bool(re.search(r"\*\*Single Question\b", raw, re.IGNORECASE))
    has_visual_hook = bool(re.search(r"\*\*Visual Hook\b", raw, re.IGNORECASE))
    beat1_spoken_wc = len(re.findall(r"\S+", beats[0]["spoken"]))
    title_wc = len(re.findall(r"\S+", title_hook))
    hook_ok = (
        has_subject
        and has_question
        and has_visual_hook
        and bool(title_hook)
        and 1 <= beat1_spoken_wc <= 12
        and 1 <= title_wc <= 6
    )
    checks.append(
        (
            "Kallaway 3-Hook Alignment",
            hook_ok,
            f"Spoken={beat1_spoken_wc}/12w, Title='{title_hook}' ({title_wc}/6w)",
        )
    )

    # 3. Zero Banned Corporate Buzzwords
    buzzwords = load_banned_buzzwords()
    combined_spoken_screen = " ".join(f"{b['spoken']} {b['onScreen']}" for b in beats).lower()
    found_buzz = [bw for bw in buzzwords if re.search(rf"\b{re.escape(bw)}\b", combined_spoken_screen)]
    checks.append(
        (
            "Zero Corporate Buzzwords",
            len(found_buzz) == 0,
            "Clean (0 matches)" if not found_buzz else f"Found banned: {', '.join(found_buzz)}",
        )
    )

    # 4. Do Not Claim Guardrails + Grounded CTA
    violations = [
        desc
        for pat, desc in FORBIDDEN_CLAIM_PATTERNS
        if re.search(pat, combined_spoken_screen, re.IGNORECASE)
    ]
    has_cta = "wylth.com" in all_spoken.lower()
    if not has_cta:
        violations.append("Missing required wylth.com CTA in spoken lines")
    checks.append(
        (
            "Wiki Grounding & Do-Not-Claim",
            len(violations) == 0,
            "Clean + wylth.com CTA verified" if not violations else "; ".join(violations),
        )
    )

    # 5. Valid HyperFrames Layout Tags + Strict No-Generated-Images Policy
    invalid_layouts = [
        f"{b['id']}={b['layout']}"
        for b in beats
        if b["layout"] not in VALID_LAYOUTS
    ]
    checks.append(
        (
            "Valid HyperFrames Layouts",
            len(invalid_layouts) == 0,
            f"All {len(beats)} beats mapped cleanly" if not invalid_layouts else f"Invalid: {', '.join(invalid_layouts)}",
        )
    )
    banned_img_hits = re.findall(
        r"(?:nano-3d|hero-shield-3d|ai-core-3d|vault-cart-3d|wealth-coin-3d|stock image|ai-generated image)",
        raw,
        re.IGNORECASE,
    )
    checks.append(
        (
            "No Generated Images (Live Graphs Only)",
            len(banned_img_hits) == 0,
            "100% live data-viz/SVG/code animations (0 generated images)"
            if not banned_img_hits
            else f"Blocked banned asset refs: {', '.join(set(banned_img_hits))}",
        )
    )

    passed = all(ok for _, ok, _ in checks)
    return passed, checks


def main() -> None:
    parser = argparse.ArgumentParser(description="Unified Topic-to-MP4 Wylth Reel Orchestrator")
    parser.add_argument("--topic", help="Topic string for grounded context lookup")
    parser.add_argument("--script", help="Path to Markdown storyboard (e.g. outputs/reel-beat-big-firms.md)")
    parser.add_argument("--slug", help="Output slug override")
    parser.add_argument("--out", help="Output MP4 path (default: Export/<slug>.mp4)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--rate", default="+34%", help="Edge-TTS speaking rate (default: +34%%)")
    parser.add_argument("--template", default="", help="Editing template ID override (auto-reads **Template:** if omitted)")
    parser.add_argument("--angle", default="", help="Script angle key override (auto-reads **Script Angle:** if omitted)")
    parser.add_argument("--sync-brain", action="store_true", help="Recompile site/brain-data.json via build_brain_site.py")
    parser.add_argument("--qa-only", action="store_true", help="Run grounded retrieval + deterministic QA gate without rendering")
    args = parser.parse_args()

    if not args.topic and not args.script:
        parser.error("Provide --script <path> or --topic <text>")

    script_path: Path | None = None
    if args.script:
        script_path = (ROOT / args.script).resolve() if not Path(args.script).is_absolute() else Path(args.script)
    elif args.topic:
        inferred_slug = args.slug or slugify(args.topic)
        candidate = ROOT / "outputs" / f"reel-{inferred_slug}.md"
        if candidate.exists():
            script_path = candidate

    query_basis = args.topic or ""
    if script_path and script_path.exists():
        query_basis = f"{query_basis} {script_path.read_text(encoding='utf-8')[:600]}"

    print("\n=== [1/4 GROUNDED CONTEXT RETRIEVAL] ===", flush=True)
    retrieved = retrieve_grounded_context(query_basis)
    for item in retrieved:
        print(f"  - {item['path']} (relevance={item['score']})", flush=True)
        for c in item["safe_claims"][:2]:
            print(f"      [SAFE] {c}", flush=True)
        for d in item["do_not_claim"][:2]:
            print(f"      [AVOID] {d}", flush=True)

    if not script_path or not script_path.exists():
        inferred_slug = args.slug or slugify(args.topic or "reel")
        print(
            f"\n[STOP] No storyboard found at outputs/reel-{inferred_slug}.md.\n"
            f"Run kallaway-hooks -> wylth-reel-script grounded in the files above, "
            f"then re-run with --script outputs/reel-{inferred_slug}.md.",
            flush=True,
        )
        sys.exit(2)

    print(f"\n=== [2/4 DETERMINISTIC QA GATE: {script_path.relative_to(ROOT).as_posix()}] ===", flush=True)
    passed, checks = run_deterministic_qa(script_path)
    for label, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        print(f"  [{tag}] {label}: {detail}", flush=True)

    if not passed:
        print("\n[BLOCKED] Deterministic QA gate failed. Fix storyboard violations before rendering.", flush=True)
        sys.exit(2)

    slug = args.slug or re.sub(r"^reel-", "", script_path.stem)
    out_rel = args.out or f"Export/{slug}.mp4"
    md_raw = script_path.read_text(encoding="utf-8")
    tpl_match = re.search(r"\*\*Template:\*\*\s*`([^`]+)`", md_raw, re.IGNORECASE)
    ang_match = re.search(r"\*\*Script Angle:\*\*\s*`([^`]+)`", md_raw, re.IGNORECASE)
    template_id = args.template.strip() or (tpl_match.group(1).strip() if tpl_match else "")
    script_angle = args.angle.strip() or (ang_match.group(1).strip() if ang_match else "")

    if args.qa_only:
        print(f"\n[QA-ONLY COMPLETE] Ready to render: {out_rel}", flush=True)
        return

    print(f"\n=== [3/4 HYPERFRAMES RENDER PIPELINE -> {out_rel}] ===", flush=True)
    py = sys.executable
    pipeline_cmd = [
        py,
        str(ROOT / "scripts" / "run_reel_pipeline.py"),
        "--script",
        str(script_path.relative_to(ROOT)),
        "--out",
        out_rel,
        "--fps",
        str(args.fps),
        "--rate",
        args.rate,
    ]
    if template_id:
        pipeline_cmd.extend(["--template", template_id])
    if script_angle:
        pipeline_cmd.extend(["--angle", script_angle])
    subprocess.run(
        pipeline_cmd,
        cwd=str(ROOT),
        check=True,
    )

    if args.sync_brain:
        print("\n=== [4/4 SYNCING TO 3D NEURAL BRAIN (site/brain-data.json)] ===", flush=True)
        subprocess.run([py, str(ROOT / "scripts" / "build_brain_site.py")], cwd=str(ROOT), check=True)


if __name__ == "__main__":
    main()
