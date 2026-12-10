"""
Parallel Edge-TTS + single-pass FFmpeg loudnorm timing generator for HyperFrames Reels.

Parses any Markdown storyboard table (`--script outputs/<slug>.md`) extracting
Time, Layout, Visual, Spoken Line, On-Screen Text, and optional SFX columns,
synthesizes all beats concurrently via `asyncio.gather()`, normalizes and trims
audio in parallel (-16 LUFS), pre-computes SFX/music WAV durations via Python's
`wave` module (zero extra ffprobe loops downstream), and writes `work/timings.json`.
"""

from __future__ import annotations

import argparse
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import math
import re
import subprocess
import time
import wave
from pathlib import Path

import edge_tts

VOICE = "en-IN-PrabhatNeural"
DEFAULT_RATE = "+34%"
DEFAULT_FPS = 30

DEFAULT_LAYOUT_SEQUENCE = [
    "hook_expand",
    "kinetic_wipe",
    "multi_shelf",
    "slot_cart",
    "churn_deck",
    "counter_app",
    "obsidian_price",
    "cta_search",
]

DEFAULT_SFX_SEQUENCE = [
    "pop.wav",
    "swish.wav",
    "whoosh.wav",
    "click.wav",
    "pop.wav",
    "whoosh.wav",
    "hit.wav",
    "click.wav",
]

TTS_PHONETIC_MAP = {
    "Wylth": "Wealth",
    "wylth.com": "wealth dot com",
    "cart": "kart",
}


def apply_phonetic_map(text: str) -> str:
    clean = re.sub(r"\*([^*]+)\*", r"\1", text)
    out = re.sub(r"\bwylth\.com\b", TTS_PHONETIC_MAP["wylth.com"], clean, flags=re.IGNORECASE)
    out = re.sub(r"\bwylth\b", TTS_PHONETIC_MAP["Wylth"], out, flags=re.IGNORECASE)
    out = re.sub(r"\bcart\b", TTS_PHONETIC_MAP["cart"], out, flags=re.IGNORECASE)
    return out


def clean_cell(raw: str) -> str:
    s = raw.strip()
    s = re.sub(r"^\*\*TITLE:\*\*\s*", "", s, flags=re.IGNORECASE)
    s = s.strip("`").strip('"').strip()
    if s.startswith("**") and s.endswith("**") and len(s) > 4:
        s = s[2:-2].strip()
    return s


def parse_storyboard(md_path: Path) -> tuple[str, list[dict]]:
    text = md_path.read_text(encoding="utf-8")
    hook_match = re.search(r"Title Text Hook[^:]*:\*\*\s*`?([^`\n]+?)`?(?:\s*$|\s*\|)", text, re.MULTILINE)
    title_hook = hook_match.group(1).strip().strip("*") if hook_match else ""

    lines = [ln.strip() for ln in text.splitlines()]
    header_cols: list[str] | None = None
    rows: list[dict] = []

    for ln in lines:
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
            continue
        lowered = [c.lower() for c in cells]
        if header_cols is None and any("spoken" in c for c in lowered):
            header_cols = lowered
            continue
        if header_cols is None:
            continue

        row_map = {
            header_cols[i]: cells[i] if i < len(cells) else ""
            for i in range(len(header_cols))
        }

        def pick(prefixes: tuple[str, ...], fallback: str = "") -> str:
            for k, v in row_map.items():
                if any(p in k for p in prefixes):
                    return v
            return fallback

        idx = len(rows)
        spoken = clean_cell(pick(("spoken",)))
        on_screen = clean_cell(pick(("on-screen", "text overlay", "screen")))
        visual = pick(("visual", "b-roll")).strip()
        time_label = clean_cell(pick(("time",)))
        layout = clean_cell(pick(("layout",))).lower() or DEFAULT_LAYOUT_SEQUENCE[idx % len(DEFAULT_LAYOUT_SEQUENCE)]
        sfx = clean_cell(pick(("sfx",))).lower() or DEFAULT_SFX_SEQUENCE[idx % len(DEFAULT_SFX_SEQUENCE)]
        if sfx and not sfx.endswith(".wav"):
            sfx = f"{sfx}.wav"

        if not spoken:
            continue

        if idx == 0 and not title_hook:
            title_hook = on_screen

        rows.append(
            {
                "id": f"beat_{idx + 1}",
                "timeLabel": time_label,
                "layout": layout,
                "visual": visual,
                "spoken": spoken,
                "onScreen": on_screen,
                "sfx": sfx,
            }
        )

    if not rows:
        raise ValueError(f"No storyboard rows found in {md_path}")
    return title_hook or rows[0]["onScreen"], rows


