import argparse
import asyncio
import json
import math
import re
import subprocess
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg

VOICE = "en-IN-PrabhatNeural"
RATE = "+36%"
FPS = 30

# Applied strictly to the text sent to edge-tts; original tokens stay in timeline.json & captions
TTS_PHONETIC_MAP = {
    "Wylth": "Wealth",
    "cart": "kart",
}


def apply_phonetic_map(text: str) -> str:
    # Replace whole words while preserving domains like wylth.com
    out = re.sub(r"\bWylth\b(?!\.com)", TTS_PHONETIC_MAP["Wylth"], text)
    out = re.sub(r"\bcart\b", TTS_PHONETIC_MAP["cart"], out, flags=re.IGNORECASE)
    return out


def parse_storyboard(md_path: Path) -> tuple[str, list[dict]]:
    text = md_path.read_text(encoding="utf-8")
    hook_match = re.search(r"Title Text Hook[^:]*:\*\*\s*`([^`]+)`", text)
    title_hook = hook_match.group(1).strip() if hook_match else "5 Messy Tools -> 1 AI"

    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("| :---") or "| Time |" in line:
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4:
            continue
        time_col, visual_col, spoken_col, screen_col = parts[:4]
        rows.append(
            {
                "timeLabel": time_col,
                "visual": visual_col,
                "spoken": spoken_col.strip('"').strip(),
                "onScreen": screen_col,
            }
        )
    if not rows:
        raise ValueError(f"No storyboard rows found in {md_path}")
    return title_hook, rows


async def tts_beat(text: str, mp3_path: Path, rate: str) -> list[dict]:
    communicate = edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary")
    boundaries = []
    with open(mp3_path, "wb") as f:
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
    return boundaries


def normalize_alnum(s: str) -> str:
    s = re.sub(r"\bwealth\b", "wylth", s, flags=re.IGNORECASE)
    s = re.sub(r"\bkart\b", "cart", s, flags=re.IGNORECASE)
    return re.sub(r"[^a-zA-Z0-9\u0900-\u097F]+", "", s).lower()


def align_tokens_to_source(spoken: str, raw_bounds: list[dict], audio_dur: float) -> list[dict]:
    """
    Merge split edge-tts boundaries (like '12', '000', '+') back into the exact
    whitespace-delimited tokens from the script (keeping '12,000+', 'back-office',
    '~₹10,000', 'wylth.com' as single clean tokens).
    """
    source_words = [w for w in spoken.split() if w.strip()]
    if not raw_bounds:
        step = audio_dur / max(len(source_words), 1)
        return [
            {
                "text": w,
                "start": round(i * step, 3),
                "end": round((i + 1) * step, 3),
                "localStartFrame": int(round(i * step * FPS)),
                "localEndFrame": int(round((i + 1) * step * FPS)),
            }
            for i, w in enumerate(source_words)
        ]

    merged = []
    b_idx = 0
    n_b = len(raw_bounds)

    for s_idx, sw in enumerate(source_words):
        target = normalize_alnum(sw)
        # Fallback if a token is pure symbol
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
            # Prevent infinite loop on punctuation-only boundary events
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

        # Also absorb trailing symbol-only tokens like '+' after '12,000'
        while b_idx < n_b and not normalize_alnum(raw_bounds[b_idx]["text"]):
            end_t = raw_bounds[b_idx]["end"]
            b_idx += 1

        if consumed == 0 and merged:
            start_t = merged[-1]["end"]
            end_t = min(audio_dur, start_t + 0.18)

        merged.append(
            {
                "text": sw,
                "start": round(start_t, 3),
                "end": round(max(end_t, start_t + 0.08), 3),
                "localStartFrame": int(round(start_t * FPS)),
                "localEndFrame": int(round(max(end_t, start_t + 0.08) * FPS)),
            }
        )

    return merged


def build_sentence_caption_chunks(words: list[dict], max_words: int = 5) -> list[dict]:
    """
    Group tokens into caption pills that NEVER cross sentence boundaries (. ? ! —).
    """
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
            # Split long sentences evenly (e.g. 8 words -> 4 + 4 instead of 5 + 3)
            num_groups = math.ceil(n / max_words)
            size = math.ceil(n / num_groups)
            groups = [sent[i : i + size] for i in range(0, n, size)]

        for g in groups:
            chunks.append(
                {
                    "localStartFrame": g[0]["localStartFrame"],
                    "localEndFrame": g[-1]["localEndFrame"],
                    "words": g,
                }
            )
    return chunks


