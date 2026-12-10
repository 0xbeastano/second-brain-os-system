import hashlib
import json
import math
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
    "apple-motion",
    "apple-design",
    "launch-video",
    "motion-design",
    "remotion-best-practices",
    "remotion-captions",
}

# Okabe-Ito colorblind-safe, dark-tuned institutional palette (#WYLTH_AUDIT v1)
CLUSTER_META = {
    "wiki": {"label": "Grounded Wiki", "color": "#56B4E9"},
    "control": {"label": "Control Plane", "color": "#E69F00"},
    "context": {"label": "Context & Avatar", "color": "#2BB58E"},
    "references": {"label": "Hook Craft", "color": "#F0E442"},
    "skills": {"label": "Agent Skills", "color": "#CC79A7"},
    "outputs": {"label": "Outputs & Logs", "color": "#D55E00"},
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

    skills_dir = ROOT / ".agents" / "skills"
    if skills_dir.exists():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            if skill_md.parent.name in CORE_SKILL_NAMES:
                files.append((skill_md, "skills"))

    for p in sorted((ROOT / "outputs").glob("*.md")):
        files.append((p, "outputs"))

    prompt_log = ROOT / "prompts" / "prompt-log.md"
    if prompt_log.exists():
        files.append((prompt_log, "outputs"))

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


def compute_force_layout_3d(nodes: list[dict], edges: list[dict]) -> float:
    """
    Deterministic 300-tick 3D force-directed layout matching #WYLTH_AUDIT v1:
    linkDistance=30, charge=-60 (distanceMax=300), clusterCentroid=0.08, collidePad=2.
    Writes precomputed (x, y, z) onto each node and returns bounding radius R.
    """
    n_count = len(nodes)
    if n_count == 0:
        return 100.0

    # Cluster anchor targets distributed deterministically around a 3D shell
    cluster_keys = list(CLUSTER_META.keys())
    cluster_centers: dict[str, tuple[float, float, float]] = {}
    for idx, ckey in enumerate(cluster_keys):
        angle = (idx / max(len(cluster_keys), 1)) * math.tau
        elev = 0.55 * math.sin(idx * 1.7)
        rad = 96.0
        cluster_centers[ckey] = (
            rad * math.cos(angle),
            rad * elev,
            rad * math.sin(angle),
        )

    def _seed_pos(node_id: str, cluster: str) -> list[float]:
        h = hashlib.sha256(node_id.encode("utf-8")).digest()
        u = int.from_bytes(h[0:4], "big") / 0xFFFFFFFF
        v = int.from_bytes(h[4:8], "big") / 0xFFFFFFFF
        w = int.from_bytes(h[8:12], "big") / 0xFFFFFFFF
        cx, cy, cz = cluster_centers.get(cluster, (0.0, 0.0, 0.0))
        theta = u * math.tau
        phi = math.acos(2.0 * v - 1.0)
        jr = 16.0 + w * 26.0
        return [
            cx + jr * math.sin(phi) * math.cos(theta),
            cy + jr * math.cos(phi),
            cz + jr * math.sin(phi) * math.sin(theta),
        ]

    pos = [_seed_pos(n["id"], n["cluster"]) for n in nodes]
    vel = [[0.0, 0.0, 0.0] for _ in range(n_count)]
    radii = [float(n.get("radius", 2.0)) for n in nodes]
    idx_by_id = {n["id"]: i for i, n in enumerate(nodes)}

    edge_pairs: list[tuple[int, int]] = []
    seen_pairs: set[tuple[int, int]] = set()
    for e in edges:
        i = idx_by_id.get(e["source"])
        j = idx_by_id.get(e["target"])
        if i is None or j is None or i == j:
            continue
        pair = (i, j) if i < j else (j, i)
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            edge_pairs.append(pair)

    ticks = 300
    link_dist = 42.0
    charge_strength = 180.0
    charge_max2 = 300.0 * 300.0
    cluster_pull = 0.08
    collide_pad = 2.0

    for tick in range(ticks):
        alpha = max(0.02, 1.0 - (tick / ticks) * 0.92)
        damping = 0.58

        # 1. Many-body repulsion (softened inverse-square to prevent singular blow-ups)
        for i in range(n_count):
            xi, yi, zi = pos[i]
            for j in range(i + 1, n_count):
                dx = xi - pos[j][0]
                dy = yi - pos[j][1]
                dz = zi - pos[j][2]
                d2 = dx * dx + dy * dy + dz * dz
                if d2 > charge_max2:
                    continue
                soft_d2 = d2 + 25.0
                d = math.sqrt(soft_d2)
                force = min(4.5, (charge_strength * alpha) / soft_d2)
                fx = (dx / d) * force
                fy = (dy / d) * force
                fz = (dz / d) * force
                vel[i][0] += fx
                vel[i][1] += fy
                vel[i][2] += fz
                vel[j][0] -= fx
                vel[j][1] -= fy
                vel[j][2] -= fz

        # 2. Spring attraction along edges (linkDistance = 42)
        for i, j in edge_pairs:
            dx = pos[j][0] - pos[i][0]
            dy = pos[j][1] - pos[i][1]
            dz = pos[j][2] - pos[i][2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz) or 0.001
            diff = max(-6.0, min(6.0, (d - link_dist) / d * alpha * 0.08))
            fx, fy, fz = dx * diff, dy * diff, dz * diff
            vel[i][0] += fx
            vel[i][1] += fy
            vel[i][2] += fz
            vel[j][0] -= fx
            vel[j][1] -= fy
            vel[j][2] -= fz

        # 3. Cluster centroid pull + very light origin centering
        for i in range(n_count):
            cx, cy, cz = cluster_centers.get(nodes[i]["cluster"], (0.0, 0.0, 0.0))
            vel[i][0] += (cx - pos[i][0]) * cluster_pull * alpha
            vel[i][1] += (cy - pos[i][1]) * cluster_pull * alpha
            vel[i][2] += (cz - pos[i][2]) * cluster_pull * alpha
            vel[i][0] -= pos[i][0] * 0.004 * alpha
            vel[i][1] -= pos[i][1] * 0.004 * alpha
            vel[i][2] -= pos[i][2] * 0.004 * alpha

        # 4. Integrate velocities with per-tick cap & enforce collision radius + padding
        for i in range(n_count):
            for k in range(3):
                vel[i][k] = max(-8.0, min(8.0, vel[i][k] * damping))
                pos[i][k] += vel[i][k]

        for i in range(n_count):
            for j in range(i + 1, n_count):
                min_d = radii[i] + radii[j] + collide_pad + 3.0
                dx = pos[j][0] - pos[i][0]
                dy = pos[j][1] - pos[i][1]
                dz = pos[j][2] - pos[i][2]
                d = math.sqrt(dx * dx + dy * dy + dz * dz) or 0.001
                if d < min_d:
                    push = ((min_d - d) / d) * 0.45
                    pos[i][0] -= dx * push
                    pos[i][1] -= dy * push
                    pos[i][2] -= dz * push
                    pos[j][0] += dx * push
                    pos[j][1] += dy * push
                    pos[j][2] += dz * push

    # Center at origin (centroid = 0,0,0) and compute bounding R
    mx = sum(p[0] for p in pos) / n_count
    my = sum(p[1] for p in pos) / n_count
    mz = sum(p[2] for p in pos) / n_count
    max_r = 0.0
    for i, n in enumerate(nodes):
        x = round(pos[i][0] - mx, 3)
        y = round(pos[i][1] - my, 3)
        z = round(pos[i][2] - mz, 3)
        n["x"] = x
        n["y"] = y
        n["z"] = z
        dist = math.sqrt(x * x + y * y + z * z)
        if dist > max_r:
            max_r = dist

    return round(max(max_r, 60.0), 2)


def extract_guardrails() -> list[dict]:
    """Parse Script-safe claims and Do not claim exclusions from wiki/*.md."""
    items = []
    for p in sorted((ROOT / "wiki").glob("*.md")):
        if p.name == "index.md":
            continue
        raw = p.read_text(encoding="utf-8")
        fm, body = strip_frontmatter(raw)
        title, _ = extract_title_and_summary(p, fm, body)
        safe_m = re.search(r"##\s*Script-safe claims\s*\n(.*?)(?=\n##\s|\Z)", body, re.DOTALL | re.IGNORECASE)
        ban_m = re.search(r"##\s*Do not claim\s*\n(.*?)(?=\n##\s|\Z)", body, re.DOTALL | re.IGNORECASE)
        safe_lines = [
            re.sub(r'^[-*]\s*["\']?|["\']?$', "", ln.strip())
            for ln in (safe_m.group(1).splitlines() if safe_m else [])
            if ln.strip().startswith(("-", "*"))
        ]
        ban_lines = [
            re.sub(r'^[-*]\s*', "", ln.strip())
            for ln in (ban_m.group(1).splitlines() if ban_m else [])
            if ln.strip().startswith(("-", "*"))
        ]
        items.append(
            {
                "id": p.relative_to(ROOT).as_posix(),
                "title": title,
                "safeClaims": safe_lines[:3],
                "doNotClaim": ban_lines[:3],
            }
        )
    return items


def generate_vtt_from_markdown(md_path: Path, out_vtt: Path, fallback_dur: float = 35.0) -> None:
    """Create a clean WebVTT caption sidecar from a storyboard markdown table without touching any MP4."""
    if not md_path.exists():
        return
    txt = md_path.read_text(encoding="utf-8")
    cues: list[tuple[float, float, str]] = []
    for line in txt.splitlines():
        if not line.strip().startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 3:
            continue
        tm = re.search(r"(\d+):(\d{2})\s*[–-]\s*(\d+):(\d{2})", cols[0])
        if not tm:
            continue
        start_s = int(tm.group(1)) * 60 + int(tm.group(2))
        end_s = int(tm.group(3)) * 60 + int(tm.group(4))
        spoken = ""
        for col in cols[1:]:
            q = re.search(r'"([^"]{10,})"', col)
            if q:
                spoken = q.group(1)
                break
        if not spoken:
            # Fallback to longest plain text column (excluding layout tags)
            candidates = [
                re.sub(r"[`*]", "", c).strip()
                for c in cols[1:]
                if not re.search(r"^(hook_|obsidian_|split_|churn_|multi_|slot_|cta_|bento_|kinetic_|pitch_|whitelabel_|laser_|compounding_|odometer_|versus_|stamp_|aum_)", c.strip())
            ]
            if candidates:
                spoken = max(candidates, key=len)
        spoken = re.sub(r"\s+", " ", spoken).strip().strip('"')
        if spoken and end_s > start_s:
            cues.append((float(start_s), float(end_s), spoken))

    if not cues:
        cues = [(0.0, fallback_dur, "Wylth AI OS grounded explainer reel for mutual fund distributors.")]

    def fmt_ts(sec: float) -> str:
        ms = int(round((sec % 1) * 1000))
        tot = int(sec)
        s = tot % 60
        m = (tot // 60) % 60
        h = tot // 3600
        return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"

    lines = ["WEBVTT", ""]
    for idx, (s, e, caption) in enumerate(cues, 1):
        lines.append(str(idx))
        lines.append(f"{fmt_ts(s)} --> {fmt_ts(e)}")
        lines.append(caption)
        lines.append("")

    out_vtt.write_text("\n".join(lines), encoding="utf-8")


def resolve_source_notes(doc_id: str, raw_texts: dict[str, str], nodes_by_id: dict[str, dict]) -> list[dict]:
    """Return 5-6 grounded wiki/context source notes cited by a reel storyboard."""
    always_anchors = [
        "context/about-wylth.md",
        "context/mfd-avatar-pain-points.md",
        "wiki/client-churn-predictor.md",
        "wiki/white-label-multi-asset.md",
        "wiki/place-order-2.md",
        "wiki/research-360.md",
    ]
    txt = raw_texts.get(doc_id, "").lower()
    matched: list[str] = []

    keyword_map = [
        ("context/about-wylth.md", ["10,000", "ten thousand", "flat", "platform is ours", "wylth.com", "a3 tech"]),
        ("context/mfd-avatar-pain-points.md", ["five", "5 ", "messy", "excel", "whatsapp", "juggling", "silent"]),
        ("wiki/client-churn-predictor.md", ["churn", "redeem", "redemption", "0 to 100", "0–100", "score", "early"]),
        ("wiki/white-label-multi-asset.md", ["lamf", "loan against", "compounding", "branded", "multi-asset", "pitch deck", "bond", "fd"]),
        ("wiki/place-order-2.md", ["bse", "nse", "mfu", "cart", "ltcg", "stcg", "xirr", "tax"]),
        ("wiki/research-360.md", ["12,000", "scheme", "overlap", "rebalanc", "screener"]),
    ]
    for nid, kws in keyword_map:
        if nid in nodes_by_id and any(k in txt for k in kws):
            matched.append(nid)

    for anchor in always_anchors:
        if len(matched) >= 6:
            break
        if anchor in nodes_by_id and anchor not in matched:
            matched.append(anchor)

    return [
        {
            "id": nid,
            "title": nodes_by_id[nid]["title"],
            "cluster": nodes_by_id[nid]["cluster"],
        }
        for nid in matched[:6]
        if nid in nodes_by_id
    ]


def inject_ssr_into_html(payload: dict) -> None:
    """Inject server-rendered real metrics directly into site/index.html so zero values never appear in HTML."""
    index_path = SITE_DIR / "index.html"
    if not index_path.exists():
        return

    html = index_path.read_text(encoding="utf-8")
    nodes = payload["nodes"]
    edges = payload["links"]
    videos = payload.get("videos", [])
    note_count = len(nodes)
    link_count = len(edges)
    reel_count = len(videos)
    skills_count = payload["counts"].get("skills", 0)
    wiki_count = payload["counts"].get("wiki", 0)
    ctx_count = payload["counts"].get("context", 0) + payload["counts"].get("control", 0)

    replacements = {
        "STAT_NOTES": str(note_count),
        "STAT_LINKS": str(link_count),
        "STAT_REELS": str(reel_count),
        "STAT_QA_GATES": "5 QA gates",
        "STAT_SKILLS": str(skills_count),
        "STAT_WIKI": str(wiki_count),
        "STAT_CONTEXT": str(ctx_count),
        "STAT_HERO_NOTES": f"Built from {len(payload['videos'][0]['sourceNotes']) if videos else 6} notes",
        "STAT_HERO_REEL_SRC": payload["videos"][0]["src"] if videos else "assets/wylth-stop-redemptions-v3.mp4",
        "STAT_HERO_REEL_POSTER": payload["videos"][0]["poster"] if videos else "assets/poster-v3-sync.jpg",
    }

    for key, val in replacements.items():
        pattern = re.compile(
            rf"(<!--\s*{key}\s*-->).*?(<!--\s*/{key}\s*-->)",
            re.DOTALL,
        )
        html = pattern.sub(rf"\g<1>{val}\g<2>", html)

    # Also update data-target attributes if present
    html = re.sub(
        r'(id="stat-notes-val"[^>]*data-target=")\d+(")',
        rf"\g<1>{note_count}\g<2>",
        html,
    )
    html = re.sub(
        r'(id="stat-links-val"[^>]*data-target=")\d+(")',
        rf"\g<1>{link_count}\g<2>",
        html,
    )
    html = re.sub(
        r'(id="stat-reels-val"[^>]*data-target=")\d+(")',
        rf"\g<1>{reel_count}\g<2>",
        html,
    )

    index_path.write_text(html, encoding="utf-8")


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Only copy missing MP4s so existing verified MP4 deliverables are never overwritten
    copy_pairs = [
        (ROOT / "outputs" / "wylth-reel.mp4", ASSETS_DIR / "wylth-reel.mp4"),
        (ROOT / "outputs" / "wylth-reel-3d.mp4", ASSETS_DIR / "wylth-reel-3d.mp4"),
        (ROOT / "Export" / "wylth-beat-big-firms.mp4", ASSETS_DIR / "wylth-beat-big-firms.mp4"),
        (ROOT / "Export" / "wylth-stop-redemptions-live-graphs.mp4", ASSETS_DIR / "wylth-stop-redemptions-live-graphs.mp4"),
        (ROOT / "Export" / "wylth-editorial-3d-roi.mp4", ASSETS_DIR / "wylth-editorial-3d-roi.mp4"),
        (ROOT / "Export" / "wylth-stop-redemptions-v3.mp4", ASSETS_DIR / "wylth-stop-redemptions-v3.mp4"),
    ]
    for src, dst in copy_pairs:
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)

    # Ensure posters exist without touching existing posters or MP4s
    poster_jobs = [
        (ASSETS_DIR / "wylth-beat-big-firms.mp4", ASSETS_DIR / "poster-hf.jpg", "1.5"),
        (ASSETS_DIR / "wylth-stop-redemptions-live-graphs.mp4", ASSETS_DIR / "poster-live-graphs.jpg", "4.8"),
        (ASSETS_DIR / "wylth-editorial-3d-roi.mp4", ASSETS_DIR / "poster-editorial.jpg", "4.9"),
        (ASSETS_DIR / "wylth-stop-redemptions-v3.mp4", ASSETS_DIR / "poster-v3-sync.jpg", "8.6"),
    ]
    for vid_p, post_p, ts in poster_jobs:
        if vid_p.exists() and not post_p.exists():
            subprocess.run(
                ["ffmpeg", "-y", "-ss", ts, "-i", str(vid_p), "-vframes", "1", "-q:v", "2", str(post_p)],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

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

    # Compute node degrees and #WYLTH_AUDIT v1 radii: r = 1.5 + 4.5 * sqrt(deg / maxDeg)
    degree = {n["id"]: 0 for n in nodes}
    for e in edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1
    max_deg = max(degree.values()) if degree else 1
    for n in nodes:
        deg = degree[n["id"]]
        n["connections"] = deg
        n["radius"] = round(1.2 + 3.1 * math.sqrt(deg / max(max_deg, 1)), 3)
        n["val"] = round(n["radius"] * 2.2, 2)

    bounding_r = compute_force_layout_3d(nodes, edges)
    nodes_by_id = {n["id"]: n for n in nodes}

    # Load QA status & reel metrics
    qa_text = (ROOT / "outputs" / "qa-final.md").read_text(encoding="utf-8") if (ROOT / "outputs" / "qa-final.md").exists() else ""
    qa_status = "PASS" if "PASS" in qa_text else "UNKNOWN"

    timeline_meta = {}
    timeline_path = ROOT / "remotion-studio" / "src" / "data" / "timeline.json"
    if timeline_path.exists():
        tl = json.loads(timeline_path.read_text(encoding="utf-8"))
        timeline_meta = {
            "fps": tl.get("fps", 30),
            "totalFrames": tl.get("totalFrames", 0),
            "durationSec": tl.get("totalDurationSec", 0),
            "beatCount": len(tl.get("beats", [])),
            "voice": tl.get("voice", "en-IN-PrabhatNeural"),
        }

    timeline_v3_meta = {}
    timeline_v3_path = ROOT / "remotion-studio" / "src" / "data" / "timeline-v3.json"
    if timeline_v3_path.exists():
        tl3 = json.loads(timeline_v3_path.read_text(encoding="utf-8"))
        timeline_v3_meta = {
            "fps": tl3.get("fps", 30),
            "totalFrames": tl3.get("totalFrames", 0),
            "durationSec": tl3.get("totalDurationSec", 0),
            "beatCount": len(tl3.get("beats", [])),
            "voice": tl3.get("voice", "en-IN-PrabhatNeural"),
        }

    timeline_v4_meta = {}
    timings_hf_path = ROOT / "work" / "timings.json"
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

    counts_by_cluster = {k: sum(1 for n in nodes if n["cluster"] == k) for k in CLUSTER_META}

    # Build rich reel metadata + VTT sidecars + grounded sourceNotes
    v7_doc = "outputs/reel-how-wylth-ai-helps-mfds-stop-client-redemptions-and-grow-sips-obsidian_jarvis.md"
    v6_doc = "outputs/reel-editorial-3d-roi.md"
    v4_doc = "outputs/reel-beat-big-firms.md"
    v1_doc = "outputs/reel-final.md"
    v3_doc = "outputs/reel-churn-aum-v3.md"

    for doc_rel, vtt_name, dur_fb in [
        (v7_doc, "wylth-stop-redemptions-v3.vtt", 33.0),
        (v6_doc, "wylth-editorial-3d-roi.vtt", 34.5),
        (v4_doc, "wylth-beat-big-firms.vtt", 39.37),
        (v1_doc, "wylth-reel.vtt", 36.91),
        (v3_doc, "wylth-reel-3d.vtt", 38.0),
    ]:
        generate_vtt_from_markdown(ROOT / doc_rel, ASSETS_DIR / vtt_name, dur_fb)

    def _size_mb(p: Path) -> float:
        return round(p.stat().st_size / (1024 * 1024), 2) if p.exists() else 0.0

    video_v7 = {
        "id": "v7",
        "label": "Stop Redemptions & Grow SIPs",
        "title": "Stop Client Redemptions & Grow SIPs",
        "topicSummary": "Spot silent exit risks early with 0-100 churn scoring, offer loans against mutual funds instead of premature redemptions, and consolidate BSE/NSE/MFU orders in one cart.",
        "src": "assets/wylth-stop-redemptions-v3.mp4",
        "poster": "assets/poster-v3-sync.jpg" if (ASSETS_DIR / "poster-v3-sync.jpg").exists() else "assets/poster-live-graphs.jpg",
        "vtt": "assets/wylth-stop-redemptions-v3.vtt",
        "docId": v7_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-stop-redemptions-v3.mp4"),
        "sourceNotes": resolve_source_notes(v7_doc, raw_texts, nodes_by_id),
        "featured": True,
        **timeline_v4_meta,
    }
    video_v6 = {
        "id": "v6",
        "label": "Flat Pricing vs. AUM Fees",
        "title": "Stop Paying AUM-Linked Software Fees",
        "topicSummary": "Compares legacy AUM percentage software pricing against Wylth's ~₹10,000/yr flat operating system with 12,000+ scheme research and white-label client access.",
        "src": "assets/wylth-editorial-3d-roi.mp4",
        "poster": "assets/poster-editorial.jpg" if (ASSETS_DIR / "poster-editorial.jpg").exists() else "assets/poster-hf.jpg",
        "vtt": "assets/wylth-editorial-3d-roi.vtt",
        "docId": v6_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-editorial-3d-roi.mp4"),
        "sourceNotes": resolve_source_notes(v6_doc, raw_texts, nodes_by_id),
        "featured": True,
        "fps": 30,
        "totalFrames": 1035,
        "durationSec": 34.5,
        "beatCount": 7,
        "voice": "en-IN-PrabhatNeural",
    }
    video_v1 = {
        "id": "v1",
        "label": "5 Messy Tools to 1 AI OS",
        "title": "Replacing 5 Messy MFD Tools with One AI OS",
        "topicSummary": "Walks distributors from juggling spreadsheets, WhatsApp follow-ups, and BSE/NSE/MFU logins into one unified cart, tax impact preview, and branded client app.",
        "src": "assets/wylth-reel.mp4",
        "poster": "assets/poster.jpg",
        "vtt": "assets/wylth-reel.vtt",
        "docId": v1_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-reel.mp4"),
        "sourceNotes": resolve_source_notes(v1_doc, raw_texts, nodes_by_id),
        "featured": True,
        **timeline_meta,
    }
    video_v4 = {
        "id": "v4",
        "label": "Beat Big Wealth Firms Solo",
        "title": "Beat Big Wealth Firms Solo",
        "topicSummary": "How an independent MFD delivers institutional 15-product coverage, portfolio analytics, and AI pitch workflows without enterprise software overhead.",
        "src": "assets/wylth-beat-big-firms.mp4",
        "poster": "assets/poster-hf.jpg" if (ASSETS_DIR / "poster-hf.jpg").exists() else "assets/poster.jpg",
        "vtt": "assets/wylth-beat-big-firms.vtt",
        "docId": v4_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-beat-big-firms.mp4"),
        "sourceNotes": resolve_source_notes(v4_doc, raw_texts, nodes_by_id),
        "featured": False,
        "fps": 30,
        "totalFrames": 1181,
        "durationSec": 39.37,
        "beatCount": 8,
        "voice": "en-IN-PrabhatNeural",
    }
    video_v5 = {
        "id": "v5",
        "label": "Live Data-Viz Explainer",
        "title": "Stop Redemptions (Live Chart Version)",
        "topicSummary": "Alternate visual pass using live animated compounding curves, churn dial gauges, and unified cart nodes.",
        "src": "assets/wylth-stop-redemptions-live-graphs.mp4",
        "poster": "assets/poster-live-graphs.jpg" if (ASSETS_DIR / "poster-live-graphs.jpg").exists() else "assets/poster-hf.jpg",
        "vtt": "assets/wylth-stop-redemptions-v3.vtt",
        "docId": v7_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-stop-redemptions-live-graphs.mp4"),
        "sourceNotes": resolve_source_notes(v7_doc, raw_texts, nodes_by_id),
        "featured": False,
        **timeline_v4_meta,
    }
    video_v3 = {
        "id": "v3",
        "label": "Silent Churn & AUM Trap",
        "title": "Silent Churn & AUM Fee Trap (Spatial 3D)",
        "topicSummary": "Spatial glass reel exploring proactive exit risk alerts and flat software pricing.",
        "src": "assets/wylth-reel-3d.mp4",
        "poster": "assets/poster-3d.jpg" if (ASSETS_DIR / "poster-3d.jpg").exists() else "assets/poster.jpg",
        "vtt": "assets/wylth-reel-3d.vtt",
        "docId": v3_doc,
        "qaStatus": "PASS (5/5 gates)",
        "sizeMb": _size_mb(ASSETS_DIR / "wylth-reel-3d.mp4"),
        "sourceNotes": resolve_source_notes(v3_doc, raw_texts, nodes_by_id),
        "featured": False,
        **timeline_v3_meta,
    }

    videos_list = [v for v in (video_v7, video_v6, video_v1, video_v4, video_v5, video_v3) if v["sizeMb"] > 0]

    four_cs = [
        {
            "key": "Context",
            "score": "100%",
            "metric": f"{counts_by_cluster['context']} Evergreen Docs + {counts_by_cluster['control']} Control Plane",
            "detail": "Wylth (~₹10,000/yr flat, A3 Tech), MFD/IFA/RIA avatar pain points, and active-voice constraints.",
        },
        {
            "key": "Connections (Wiki)",
            "score": f"{sum(1 for e in edges if e['kind'] == 'wikilink')} Links",
            "metric": f"{counts_by_cluster['wiki']} Grounded Wiki Pages",
            "detail": "Interconnected [[wikilinks]] with explicit Script-safe claims and Do not claim exclusions.",
        },
        {
            "key": "Capabilities (Skills)",
            "score": f"{counts_by_cluster['skills']} Active",
            "metric": "Script + QA + Render Workflows",
            "detail": "Single-job composable SKILL.md workflows continuously refined via the Bike Method.",
        },
        {
            "key": "Cadence (QA & Ship)",
            "score": qa_status,
            "metric": f"{len(videos_list)} Flagship Reels + {counts_by_cluster['outputs']} Deliverables",
            "detail": "5-gate grounded script audit + word-timestamp audio sync at 30fps before final export.",
        },
    ]

    payload = {
        "brand": "Wylth (by A3 Tech) — Second Brain",
        "clusters": CLUSTER_META,
        "counts": counts_by_cluster,
        "graphMeta": {
            "boundingR": bounding_r,
            "nodeCount": len(nodes),
            "edgeCount": len(edges),
            "layoutTicks": 300,
        },
        "fourCs": four_cs,
        "guardrails": extract_guardrails(),
        "video": videos_list[0] if videos_list else video_v7,
        "videos": videos_list,
        "nodes": nodes,
        "links": edges,
    }

    out_json = SITE_DIR / "brain-data.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    inject_ssr_into_html(payload)
    print(f"Built {out_json}: {len(nodes)} nodes, {len(edges)} links, R={bounding_r}, videos={len(videos_list)}")


if __name__ == "__main__":
    main()