async def tts_beat(
    idx: int,
    text: str,
    raw_mp3: Path,
    rate: str,
    sem: asyncio.Semaphore,
) -> tuple[int, list[dict]]:
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            async with sem:
                communicate = edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary")
                boundaries = []
                with open(raw_mp3, "wb") as f:
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                        elif chunk["type"] == "WordBoundary":
                            offset_s = chunk["offset"] / 10_000_000.0
                            dur_s = chunk["duration"] / 10_000_000.0
                            boundaries.append(
                                {
                                    "text": chunk["text"],
                                    "start": offset_s,
                                    "end": offset_s + max(dur_s, 0.10),
                                }
                            )
            if boundaries or raw_mp3.stat().st_size > 0:
                return idx, boundaries
        except Exception as exc:  # transient websocket / rate-limit retry
            last_err = exc
            await asyncio.sleep(0.6 * (attempt + 1))
    if last_err is not None:
        raise last_err
    return idx, []


async def synthesize_all(tasks: list[tuple[int, str, Path]], rate: str) -> dict[int, list[dict]]:
    sem = asyncio.Semaphore(3)
    results = await asyncio.gather(*(tts_beat(idx, txt, path, rate, sem) for idx, txt, path in tasks))
    return dict(results)


def normalize_alnum(s: str) -> str:
    s = re.sub(r"\bwylth\.com\b", "wylthdotcom", s, flags=re.IGNORECASE)
    s = re.sub(r"\bwealth\b", "wylth", s, flags=re.IGNORECASE)
    s = re.sub(r"\bkart\b", "cart", s, flags=re.IGNORECASE)
    return re.sub(r"[^a-zA-Z0-9\u0900-\u097F]+", "", s).lower()


def align_tokens_to_source(spoken: str, raw_bounds: list[dict], est_dur: float) -> list[dict]:
    source_words = [w for w in spoken.split() if w.strip()]
    if not raw_bounds:
        step = est_dur / max(len(source_words), 1)
        return [
            {
                "text": w,
                "start": round(i * step, 3),
                "end": round((i + 1) * step, 3),
            }
            for i, w in enumerate(source_words)
        ]

    merged = []
    b_idx = 0
    n_b = len(raw_bounds)

    for sw in source_words:
        target = normalize_alnum(sw)
        if not target:
            if merged:
                merged[-1]["text"] += sw
            continue

        start_t = raw_bounds[min(b_idx, n_b - 1)]["start"]
        end_t = raw_bounds[min(b_idx, n_b - 1)]["end"]
        acc = ""
        consumed = 0

        while b_idx < n_b:
            piece = normalize_alnum(raw_bounds[b_idx]["text"])
            if not piece:
                end_t = raw_bounds[b_idx]["end"]
                b_idx += 1
                continue
            acc += piece
            end_t = raw_bounds[b_idx]["end"]
            b_idx += 1
            consumed += 1
            if len(acc) >= len(target) or acc == target:
                break

        while b_idx < n_b and not normalize_alnum(raw_bounds[b_idx]["text"]):
            end_t = raw_bounds[b_idx]["end"]
            b_idx += 1

        if consumed == 0 and merged:
            start_t = merged[-1]["end"]
            end_t = min(est_dur, start_t + 0.18)

        merged.append(
            {
                "text": sw,
                "start": round(start_t, 3),
                "end": round(max(end_t, start_t + 0.08), 3),
            }
        )
    return merged


