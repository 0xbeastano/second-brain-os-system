"""
Single-command fast HyperFrames Reel pipeline orchestrator:
  generate_hyperframes_timings.py -> build_hyperframes_reel.py ->
  hyperframes lint -> hyperframes snapshot (--no-browser-gpu) ->
  hyperframes render (--quality delivery --no-browser-gpu) -> ffprobe verify.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


def run_timed(label: str, cmd: list[str], cwd: Path) -> float:
    t0 = time.perf_counter()
    print(f"\n=== [{label}] {' '.join(cmd)} ===", flush=True)
    subprocess.run(cmd, cwd=str(cwd), check=True)
    dt = time.perf_counter() - t0
    print(f"[{label}] completed in {dt:.2f}s", flush=True)
    return dt


def main() -> None:
    parser = argparse.ArgumentParser(description="Fast single-command HyperFrames Reel pipeline")
    parser.add_argument("--script", required=True, help="Path to Markdown storyboard (e.g. outputs/reel-beat-big-firms.md)")
    parser.add_argument("--out", required=True, help="Output MP4 path (e.g. Export/wylth-beat-big-firms.mp4)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--rate", default="+34%", help="Edge-TTS speaking rate (default: +34%%)")
    parser.add_argument("--template", default="", help="Optional template ID forwarded to timings generator")
    parser.add_argument("--angle", default="", help="Optional script angle forwarded to timings generator")
    parser.add_argument("--workers", default="auto", help="Render worker count or 'auto'")
    parser.add_argument("--skip-snapshot", action="store_true", help="Skip diagnostic snapshot capture")
    args = parser.parse_args()

    root = Path.cwd()
    reel_dir = root / "work" / "reel"
    out_mp4 = (root / args.out).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    py = sys.executable

    timings: dict[str, float] = {}
    t_total_start = time.perf_counter()

    timings_cmd = [
        py,
        str(root / "scripts" / "generate_hyperframes_timings.py"),
        "--script",
        args.script,
        "--fps",
        str(args.fps),
        "--rate",
        args.rate,
    ]
    if args.template.strip():
        timings_cmd.extend(["--template", args.template.strip()])
    if args.angle.strip():
        timings_cmd.extend(["--angle", args.angle.strip()])
    timings["1_timings"] = run_timed(
        "1/5 Timings & Parallel TTS",
        timings_cmd,
        root,
    )

    timings["2_build"] = run_timed(
        "2/5 Build HyperFrames Composition",
        [py, str(root / "scripts" / "build_hyperframes_reel.py")],
        root,
    )

    timings["3_lint"] = run_timed(
        "3/5 HyperFrames Lint",
        ["npx.cmd", "hyperframes", "lint"],
        reel_dir,
    )

    if not args.skip_snapshot:
        timings["4_snapshot"] = run_timed(
            "4/5 Snapshot Contact Sheet (--no-browser-gpu)",
            ["npx.cmd", "hyperframes", "snapshot", "--no-browser-gpu", "--frames", "8"],
            reel_dir,
        )

    timings["5_render"] = run_timed(
        "5/5 Delivery Render (--no-browser-gpu)",
        [
            "npx.cmd",
            "hyperframes",
            "render",
            "--quality",
            "delivery",
            "--fps",
            str(args.fps),
            "--workers",
            str(args.workers),
            "--no-browser-gpu",
            "-o",
            str(out_mp4),
        ],
        reel_dir,
    )

    # Verify rendered MP4 via ffprobe
    t_probe = time.perf_counter()
    probe_raw = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of",
            "json",
            str(out_mp4),
        ],
        text=True,
    )
    timings["6_verify"] = round(time.perf_counter() - t_probe, 2)
    probe = json.loads(probe_raw)

    total_sec = time.perf_counter() - t_total_start
    print("\n================ PIPELINE BENCHMARK SUMMARY ================", flush=True)
    for k, v in timings.items():
        print(f"  {k:<18}: {v:6.2f}s", flush=True)
    print(f"  {'TOTAL WALL TIME':<18}: {total_sec:6.2f}s ({total_sec / 60:.2f} min)", flush=True)
    print("  Output Video      :", out_mp4, flush=True)
    print("  ffprobe Media     :", json.dumps(probe, indent=2), flush=True)


if __name__ == "__main__":
    main()
