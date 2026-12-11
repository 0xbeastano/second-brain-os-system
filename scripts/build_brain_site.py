import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(".")
SITE_DIR = ROOT / "site"
ASSETS_DIR = SITE_DIR / "assets"

CORE_SKILL_NAMES = {
    "kallaway-hooks",
    "wylth-reel-script",
    "reel-qa-audit",
    "reel-video-builder",
    "kinetic-motion-director",
    "remotion-motion-graphics",
    "spatial-glass-motion",
    "wylth-asset-harvester",
    "saas-explainer-video",
    "saas-motion-explainer",
    "viral-reel-scaler",
    "viral-reel-studio",
    "react-bits-three-lenis",
    "reel-design-engine",
    "apple-motion",
    "apple-design",
    "launch-video",
    "motion-design",
    "remotion-best-practices",
    "remotion-captions",
}

CLUSTER_META = {
    "control": {"label": "Control Plane", "color": "#F59E0B"},
    "wiki": {"label": "Grounded Wiki", "color": "#3B82F6"},
    "context": {"label": "Context & Avatar", "color": "#10B981"},
    "references": {"label": "Hook Craft", "color": "#8B5CF6"},
    "skills": {"label": "Agent Skills", "color": "#06B6D4"},
    "outputs": {"label": "Outputs & Logs", "color": "#F43F5E"},
}


def strip_frontmatter(text: str) -> tuple[dict, str]:
    fm: dict[str, str] = {}
    body = text
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?(.*)$", text, re.DOTALL)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip().strip('"').strip("'")
        body = m.group(2)
    return fm, body


def extract_title_and_summary(path: Path, fm: dict, body: str) -> tuple[str, str]:
    title = fm.get("name", "")
    if not title:
        h1 = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        title = h1.group(1).strip() if h1 else path.stem

    summary = fm.get("description", "")
    if not summary:
        for para in body.splitlines():
            clean = para.strip()
            if (
                not clean
                or clean.startswith("#")
                or clean.startswith("---")
                or clean.startswith("|")
                or clean.startswith("```")
            ):
                continue
            clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
            clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", clean)
            clean = clean.lstrip(">*- ").strip()
            if len(clean) >= 18:
                summary = clean[:180] + ("..." if len(clean) > 180 else "")
                break
    if not summary:
        summary = f"Markdown node at {path.as_posix()}"
    return title, summary


def collect_files() -> list[tuple[Path, str]]:
    files: list[tuple[Path, str]] = []
    for fixed in (
        "AGENTS.md",
        "CLAUDE.md",
        "SYSTEM-DESIGN.md",
        "MASTER-SYSTEM-PLANNER.md",
        "README.md",
    ):
        p = ROOT / fixed
        if p.exists():
            files.append((p, "control"))

    for p in sorted((ROOT / "context").glob("*.md")):
        files.append((p, "context"))
    for p in sorted((ROOT / "wiki").glob("*.md")):
        files.append((p, "wiki"))
    for p in sorted((ROOT / "references").glob("*.md")):
        files.append((p, "references"))

    skills_root = ROOT / ".agents" / "skills"
    if skills_root.exists():
        for d in sorted(skills_root.iterdir()):
            if d.is_dir() and d.name in CORE_SKILL_NAMES:
                sk = d / "SKILL.md"
                if sk.exists():
                    files.append((sk, "skills"))

    for p in sorted((ROOT / "outputs").glob("*.md")):
        files.append((p, "outputs"))

    plog = ROOT / "prompts" / "prompt-log.md"
    if plog.exists():
        files.append((plog, "outputs"))

    return files