def build_sentence_caption_chunks(words: list[dict], beat_start_sec: float, max_words: int = 4) -> list[dict]:
    sentences: list[list[dict]] = []
    cur: list[dict] = []
    for w in words:
        cur.append(w)
        clean_txt = w["text"].rstrip('"\'')
        if clean_txt.endswith((".", "?", "!", "—")):
            sentences.append(cur)
            cur = []
    if cur:
        sentences.append(cur)

    chunks = []
    for sent in sentences:
        n = len(sent)
        if n <= max_words:
            groups = [sent]
        else:
            num_groups = math.ceil(n / max_words)
            size = math.ceil(n / num_groups)
            groups = [sent[i : i + size] for i in range(0, n, size)]

        for g in groups:
            chunks.append(
                {
                    "localStartSec": round(g[0]["start"], 3),
                    "localEndSec": round(g[-1]["end"], 3),
                    "absStartSec": round(beat_start_sec + g[0]["start"], 3),
                    "absEndSec": round(beat_start_sec + g[-1]["end"], 3),
                    "words": [
                        {
                            **w,
                            "absStart": round(beat_start_sec + w["start"], 3),
                            "absEnd": round(beat_start_sec + w["end"], 3),
                        }
                        for w in g
                    ],
                }
            )
    return chunks


def normalize_and_probe_beat(args: tuple[int, Path, Path, float]) -> tuple[int, float]:
    idx, raw_mp3, out_mp3, keep_sec = args
    fade_start = max(0.05, keep_sec - 0.04)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(raw_mp3),
            "-t",
            f"{keep_sec:.3f}",
            "-af",
            f"afade=t=out:st={fade_start:.3f}:d=0.04,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(out_mp3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if raw_mp3.exists():
        raw_mp3.unlink()

    exact_dur = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(out_mp3),
            ],
            text=True,
        ).strip()
    )
    return idx, round(exact_dur, 3)


