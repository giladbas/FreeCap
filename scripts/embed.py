#!/usr/bin/env python3
"""Bundle the editor, captions and media into ONE self-contained HTML file.

The result opens with a double click anywhere - no server, no install - with
the captions and the audio/video already inside. Handy for sending a review
copy to a client or editing on another machine.

Usage:
  python3 embed.py captions.words.json narration.m4a -o "my-project editor.html"
  python3 embed.py captions.words.json clip.mp4
"""
import argparse
import base64
import json
import mimetypes
import sys
from pathlib import Path

EDITOR = Path(__file__).resolve().parent.parent / "editor" / "index.html"

MIME_OVERRIDES = {
    ".m4a": "audio/mp4",
    ".aac": "audio/aac",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".webm": "video/webm",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captions", help="captions JSON ([{text,start,end},...]) from transcribe.py or the editor's JSON export")
    ap.add_argument("media", nargs="?", help="optional audio/video file to embed (keep it small; base64 adds ~35%%)")
    ap.add_argument("-o", "--output", default=None, help="output HTML path (default: <captions name> editor.html)")
    args = ap.parse_args()

    cues = json.loads(Path(args.captions).read_text(encoding="utf-8"))
    if not isinstance(cues, list):
        sys.exit("captions file must be a JSON array of {text, start, end}")

    html = EDITOR.read_text(encoding="utf-8")

    anchor = "let cues = [];"
    if anchor not in html:
        sys.exit(f"editor not found or modified: missing '{anchor}' in {EDITOR}")
    html = html.replace(anchor, f"let cues = {json.dumps(cues, ensure_ascii=False)};")

    name = Path(args.captions).stem.replace(".words", "")
    html = html.replace("let exportName = 'captions';", f"let exportName = {json.dumps(name + ' - edited', ensure_ascii=False)};")

    if args.media:
        media = Path(args.media)
        mime = MIME_OVERRIDES.get(media.suffix.lower()) or mimetypes.guess_type(media.name)[0]
        if not mime:
            sys.exit(f"unknown media type: {media.suffix}")
        b64 = base64.b64encode(media.read_bytes()).decode()
        inject_after = "const audioEl = document.getElementById('media');"
        html = html.replace(inject_after, f'{inject_after}\naudioEl.src = "data:{mime};base64,{b64}";')

    out = Path(args.output) if args.output else Path(f"{name} editor.html")
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
