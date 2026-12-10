"""
Interactive AI OS Operation Launcher (`start.py`).

Usage:
  python start.py
  python start.py --topic "<topic>" --angle 2 --template 2
  python start.py --dry-run --topic "<topic>" --angle 3 --template 3
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import subprocess
import sys
import webbrowser
from pathlib import Path

from modules import MailAgent, ReelEngine, VoiceAgent, load_brain_config, load_env_file
from modules.reel_engine import EDITING_TEMPLATES, SCRIPT_ANGLES

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "brain.config.json"
EXAMPLE_CONFIG_PATH = ROOT / "brain.config.example.json"


def resolve_config(dry_run: bool) -> dict:
    if CONFIG_PATH.exists():
        return load_brain_config(CONFIG_PATH)
    if EXAMPLE_CONFIG_PATH.exists():
        mode_note = "for --dry-run preview" if dry_run else "with default AI OS settings"
        print(
            f"[INFO] `brain.config.json` not found; using `brain.config.example.json` {mode_note}. "
            "Run `python setup.py` anytime to customize."
        )
        return json.loads(EXAMPLE_CONFIG_PATH.read_text(encoding="utf-8"))
    print("Missing `brain.config.json`. Run `python setup.py` first to configure your AI OS.")
    sys.exit(1)


def launch_neural_brain_server(dry_run: bool) -> None:
    if dry_run:
        print("[DRY-RUN] Would sync `site/brain-data.json` and serve `site/` on http://localhost:8080")
        return

    print("\nCompiling `site/brain-data.json`...")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_brain_site.py")], cwd=str(ROOT), check=True)

    site_dir = ROOT / "site"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site_dir))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 8080), handler)
    url = "http://localhost:8080"
    print(f"Serving 3D Neural Second Brain at {url} (Ctrl+C to stop)...")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


def print_menu(config: dict, mail: MailAgent, voice: VoiceAgent) -> None:
    ops = config.get("active_operations", {})
    reel_badge = "ACTIVE" if ops.get("reel_generator", True) else "DISABLED"
    mail_badge = "ACTIVE" if ops.get("email_outreach") and mail.is_configured() else "PLUGIN READY"
    voice_badge = "ACTIVE" if ops.get("outbound_calls") and voice.is_configured() else "PLUGIN READY"
    brain_badge = "ACTIVE" if ops.get("neural_brain_ui", True) else "READY"

    print("\n================ WYLTH AI OS LAUNCHER ================")
    print(f"  Style Mode    : {config.get('style_mode', 'pretrained')}")
    print(f"  Default Engine: {config.get('visual_engine', 'hyperframes_30fps')}")
    print(f"  LLM Provider  : {config.get('llm_provider', 'offline_grounded')}")
    print("------------------------------------------------------")
    print(f"  [1] Viral Reel Generator      [{reel_badge}]")
    print(f"  [2] Email Outreach            [{mail_badge}]")
    print(f"  [3] Outbound Calls            [{voice_badge}]")
    print(f"  [4] Launch 3D Neural Brain    [{brain_badge}]")
    print("  [q] Exit")


def prompt_reel_inputs() -> tuple[str, str, str]:
    topic = input("\nEnter the Reel topic or product angle: ").strip()
    if not topic:
        print("Topic is required.")
        sys.exit(1)

    print("\nChoose dynamic script archetype:")
    for _, meta in SCRIPT_ANGLES.items():
        print(f"  [{meta['choice']}] {meta['label']} — {meta['desc']}")
    angle_choice = input("Select script archetype [1-5, default: 5]: ").strip() or "5"

    print("\nChoose the video editing template for this reel:")
    for _, meta in EDITING_TEMPLATES.items():
        print(f"  [{meta['choice']}] {meta['short']} — {meta['desc']}")
    template_choice = input("Select editing template [1-7, default: 6]: ").strip() or "6"
    return topic, angle_choice, template_choice


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch Wylth AI OS operations")
    parser.add_argument("--topic", help="Reel topic for direct Viral Reel Generator execution")
    parser.add_argument("--angle", help="Script archetype (1-5 or archetype key)")
    parser.add_argument("--template", help="Editing template (1-6 or template key)")
    parser.add_argument("--script", help="Optional existing storyboard path (e.g. outputs/reel-beat-big-firms.md)")
    parser.add_argument("--out", help="Optional output MP4 path")
    parser.add_argument("--dry-run", action="store_true", help="Validate retrieval, QA, and template selection without rendering")
    args = parser.parse_args()

    config = resolve_config(dry_run=args.dry_run)
    env = load_env_file(ROOT / ".env")
    reel_engine = ReelEngine(config=config, env=env, root=ROOT)
    mail_agent = MailAgent(config=config, env=env, root=ROOT)
    voice_agent = VoiceAgent(config=config, env=env, root=ROOT)

    if args.topic or args.script:
        topic = args.topic or "Custom Wylth Reel"
        angle = args.angle
        template = args.template
        if not args.dry_run and (angle is None or template is None):
            if sys.stdin.isatty():
                if angle is None:
                    print("\nChoose dynamic script archetype:")
                    for _, meta in SCRIPT_ANGLES.items():
                        print(f"  [{meta['choice']}] {meta['label']}")
                    angle = input("Select script archetype [1-5, default: 5]: ").strip() or "5"
                if template is None:
                    print("\nChoose the video editing template for this reel:")
                    for _, meta in EDITING_TEMPLATES.items():
                        print(f"  [{meta['choice']}] {meta['short']}")
                    template = input("Select editing template [1-7, default: 6]: ").strip() or "6"
            else:
                angle = angle or "5"
                template = template or "6"

        reel_engine.run(
            topic=topic,
            script_angle=angle or "auto_rotate",
            template_id=template or "auto_remix",
            script_override=args.script,
            out_override=args.out,
            dry_run=args.dry_run,
        )
        return

    print_menu(config, mail_agent, voice_agent)
    choice = input("\nSelect operation [1-4, default: 1]: ").strip().lower() or "1"

    if choice == "1":
        topic, angle_choice, template_choice = prompt_reel_inputs()
        reel_engine.run(
            topic=topic,
            script_angle=angle_choice,
            template_id=template_choice,
            dry_run=args.dry_run,
        )
    elif choice == "2":
        print("\n[MailAgent Health]", json.dumps(mail_agent.health_check(), indent=2))
        print("[Sample Draft]", json.dumps(mail_agent.send_batch(["demo@example.com"], dry_run=True), indent=2))
    elif choice == "3":
        print("\n[VoiceAgent Health]", json.dumps(voice_agent.health_check(), indent=2))
        print("[Sample Call Brief]", json.dumps(voice_agent.dispatch_call("+91-0000000000", "MFD Lead", dry_run=True), indent=2))
    elif choice == "4":
        launch_neural_brain_server(dry_run=args.dry_run)
    elif choice == "q":
        print("Exited.")
    else:
        print(f"Unknown option: {choice}")
        sys.exit(1)


if __name__ == "__main__":
    main()
