#!/usr/bin/env python3
"""Transcribe audio/video into word-level captions.

Runs Whisper locally (via faster-whisper), nothing is uploaded anywhere.
Outputs two files next to your input (or at --output):
  <name>.words.json  - [{"text", "start", "end"}, ...] for the FreeCap editor
  <name>.words.srt   - one word per subtitle cue

Usage:
  pip install faster-whisper
  python3 transcribe.py interview.mp4 --language he
  python3 transcribe.py voiceover.wav --model medium --language en
"""
import argparse
import json
import sys
from pathlib import Path


def fmt_ts(sec: float) -> str:
    ms = round(sec * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="audio or video file")
    ap.add_argument("-m", "--model", default="large-v3",
                    help="Whisper model: tiny/base/small/medium/large-v3, or a HuggingFace model id "
                         "(e.g. ivrit-ai's Hebrew fine-tunes). Default: large-v3")
    ap.add_argument("-l", "--language", default=None, help="language code (he, en, ...). Default: auto-detect")
    ap.add_argument("-o", "--output", default=None, help="output basename (default: input path without extension)")
    ap.add_argument("--progress", action="store_true",
                    help="emit machine-readable progress lines (FC STAGE/PROGRESS/RESULT) for the Premiere panel")
    args = ap.parse_args()

    def fc(msg):
        if args.progress:
            print("FC " + msg, flush=True)

    src = Path(args.input)
    if not src.exists():
        fc("ERROR file_not_found")
        sys.exit(f"file not found: {src}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        fc("ERROR no_faster_whisper")
        sys.exit("faster-whisper is not installed. Run: pip install faster-whisper")

    fc("STAGE model")
    print(f"loading model {args.model} (first run downloads it)...", flush=True)

    # while WhisperModel() downloads on first run, report cache growth so the
    # panel can show download progress (tqdm mutes itself when piped)
    stop_watch = None
    if args.progress:
        import threading

        hub = Path.home() / ".cache" / "huggingface" / "hub"

        def dir_size(p: Path) -> int:
            return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.exists() else 0

        base = dir_size(hub)
        stop_watch = threading.Event()

        def watch():
            while not stop_watch.is_set():
                grew = (dir_size(hub) - base) // (1024 * 1024)
                if grew > 5:
                    fc(f"DOWNLOAD {grew}")
                stop_watch.wait(2)

        threading.Thread(target=watch, daemon=True).start()

    model = WhisperModel(args.model, device="auto", compute_type="auto")
    if stop_watch:
        stop_watch.set()

    fc("STAGE transcribe")
    print(f"transcribing {src.name}...", flush=True)
    segments, info = model.transcribe(
        str(src),
        language=args.language,
        word_timestamps=True,
        vad_filter=True,
    )
    total = info.duration or 0
    fc(f"DURATION {total:.1f}")

    words = []
    last_pct = -1
    for seg in segments:
        for w in seg.words or []:
            text = w.word.strip()
            if text:
                words.append({"text": text, "start": round(w.start, 3), "end": round(w.end, 3)})
        if total > 0:
            pct = min(100, int(seg.end / total * 100))
            if pct > last_pct:
                last_pct = pct
                fc(f"PROGRESS {pct} {seg.end:.1f}")

    if not words:
        fc("ERROR no_speech")
        sys.exit("no speech found")

    base = Path(args.output) if args.output else src.with_suffix("")
    json_path = base.with_suffix(".words.json")
    srt_path = base.with_suffix(".words.srt")

    json_path.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")

    srt_lines = []
    for i, w in enumerate(words, 1):
        end = max(w["end"], w["start"] + 0.05)
        srt_lines.append(f"{i}\n{fmt_ts(w['start'])} --> {fmt_ts(end)}\n{w['text']}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    fc(f"RESULT {json_path}")
    print(f"language: {info.language} | {len(words)} words")
    print(f"wrote {json_path}")
    print(f"wrote {srt_path}")


if __name__ == "__main__":
    main()