def measure_sfx_durations(sfx_dir: Path) -> dict[str, float]:
    durations: dict[str, float] = {}
    if not sfx_dir.exists():
        return durations
    for wav_path in sorted(sfx_dir.glob("*.wav")):
        with wave.open(str(wav_path), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            durations[wav_path.name] = round(frames / float(rate), 3)
    return durations


def main() -> None:
    parser = argparse.ArgumentParser(description="Parallel Edge-TTS + FFmpeg loudnorm timings builder")
    parser.add_argument("--script", default="outputs/reel-hyperframes-v4.md", help="Path to Markdown storyboard")
    parser.add_argument("--out-json", default="work/timings.json", help="Output timings JSON path")
    parser.add_argument("--audio-dir", default="work/audio", help="Output beat MP3 directory")
    parser.add_argument("--sfx-dir", default="work/reel/assets/sfx", help="SFX WAV directory to pre-measure")
    parser.add_argument("--template", default="", help="Editing template ID (e.g. apple_studio, obsidian_jarvis)")
    parser.add_argument("--angle", default="", help="Script archetype key (e.g. pain_relief, contrarian_myth)")
    parser.add_argument("--rate", default=DEFAULT_RATE, help="Edge-TTS speaking rate (e.g. +34%%)")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help="Target composition FPS")
    args = parser.parse_args()

    t0 = time.perf_counter()
    script_path = Path(args.script)
    raw_script_text = script_path.read_text(encoding="utf-8")
    m_tpl = re.search(r"\*\*Editing Template:\*\*\s*`([^`]+)`", raw_script_text)
    m_ang = re.search(r"\*\*Script Archetype:\*\*\s*`([^`]+)`", raw_script_text)
    template_id = args.template.strip() or (m_tpl.group(1).strip() if m_tpl else "apple_studio")
    script_angle = args.angle.strip() or (m_ang.group(1).strip() if m_ang else "pain_relief")
    audio_dir = Path(args.audio_dir)
    audio_dir.mkdir(parents=True, exist_ok=True)
    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    title_hook, rows = parse_storyboard(script_path)

    # 1. Concurrent Edge-TTS synthesis across all beats in ONE event loop
    tts_tasks = []
    raw_paths = []
    out_paths = []
    for idx, row in enumerate(rows):
        raw_mp3 = audio_dir / f"_raw_{idx + 1}.mp3"
        out_mp3 = audio_dir / f"beat_{idx + 1}.mp3"
        raw_paths.append(raw_mp3)
        out_paths.append(out_mp3)
        tts_tasks.append((idx, apply_phonetic_map(row["spoken"]), raw_mp3))

    bounds_by_idx = asyncio.run(synthesize_all(tts_tasks, args.rate))

    # 2. Align WordBoundary tokens & launch single-pass FFmpeg trim+loudnorm in parallel
    aligned_by_idx: dict[int, list[dict]] = {}
    ffmpeg_jobs = []
    for idx, row in enumerate(rows):
        bounds = bounds_by_idx.get(idx, [])
        est_dur = (bounds[-1]["end"] + 0.14) if bounds else max(2.2, len(row["spoken"].split()) * 0.36)
        aligned = align_tokens_to_source(row["spoken"], bounds, est_dur)
        aligned_by_idx[idx] = aligned
        keep_sec = (aligned[-1]["end"] + 0.14) if aligned else est_dur
        ffmpeg_jobs.append((idx, raw_paths[idx], out_paths[idx], keep_sec))

    with ThreadPoolExecutor(max_workers=min(8, len(ffmpeg_jobs))) as pool:
        norm_results = dict(pool.map(normalize_and_probe_beat, ffmpeg_jobs))

    # 3. Pre-measure SFX WAV durations directly via wave (zero subprocesses)
    sfx_durations = measure_sfx_durations(Path(args.sfx_dir))

    # 4. Assemble monotonic timeline & caption chunks
    cursor_sec = 0.0
    total_speech_sec = 0.0
    beats_out = []
    for idx, row in enumerate(rows):
        audio_dur = norm_results[idx]
        pad = 0.65 if idx == len(rows) - 1 else 0.18
        beat_dur = round(math.ceil((audio_dur + pad) * 20) / 20.0, 2)
        aligned = aligned_by_idx[idx]
        chunks = build_sentence_caption_chunks(aligned, cursor_sec, max_words=4)

        beats_out.append(
            {
                "index": idx,
                "id": row["id"],
                "layout": row["layout"],
                "sfx": row["sfx"],
                "audioFile": f"assets/audio/beat_{idx + 1}.mp3",
                "timeLabel": row["timeLabel"],
                "visual": row["visual"],
                "spoken": row["spoken"],
                "onScreen": row["onScreen"],
                "startSec": round(cursor_sec, 3),
                "durationSec": beat_dur,
                "audioDurationSec": audio_dur,
                "words": [
                    {
                        **w,
                        "absStart": round(cursor_sec + w["start"], 3),
                        "absEnd": round(cursor_sec + w["end"], 3),
                    }
                    for w in aligned
                ],
                "captionChunks": chunks,
            }
        )
        cursor_sec = round(cursor_sec + beat_dur, 3)
        total_speech_sec += audio_dur

    payload = {
        "sourceScript": str(script_path).replace("\\", "/"),
        "templateId": template_id,
        "scriptAngle": script_angle,
        "titleHook": title_hook,
        "voice": VOICE,
        "rate": args.rate,
        "fps": args.fps,
        "totalDurationSec": round(cursor_sec, 2),
        "totalSpeechSec": round(total_speech_sec, 3),
        "wordCount": sum(len(b["words"]) for b in beats_out),
        "sfxDurations": sfx_durations,
        "beats": beats_out,
    }
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    elapsed = time.perf_counter() - t0
    print(
        f"Timings locked in {elapsed:.2f}s | {len(beats_out)} beats | "
        f"{payload['wordCount']} words | {payload['totalDurationSec']}s @ {args.fps}fps -> {out_json}",
        flush=True,
    )


if __name__ == "__main__":
    main()
