"""Generate synced Indian-English voiceover MP3, word-level JSON timings, and clean SFX for Remotion."""

from __future__ import annotations

import asyncio
import json
import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

VOICE = "en-IN-PrabhatNeural"
RATE = "+58%"
FPS = 30


def parse_storyboard(md_path: Path) -> tuple[str, list[dict]]:
    rows = []
    title_hook = "Who's about to redeem?"
    for line in md_path.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < 4:
            continue
        time_col, visual_col, spoken_col, screen_col = parts[:4]
        if not re.match(r"^\d+:\d+", time_col):
            continue
        if len(rows) == 0 and "TITLE:" in screen_col.upper():
            cleaned = re.sub(r"\*\*TITLE:\*\*\s*", "", screen_col, flags=re.IGNORECASE)
            cleaned = re.sub(r"TITLE:\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\*\(.*?\)\*", "", cleaned).strip()
            if cleaned:
                title_hook = cleaned
        rows.append(
            {
                "index": len(rows),
                "timeLabel": time_col,
                "visual": visual_col,
                "spoken": spoken_col.strip('"'),
                "onScreen": screen_col,
            }
        )
    if not rows:
        raise ValueError(f"No storyboard rows found in {md_path}")
    return title_hook, rows


async def tts_scene(text: str, mp3_path: Path) -> list[dict]:
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
    timings = []
    with open(mp3_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                offset_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                timings.append(
                    {
                        "text": chunk["text"],
                        "start": offset_s,
                        "end": offset_s + max(dur_s, 0.12),
                    }
                )
    return timings


def write_wav(path: Path, samples: np.ndarray, sr: int = 24000) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm16 = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def generate_sfx_pack(sfx_dir: Path, sr: int = 24000) -> None:
    sfx_dir.mkdir(parents=True, exist_ok=True)

    # 1. Sub-bass impact thud (0.28s)
    t = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
    freq = 120.0 * np.exp(-t * 14.0) + 42.0
    thud = 0.55 * np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 11.0)
    write_wav(sfx_dir / "thud.wav", thud, sr)

    # 2. Crisp UI pop (0.12s)
    t = np.linspace(0, 0.12, int(sr * 0.12), endpoint=False)
    freq = 920.0 * np.exp(-t * 28.0) + 340.0
    pop = 0.35 * np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 32.0)
    write_wav(sfx_dir / "pop.wav", pop, sr)

    # 3. Directional whoosh (0.28s filtered noise sweep)
    rng = np.random.default_rng(42)
    t = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    # Smooth moving-average lowpass for warm whoosh
    kernel = np.ones(18) / 18.0
    warm = np.convolve(noise, kernel, mode="same")
    env = np.sin(np.pi * (t / 0.28)) ** 1.4
    whoosh = 0.28 * warm * env
    write_wav(sfx_dir / "whoosh.wav", whoosh, sr)

    # 4. Digital alert chime (0.35s)
    t = np.linspace(0, 0.35, int(sr * 0.35), endpoint=False)
    chime = (0.24 * np.sin(2 * np.pi * 880 * t) + 0.18 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 8.5)
    write_wav(sfx_dir / "chime.wav", chime, sr)


def main() -> None:
    input_md = Path("outputs/reel-final.md")
    public_dir = Path("remotion-studio/public")
    public_dir.mkdir(parents=True, exist_ok=True)
    out_mp3 = public_dir / "voiceover.mp3"
    out_json = Path("remotion-studio/src/timings.json")
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    title_hook, rows = parse_storyboard(input_md)
    sample_rate = 24000
    gap = 0.15
    end_hold = 0.75

    scenes = []
    pcm_chunks = []
    cursor = 0.0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for idx, row in enumerate(rows):
            mp3_path = tmp_dir / f"s_{idx}.mp3"
            wav_path = tmp_dir / f"s_{idx}.wav"
            words = asyncio.run(tts_scene(row["spoken"], mp3_path))
            subprocess.run(
                [ffmpeg_exe, "-y", "-i", str(mp3_path), "-ar", str(sample_rate), "-ac", "1", "-f", "wav", str(wav_path)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            with wave.open(str(wav_path), "rb") as wf:
                pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
                speech_dur = wf.getnframes() / float(sample_rate)

            if not words:
                tokens = row["spoken"].split()
                step = speech_dur / max(len(tokens), 1)
                words = [{"text": t, "start": i * step, "end": (i + 1) * step} for i, t in enumerate(tokens)]

            shifted_words = [
                {
                    "text": w["text"],
                    "start": round(cursor + w["start"], 3),
                    "end": round(cursor + w["end"], 3),
                    "startFrame": int(round((cursor + w["start"]) * FPS)),
                    "endFrame": int(round((cursor + w["end"]) * FPS)),
                }
                for w in words
            ]

            pause = end_hold if idx == len(rows) - 1 else gap
            scene_end = cursor + speech_dur + pause
            start_frame = int(round(cursor * FPS))
            end_frame = int(round(scene_end * FPS))

            scenes.append(
                {
                    "index": idx,
                    "timeLabel": row["timeLabel"],
                    "spoken": row["spoken"],
                    "onScreen": row["onScreen"],
                    "startTime": round(cursor, 3),
                    "endTime": round(scene_end, 3),
                    "startFrame": start_frame,
                    "durationInFrames": max(1, end_frame - start_frame),
                    "words": shifted_words,
                }
            )
            pcm_chunks.append(pcm)
            pcm_chunks.append(np.zeros(int(pause * sample_rate), dtype=np.int16))
            cursor = scene_end

        if cursor < 30.5:
            extra = 31.0 - cursor
            pcm_chunks.append(np.zeros(int(extra * sample_rate), dtype=np.int16))
            cursor += extra
            scenes[-1]["endTime"] = round(cursor, 3)
            scenes[-1]["durationInFrames"] += int(round(extra * FPS))

        full_pcm = np.concatenate(pcm_chunks)
        full_wav = tmp_dir / "full.wav"
        with wave.open(str(full_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(full_pcm.tobytes())

        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(full_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    generate_sfx_pack(public_dir / "sfx", sample_rate)

    total_frames = sum(s["durationInFrames"] for s in scenes)
    payload = {
        "titleHook": title_hook,
        "fps": FPS,
        "totalDuration": round(total_frames / float(FPS), 3),
        "totalFrames": total_frames,
        "scenes": scenes,
    }
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated {out_mp3} and {out_json} ({total_frames} frames, {payload['totalDuration']}s)")


if __name__ == "__main__":
    main()