def trim_trailing_silence(in_mp3: Path, out_mp3: Path, keep_sec: float, ffmpeg_exe: str) -> float:
    fade_start = max(0.05, keep_sec - 0.04)
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(in_mp3),
            "-t",
            f"{keep_sec:.3f}",
            "-af",
            f"afade=t=out:st={fade_start:.3f}:d=0.04",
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
    return keep_sec


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize per-beat TTS audio and WordBoundary timeline JSON.")
    parser.add_argument("--input", default="outputs/reel-final.md", help="Input storyboard Markdown path")
    parser.add_argument("--audio-dir", default="remotion-studio/public/audio", help="Output MP3 directory inside remotion-studio/public/")
    parser.add_argument("--out-json", default="remotion-studio/src/data/timeline.json", help="Output timeline JSON path")
    parser.add_argument("--rate", default=RATE, help="edge-tts speech rate")
    args = parser.parse_args()

    input_md = Path(args.input)
    audio_dir = Path(args.audio_dir)
    audio_dir.mkdir(parents=True, exist_ok=True)
    public_root = Path("remotion-studio/public")
    try:
        audio_rel_prefix = audio_dir.relative_to(public_root).as_posix()
    except ValueError:
        audio_rel_prefix = audio_dir.name
    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    speech_rate = args.rate

    title_hook, rows = parse_storyboard(input_md)
    beats = []
    cursor_frame = 0
    total_speech_sec = 0.0

    for idx, row in enumerate(rows):
        mp3_name = f"beat_{idx + 1}.mp3"
        raw_mp3 = audio_dir / f"_raw_{idx + 1}.mp3"
        mp3_path = audio_dir / mp3_name
        tmp_wav = audio_dir / f"_tmp_{idx + 1}.wav"

        tts_text = apply_phonetic_map(row["spoken"])
        raw_bounds = asyncio.run(tts_beat(tts_text, raw_mp3, speech_rate))
        subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(raw_mp3), "-ar", "24000", "-ac", "1", "-f", "wav", str(tmp_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with wave.open(str(tmp_wav), "rb") as wf:
            raw_dur = wf.getnframes() / 24000.0
        if tmp_wav.exists():
            tmp_wav.unlink()

        aligned_words = align_tokens_to_source(row["spoken"], raw_bounds, raw_dur)
        last_word_end = aligned_words[-1]["end"] if aligned_words else raw_dur
        dur_sec = trim_trailing_silence(raw_mp3, mp3_path, min(raw_dur, last_word_end + 0.12), ffmpeg_exe)
        if raw_mp3.exists():
            raw_mp3.unlink()

        # Frame-accurate beat length: measured speech + 0.18s clean visual breathing room
        beat_frames = math.ceil((dur_sec + 0.18) * FPS)
        caption_chunks = build_sentence_caption_chunks(aligned_words, max_words=5)

        beats.append(
            {
                "index": idx,
                "id": f"beat_{idx + 1}",
                "audioFile": f"{audio_rel_prefix}/{mp3_name}",
                "timeLabel": row["timeLabel"],
                "spoken": row["spoken"],
                "onScreen": row["onScreen"],
                "audioDurationSec": round(dur_sec, 3),
                "startFrame": cursor_frame,
                "durationInFrames": beat_frames,
                "words": aligned_words,
                "captionChunks": caption_chunks,
            }
        )
        cursor_frame += beat_frames
        total_speech_sec += dur_sec

    timeline = {
        "titleHook": title_hook,
        "voice": VOICE,
        "rate": speech_rate,
        "fps": FPS,
        "totalFrames": cursor_frame,
        "totalDurationSec": round(cursor_frame / FPS, 3),
        "totalSpeechSec": round(total_speech_sec, 3),
        "beats": beats,
    }
    out_json.write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    print(f"Generated {len(beats)} per-beat MP3s at rate={speech_rate}: totalFrames={cursor_frame} ({timeline['totalDurationSec']}s)")
    for b in beats:
        print(f"  {b['id']}: start={b['startFrame']} dur={b['durationInFrames']} ({b['audioDurationSec']}s) | words={[w['text'] for w in b['words'][:4]]}...")


if __name__ == "__main__":
    main()