def extract_edges(nodes: list[dict], raw_texts: dict[str, str]) -> list[dict]:
    id_set = {n["id"] for n in nodes}
    wiki_slug_to_id = {}
    skill_name_to_id = {}
    for n in nodes:
        if n["cluster"] == "wiki":
            wiki_slug_to_id[Path(n["id"]).stem] = n["id"]
        elif n["cluster"] == "skills":
            skill_name_to_id[Path(n["id"]).parent.name] = n["id"]

    seen: set[tuple[str, str, str]] = set()
    edges: list[dict] = []

    def add_edge(src: str, dst: str, kind: str) -> None:
        if src == dst or dst not in id_set:
            return
        key = (src, dst, kind)
        if key not in seen:
            seen.add(key)
            edges.append({"source": src, "target": dst, "kind": kind})

    for n in nodes:
        src = n["id"]
        txt = raw_texts[src]

        # 1. Karpathy [[wikilinks]]
        for slug in re.findall(r"\[\[([a-zA-Z0-9_-]+)\]\]", txt):
            if slug in wiki_slug_to_id:
                add_edge(src, wiki_slug_to_id[slug], "wikilink")

        # 2. Direct file path mentions
        for candidate in id_set:
            if candidate == src:
                continue
            if candidate in txt:
                add_edge(src, candidate, "reference")

        # 3. Skill slug references inside prompts/routing/other docs
        for sk_name, sk_id in skill_name_to_id.items():
            if sk_id == src:
                continue
            if re.search(rf"\b{re.escape(sk_name)}\b", txt):
                add_edge(src, sk_id, "reference")

    return edges


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Copy finished reel MP4s into site/assets/ and generate poster thumbnails
    src_mp4 = ROOT / "outputs" / "wylth-reel.mp4"
    dst_mp4 = ASSETS_DIR / "wylth-reel.mp4"
    if src_mp4.exists():
        shutil.copy2(src_mp4, dst_mp4)
    src_mp4_v3 = ROOT / "outputs" / "wylth-reel-3d.mp4"
    dst_mp4_v3 = ASSETS_DIR / "wylth-reel-3d.mp4"
    if src_mp4_v3.exists():
        shutil.copy2(src_mp4_v3, dst_mp4_v3)
    src_mp4_v4 = ROOT / "Export" / "wylth-beat-big-firms.mp4"
    dst_mp4_v4 = ASSETS_DIR / "wylth-beat-big-firms.mp4"
    if src_mp4_v4.exists():
        shutil.copy2(src_mp4_v4, dst_mp4_v4)
        poster_hf = ASSETS_DIR / "poster-hf.jpg"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                "1.5",
                "-i",
                str(src_mp4_v4),
                "-vframes",
                "1",
                "-q:v",
                "2",
                str(poster_hf),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    src_mp4_v5 = ROOT / "Export" / "wylth-stop-redemptions-live-graphs.mp4"
    dst_mp4_v5 = ASSETS_DIR / "wylth-stop-redemptions-live-graphs.mp4"
    if src_mp4_v5.exists():
        shutil.copy2(src_mp4_v5, dst_mp4_v5)
        poster_lg = ASSETS_DIR / "poster-live-graphs.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", "4.8", "-i", str(src_mp4_v5), "-vframes", "1", "-q:v", "2", str(poster_lg)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    src_mp4_v6 = ROOT / "Export" / "wylth-editorial-3d-roi.mp4"
    dst_mp4_v6 = ASSETS_DIR / "wylth-editorial-3d-roi.mp4"
    if src_mp4_v6.exists():
        shutil.copy2(src_mp4_v6, dst_mp4_v6)
        poster_ed = ASSETS_DIR / "poster-editorial.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", "4.9", "-i", str(src_mp4_v6), "-vframes", "1", "-q:v", "2", str(poster_ed)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    src_mp4_v7 = ROOT / "Export" / "wylth-stop-redemptions-v3.mp4"
    dst_mp4_v7 = ASSETS_DIR / "wylth-stop-redemptions-v3.mp4"
    if src_mp4_v7.exists():
        shutil.copy2(src_mp4_v7, dst_mp4_v7)
        poster_v7 = ASSETS_DIR / "poster-v3-sync.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", "8.6", "-i", str(src_mp4_v7), "-vframes", "1", "-q:v", "2", str(poster_v7)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    poster_src = ROOT / "build" / "frames" / "v5_beat_01.png"
    if poster_src.exists():
        from PIL import Image
        Image.open(poster_src).convert("RGB").save(ASSETS_DIR / "poster.jpg", quality=90)
    poster_src_v3 = ROOT / "build" / "frames-3d" / "beat_01.png"
    if poster_src_v3.exists():
        from PIL import Image
        Image.open(poster_src_v3).convert("RGB").save(ASSETS_DIR / "poster-3d.jpg", quality=90)

    collected = collect_files()
    nodes = []
    raw_texts = {}

    for p, cluster in collected:
        rel_id = p.relative_to(ROOT).as_posix()
        raw = p.read_text(encoding="utf-8")
        fm, body = strip_frontmatter(raw)
        title, summary = extract_title_and_summary(p, fm, body)
        word_count = len(re.findall(r"\S+", raw))

        raw_texts[rel_id] = raw
        nodes.append(
            {
                "id": rel_id,
                "title": title,
                "cluster": cluster,
                "clusterLabel": CLUSTER_META[cluster]["label"],
                "color": CLUSTER_META[cluster]["color"],
                "summary": summary,
                "wordCount": word_count,
                "content": raw,
            }
        )

    edges = extract_edges(nodes, raw_texts)

    # Compute node degrees for neuron scaling
    degree = {n["id"]: 0 for n in nodes}
    for e in edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1
    for n in nodes:
        n["connections"] = degree[n["id"]]
        n["val"] = 3 + min(14, degree[n["id"]] * 1.4)

    # Load QA status & reel metrics
    qa_text = (ROOT / "outputs" / "qa-final.md").read_text(encoding="utf-8") if (ROOT / "outputs" / "qa-final.md").exists() else ""
    qa_status = "PASS" if "PASS" in qa_text else "UNKNOWN"
    timeline_path = ROOT / "remotion-studio" / "src" / "data" / "timeline.json"
    timeline_meta = {}
    if timeline_path.exists():
        tl = json.loads(timeline_path.read_text(encoding="utf-8"))
        timeline_meta = {
            "fps": tl.get("fps", 30),
            "totalFrames": tl.get("totalFrames", 0),
            "durationSec": tl.get("totalDurationSec", 0),
            "beatCount": len(tl.get("beats", [])),
            "voice": tl.get("voice", "en-IN-PrabhatNeural"),
        }

    timeline_v3_path = ROOT / "remotion-studio" / "src" / "data" / "timeline-v3.json"
    timeline_v3_meta = {}
    if timeline_v3_path.exists():
        tl3 = json.loads(timeline_v3_path.read_text(encoding="utf-8"))
        timeline_v3_meta = {
            "fps": tl3.get("fps", 30),
            "totalFrames": tl3.get("totalFrames", 0),
            "durationSec": tl3.get("totalDurationSec", 0),
            "beatCount": len(tl3.get("beats", [])),
            "voice": tl3.get("voice", "en-IN-PrabhatNeural"),
        }

    timings_hf_path = ROOT / "work" / "timings.json"
    timeline_v4_meta = {}
    if timings_hf_path.exists():
        thf = json.loads(timings_hf_path.read_text(encoding="utf-8"))
        hf_fps = thf.get("fps", 30)
        hf_dur = round(float(thf.get("totalDurationSec", 39.37)), 2)
        timeline_v4_meta = {
            "fps": hf_fps,
            "totalFrames": round(hf_dur * hf_fps),
            "durationSec": hf_dur,
            "beatCount": len(thf.get("beats", [])),
            "voice": thf.get("voice", "en-IN-PrabhatNeural"),
        }

    counts_by_cluster = {}
    for k in CLUSTER_META:
        counts_by_cluster[k] = sum(1 for n in nodes if n["cluster"] == k)

    four_cs = [
        {
            "key": "Context",
            "score": "100%",
            "metric": f"{counts_by_cluster['context']} Evergreen Docs + {counts_by_cluster['control']} Control Plane",
            "detail": "Wylth (~₹10,000/yr flat, A3 Tech), MFD/IFA/RIA avatar pain points, and active-voice / zero-buzzword constraints.",
        },
        {
            "key": "Connections (Wiki)",
            "score": f"{sum(1 for e in edges if e['kind'] == 'wikilink')} Links",
            "metric": f"{counts_by_cluster['wiki']} Grounded Wiki Pages",
            "detail": "Interconnected [[wikilinks]] with explicit Script-safe claims and Do not claim hallucination guardrails.",
        },
        {
            "key": "Capabilities (Skills)",
            "score": f"{counts_by_cluster['skills']} Active",
            "metric": "Script + QA + HyperFrames + Remotion",
            "detail": "Single-job composable SKILL.md workflows evolved continuously via the Bike Method.",
        },
        {
            "key": "Cadence (QA & Ship)",
            "score": qa_status,
            "metric": f"3 Flagship Reels + {counts_by_cluster['outputs']} Deliverables",
            "detail": f"Automated WordBoundary per-beat audio lock ({timeline_v4_meta.get('beatCount', 8)} beats @ {timeline_v4_meta.get('fps', 30)}fps) + PASS QA gate.",
        },
    ]

    video_v7 = {
        "id": "v7",
        "label": "V7 // Word-Synced + Lenis Scroll (Stop Redemptions V3)",
        "title": "Stop Client Redemptions & Grow SIPs (Word-Synced + Lenis Scroll V3)",
        "src": "assets/wylth-stop-redemptions-v3.mp4",
        "poster": "assets/poster-v3-sync.jpg" if (ASSETS_DIR / "poster-v3-sync.jpg").exists() else "assets/poster-live-graphs.jpg",
        "docId": "outputs/reel-how-wylth-ai-helps-mfds-stop-client-redemptions-and-grow-sips-obsidian_jarvis.md",
        "sizeMb": round(dst_mp4_v7.stat().st_size / (1024 * 1024), 2) if dst_mp4_v7.exists() else 0,
        **timeline_v4_meta,
    }
    video_v5 = {
        "id": "v5",
        "label": "V5 // Live Graphs + Three.js (Stop Redemptions)",
        "title": "Stop Client Redemptions & Grow SIPs (100% Live Data-Viz)",
        "src": "assets/wylth-stop-redemptions-live-graphs.mp4",
        "poster": "assets/poster-live-graphs.jpg" if (ASSETS_DIR / "poster-live-graphs.jpg").exists() else "assets/poster-hf.jpg",
        "docId": "outputs/reel-how-wylth-ai-helps-mfds-stop-client-redemptions-and-grow-sips-obsidian_jarvis.md",
        "sizeMb": round(dst_mp4_v5.stat().st_size / (1024 * 1024), 2) if dst_mp4_v5.exists() else 0,
        **timeline_v4_meta,
    }
    video_v6 = {
        "id": "v6",
        "label": "V6 // Editorial 3D Tactile (AUM Fees)",
        "title": "Stop Paying AUM Software Fees (T7 Editorial 3D Tactile)",
        "src": "assets/wylth-editorial-3d-roi.mp4",
        "poster": "assets/poster-editorial.jpg" if (ASSETS_DIR / "poster-editorial.jpg").exists() else "assets/poster-hf.jpg",
        "docId": "outputs/reel-editorial-3d-roi.md",
        "sizeMb": round(dst_mp4_v6.stat().st_size / (1024 * 1024), 2) if dst_mp4_v6.exists() else 0,
        "fps": 30,
        "totalFrames": 1035,
        "durationSec": 34.5,
        "beatCount": 7,
        "voice": "en-IN-PrabhatNeural",
    }
    video_v4 = {
        "id": "v4",
        "label": "V4 // HyperFrames 30fps (Beat Big Wealth Firms)",
        "title": "Beat Big Wealth Firms Solo (V4 HyperFrames 30fps)",
        "src": "assets/wylth-beat-big-firms.mp4",
        "poster": "assets/poster-hf.jpg" if (ASSETS_DIR / "poster-hf.jpg").exists() else "assets/poster.jpg",
        "docId": "outputs/reel-beat-big-firms.md",
        "sizeMb": round(dst_mp4_v4.stat().st_size / (1024 * 1024), 2) if dst_mp4_v4.exists() else 0,
        "fps": 30,
        "totalFrames": 1181,
        "durationSec": 39.37,
        "beatCount": 8,
        "voice": "en-IN-PrabhatNeural",
    }
    video_v1 = {
        "id": "v1",
        "label": "V1 // Apple Studio OS (5 Messy Tools → 1 AI)",
        "title": "Wylth MFD Practice OS Reel (V1 Apple Studio OS)",
        "src": "assets/wylth-reel.mp4",
        "poster": "assets/poster.jpg",
        "docId": "outputs/reel-final.md",
        "sizeMb": round(dst_mp4.stat().st_size / (1024 * 1024), 2) if dst_mp4.exists() else 0,
        **timeline_meta,
    }
    video_v3 = {
        "id": "v3",
        "label": "V3 // Spatial-Glass 3D (Churn & AUM Trap)",
        "title": "Wylth Silent Churn & AUM Fee Reel (V3 Spatial Glass)",
        "src": "assets/wylth-reel-3d.mp4",
        "poster": "assets/poster-3d.jpg" if (ASSETS_DIR / "poster-3d.jpg").exists() else "assets/poster.jpg",
        "docId": "outputs/reel-churn-aum-v3.md",
        "sizeMb": round(dst_mp4_v3.stat().st_size / (1024 * 1024), 2) if dst_mp4_v3.exists() else 0,
        **timeline_v3_meta,
    }
    videos_list = [v for v in (video_v7, video_v5, video_v6, video_v4, video_v1, video_v3) if v["sizeMb"] > 0]
    four_cs[3]["metric"] = f"{len(videos_list)} Flagship Reels + {counts_by_cluster['outputs']} Deliverables"

    payload = {
        "brand": "Wylth (by A3 Tech) — Second Brain & AI OS",
        "clusters": CLUSTER_META,
        "counts": counts_by_cluster,
        "fourCs": four_cs,
        "video": videos_list[0] if videos_list else video_v4,
        "videos": videos_list,
        "nodes": nodes,
        "links": edges,
    }

    out_json = SITE_DIR / "brain-data.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Built {out_json}: {len(nodes)} nodes, {len(edges)} links, video={payload['video'].get('sizeMb')} MB")


if __name__ == "__main__":
    main()
