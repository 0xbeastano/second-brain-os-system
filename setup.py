"""
Interactive Environment Configurator (`setup.py`) for Wylth AI Second Brain & Video OS.

Usage:
  python setup.py          # Run full dependency check + interactive wizard
  python setup.py --check  # Non-destructive dependency & config check only
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AGENTS_PATH = ROOT / "AGENTS.md"
CLAUDE_PATH = ROOT / "CLAUDE.md"
CONFIG_PATH = ROOT / "brain.config.json"
EXAMPLE_CONFIG_PATH = ROOT / "brain.config.example.json"
ENV_PATH = ROOT / ".env"

CONFIG_BLOCK_START = "<!-- ACTIVE_RUNTIME_CONFIG_START -->"
CONFIG_BLOCK_END = "<!-- ACTIVE_RUNTIME_CONFIG_END -->"

REQUIRED_PY_PACKAGES = [
    ("edge_tts", "edge-tts"),
    ("playwright", "playwright"),
    ("PIL", "Pillow"),
    ("whisper", "openai-whisper"),
]


def _cmd_version(cmd: list[str]) -> tuple[bool, str]:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=15)
        first = out.strip().splitlines()[0] if out.strip() else "ok"
        return True, first
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False, "missing"


def check_environment() -> dict:
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    active_py = str(venv_py) if venv_py.exists() else sys.executable

    py_ok = sys.version_info >= (3, 10)
    node_ok, node_ver = _cmd_version(["node", "--version"])
    ff_ok, ff_ver = _cmd_version(["ffmpeg", "-version"])
    hf_cmd = "npx.cmd" if os.name == "nt" else "npx"
    hf_ok, hf_ver = _cmd_version([hf_cmd, "hyperframes", "--version"])

    pkg_status: dict[str, bool] = {}
    for mod_name, pip_name in REQUIRED_PY_PACKAGES:
        if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
            rc = subprocess.run(
                [str(venv_py), "-c", f"import {mod_name}"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            pkg_status[pip_name] = rc == 0
        else:
            pkg_status[pip_name] = importlib.util.find_spec(mod_name) is not None

    return {
        "python": {"ok": py_ok, "detail": sys.version.split()[0], "executable": active_py},
        "venv": {"ok": venv_py.exists(), "path": str(venv_py)},
        "node": {"ok": node_ok, "detail": node_ver},
        "ffmpeg": {"ok": ff_ok, "detail": ff_ver},
        "hyperframes": {"ok": hf_ok, "detail": hf_ver},
        "packages": pkg_status,
        "config_exists": CONFIG_PATH.exists(),
    }


def print_check_report(report: dict) -> bool:
    print("\n=== WYLTH AI OS // ENVIRONMENT CHECK ===")
    print(f"  Python 3.10+   : {'PASS' if report['python']['ok'] else 'FAIL'} ({report['python']['detail']})")
    print(f"  Local .venv    : {'PASS' if report['venv']['ok'] else 'MISSING'} ({report['venv']['path']})")
    print(f"  Node.js        : {'PASS' if report['node']['ok'] else 'FAIL'} ({report['node']['detail']})")
    print(f"  FFmpeg         : {'PASS' if report['ffmpeg']['ok'] else 'FAIL'} ({report['ffmpeg']['detail']})")
    print(f"  HyperFrames CLI: {'PASS' if report['hyperframes']['ok'] else 'MISSING'} ({report['hyperframes']['detail']})")
    for pip_name, ok in report["packages"].items():
        print(f"  Py [{pip_name:<14}]: {'PASS' if ok else 'MISSING'}")
    print(f"  brain.config   : {'PRESENT' if report['config_exists'] else 'NOT YET GENERATED (run `python setup.py`)'}")

    core_ok = (
        report["python"]["ok"]
        and report["node"]["ok"]
        and report["ffmpeg"]["ok"]
        and all(report["packages"].values())
    )
    print(f"\nOverall Runtime Status: {'READY' if core_ok else 'NEEDS DEPENDENCIES'}")
    return core_ok


def offer_auto_install(report: dict) -> None:
    missing_pkgs = [p for p, ok in report["packages"].items() if not ok]
    need_hf = not report["hyperframes"]["ok"]
    need_ff = not report["ffmpeg"]["ok"]

    if not (missing_pkgs or need_hf or need_ff):
        return

    ans = input("\nInstall missing dependencies automatically? [y/N]: ").strip().lower()
    if ans != "y":
        return

    if need_ff and os.name == "nt":
        subprocess.run(["winget", "install", "Gyan.FFmpeg"], check=False)

    if not report["venv"]["ok"]:
        subprocess.run([sys.executable, "-m", "venv", str(ROOT / ".venv")], check=True)

    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    target_py = str(venv_py) if venv_py.exists() else sys.executable
    if missing_pkgs:
        subprocess.run([target_py, "-m", "pip", "install", "-U", *missing_pkgs], check=True)
        if "playwright" in missing_pkgs:
            subprocess.run([target_py, "-m", "playwright", "install", "chromium"], check=False)

    if need_hf:
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        npx_cmd = "npx.cmd" if os.name == "nt" else "npx"
        subprocess.run([npm_cmd, "install", "-g", "hyperframes"], check=False)
        subprocess.run([npx_cmd, "hyperframes", "browser", "ensure"], check=False)


def analyze_custom_references() -> None:
    ref_dir = ROOT / "Style Reference"
    videos = sorted(
        [p for p in ref_dir.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mov"}]
    ) if ref_dir.exists() else []

    if not videos:
        print("  [INFO] No .mp4/.mov files found in `Style Reference/`. Keeping `references/master-style-sheet.md`.")
        return

    out_frames = ROOT / "work" / "ref-frames" / "custom"
    out_frames.mkdir(parents=True, exist_ok=True)
    for vid in videos:
        dest = out_frames / vid.stem
        dest.mkdir(parents=True, exist_ok=True)
        print(f"  Extracting 2fps keyframes for {vid.name} -> {dest.relative_to(ROOT).as_posix()} ...")
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(vid), "-vf", "fps=2,scale=540:-1", str(dest / "frame_%03d.jpg")],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    print("  [DONE] Keyframes extracted into `work/ref-frames/custom/`.")


def write_env_secrets(gemini_key: str, groq_key: str) -> None:
    existing: dict[str, str] = {}
    if ENV_PATH.exists():
        for ln in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if "=" in ln and not ln.strip().startswith("#"):
                k, v = ln.split("=", 1)
                existing[k.strip()] = v.strip()

    if gemini_key:
        existing["GEMINI_API_KEY"] = gemini_key
    if groq_key:
        existing["GROQ_API_KEY"] = groq_key

    if existing:
        lines = [f"{k}={v}" for k, v in existing.items()]
        ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def sync_runtime_block(config: dict) -> None:
    """Update ACTIVE_RUNTIME_CONFIG identically in AGENTS.md and CLAUDE.md."""
    block = (
        f"{CONFIG_BLOCK_START}\n"
        f"## Active Runtime Config (`brain.config.json`)\n\n"
        f"- **Style Mode:** `{config['style_mode']}`\n"
        f"- **Visual Engine:** `{config['visual_engine']}`\n"
        f"- **LLM Provider:** `{config['llm_provider']}`\n"
        f"- **Auto Sync 3D Brain:** `{str(config['auto_sync_brain']).lower()}`\n"
        f"- **Enabled Operations:** `{', '.join(k for k, v in config['active_operations'].items() if v)}`\n"
        f"{CONFIG_BLOCK_END}"
    )

    for path in (AGENTS_PATH, CLAUDE_PATH):
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        pattern = re.compile(
            rf"{re.escape(CONFIG_BLOCK_START)}.*?{re.escape(CONFIG_BLOCK_END)}",
            re.DOTALL,
        )
        if pattern.search(text):
            updated = pattern.sub(block, text)
        else:
            updated = text.rstrip() + "\n\n---\n\n" + block + "\n"
        path.write_text(updated, encoding="utf-8")

    # Guarantee byte-for-byte parity between AGENTS.md and CLAUDE.md
    if AGENTS_PATH.exists():
        shutil.copyfile(AGENTS_PATH, CLAUDE_PATH)


def run_wizard() -> None:
    report = check_environment()
    print_check_report(report)
    offer_auto_install(report)

    print("\n=== STEP 1: SELECT ACTIVE OPERATIONS ===")
    print("  [1] Viral Reel Generator (Topic -> Script -> QA -> 30fps MP4)")
    print("  [2] Email Outreach [Future Plugin]")
    print("  [3] Outbound Calls [Future Plugin]")
    print("  [4] 3D Neural Brain UI")
    ops_raw = input("Enter numbers separated by commas [default: 1,4]: ").strip() or "1,4"
    chosen_ops = {tok.strip() for tok in ops_raw.split(",") if tok.strip()}
    active_operations = {
        "reel_generator": "1" in chosen_ops,
        "email_outreach": "2" in chosen_ops,
        "outbound_calls": "3" in chosen_ops,
        "neural_brain_ui": "4" in chosen_ops,
    }

    print("\n=== STEP 2: STYLE SOURCE ===")
    print("  [1] Pre-trained `viral-reel-scaler` + `references/master-style-sheet.md` (Recommended)")
    print("  [2] Analyze custom reference videos in `Style Reference/`")
    style_choice = input("Choose style mode [1/2, default: 1]: ").strip() or "1"
    if style_choice == "2":
        style_mode = "custom_reference"
        analyze_custom_references()
    else:
        style_mode = "pretrained"

    print("\n=== STEP 3: DEFAULT VISUAL ENGINE ===")
    print("  [1] HyperFrames 30fps GSAP (`hyperframes_30fps`)")
    print("  [2] Remotion + Nano Banana 3D (`remotion_nano_3d`)")
    print("  [3] Hybrid Veo/Flow B-Roll + Motion Overlay (`hybrid_veo_broll`)")
    eng_choice = input("Choose engine [1/2/3, default: 1]: ").strip() or "1"
    engine_map = {
        "1": "hyperframes_30fps",
        "2": "remotion_nano_3d",
        "3": "hybrid_veo_broll",
    }
    visual_engine = engine_map.get(eng_choice, "hyperframes_30fps")

    print("\n=== STEP 4: OPTIONAL LLM API KEYS (Saved strictly to git-ignored .env) ===")
    groq_key = input("GROQ_API_KEY (leave blank to skip): ").strip()
    gemini_key = input("GEMINI_API_KEY (leave blank to skip): ").strip()
    write_env_secrets(gemini_key=gemini_key, groq_key=groq_key)

    if groq_key or os.environ.get("GROQ_API_KEY"):
        llm_provider = "groq"
    elif gemini_key or os.environ.get("GEMINI_API_KEY"):
        llm_provider = "gemini"
    else:
        llm_provider = "offline_grounded"

    config = {
        "active_operations": active_operations,
        "style_mode": style_mode,
        "visual_engine": visual_engine,
        "llm_provider": llm_provider,
        "auto_sync_brain": True,
    }
    CONFIG_PATH.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    sync_runtime_block(config)

    print("\nSetup complete. Run `python start.py` or `/start` to launch your AI OS.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Configure Wylth AI Second Brain & Video OS")
    parser.add_argument("--check", action="store_true", help="Check runtimes/packages without modifying files")
    args = parser.parse_args()

    if args.check:
        report = check_environment()
        ok = print_check_report(report)
        sys.exit(0 if ok else 1)

    run_wizard()


if __name__ == "__main__":
    main()
