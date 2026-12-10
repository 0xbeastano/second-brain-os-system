"""Orchestrate voiceover generation and Remotion After Effects-grade MP4 rendering."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    studio_dir = root / "remotion-studio"
    out_mp4 = root / "outputs" / "wylth-reel.mp4"

    print("1/2 Generating edge-tts voiceover, SFX, and word timings...", flush=True)
    subprocess.run([sys.executable, str(root / "scripts" / "generate_voiceover.py")], check=True, cwd=str(root))

    print("2/2 Rendering WylthReel in Remotion...", flush=True)
    subprocess.run(
        ["npx.cmd", "remotion", "render", "WylthReel", str(out_mp4), "--codec=h264"],
        check=True,
        cwd=str(studio_dir),
    )
    print(f"Done: {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
