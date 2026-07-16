# FreeCap (פריקאפ)

Local, private, word-level caption workflow. Transcribe on your own machine with Whisper, regroup and retime the words in a keyboard-driven editor, export a clean SRT. No cloud, no subscription, no upload.

Built by an editor who got tired of paying a monthly fee to move words around.

**Hebrew is a first-class citizen.** The editor is RTL, the pipeline was built on Hebrew narration, and it works with ivrit.ai's Hebrew fine-tuned Whisper models. Everything also works in any language Whisper speaks.

## The workflow

1. **Transcribe** - `scripts/transcribe.py` runs Whisper locally with word timestamps and writes a one-word-per-cue SRT plus a JSON file.
2. **Edit** - open `editor/index.html` in a browser, load the JSON/SRT and your video. Group words into cues, fix words, nudge timing, watch the result on the footage as you go.
3. **Export** - download the final SRT and drop it on your timeline (Premiere, Resolve, FCP, CapCut - anything that eats SRT).

## Quickstart

```bash
pip install faster-whisper
python3 scripts/transcribe.py my-video.mp4 --language he
open editor/index.html   # then load my-video.words.json + my-video.mp4
```

First run downloads the Whisper model (large-v3 is ~3 GB; use `--model medium` on weaker machines).

## The editor

A single HTML file. Cue list on one side, video preview with a live caption overlay on the other.

| Key | Action |
|-----|--------|
| Up / Down | navigate |
| Shift + Up/Down | select a range of words |
| M | merge selection into one cue |
| S | split a cue back into words (timing distributed by word length) |
| Enter | edit text |
| P | play the selected cue |
| Space | play / pause |
| Alt + Left/Right | nudge timing by 50ms (with Shift: 10ms) |
| Delete | delete cue |
| Cmd/Ctrl + Z | undo (Shift for redo) |

There is also a global offset control: if all captions run slightly ahead of the speech (Whisper tends to open words 50-150ms early), dial in a positive offset while watching and it is applied on export.

## Bundling a standalone copy

`scripts/embed.py` bakes the captions and the media into one self-contained HTML file that opens with a double click on any machine:

```bash
python3 scripts/embed.py my-video.words.json narration.m4a -o "review copy.html"
```

## Premiere Pro panel

FreeCap runs as a panel inside Premiere Pro (macOS). Installation, step by step:

1. **Put the folder somewhere permanent.** Unzip and move the `freecap` folder to Documents (or anywhere that is not Downloads). The panel runs from this folder, so don't delete or move it afterwards (if you do move it, just run the install script again).
2. **Make sure Python is there.** Open Terminal (Cmd+Space, type "Terminal") and run:
   ```bash
   python3 --version
   ```
   If macOS offers to install developer tools, accept and wait. Or install from [python.org](https://www.python.org/downloads/).
3. **Install the transcription engine** (one time):
   ```bash
   pip3 install faster-whisper
   ```
4. **Install the panel.** In Terminal type `bash `, drag the file `premiere/install-mac.sh` from the freecap folder into the window (this pastes its path), and press Enter.
5. **Restart Premiere Pro**, then open: Window > Extensions > FreeCap.

First transcription downloads the Whisper model (~3 GB, one time); the panel shows the download progress. After that, transcription starts in seconds.

The panel adds two buttons on top of the editor:

- **תמלל מהטיימליין** - grabs the media of the selected clip in the active sequence (or the first audio clip if nothing is selected), runs Whisper locally, and loads the words straight into the editor with the clip in the preview player.
- **שלח לפרויקט** - writes the final SRT and imports it into your project panel. Drag it onto the sequence and Premiere opens a native caption track, styled via Essential Graphics.

The panel is unsigned during development, so the install script enables Adobe's PlayerDebugMode. First transcription downloads the Whisper model (~3 GB for large-v3).

## Roadmap

- Windows install script
- Bundled whisper.cpp so Python is not required
- English UI toggle
- Styled caption presets for the overlay preview

## Updates and support

The home of FreeCap is **https://github.com/giladbas/FreeCap** - source code, latest version, bug reports and requests. Grab the newest release any time at https://github.com/giladbas/FreeCap/releases/latest.

Free and MIT-licensed. If it saved you a subscription, you can buy me a coffee on Gumroad: **https://giladbas.gumroad.com/l/freecap**

---

## בעברית

תמלול מקומי עם חותמות זמן לכל מילה, עורך שבו מסדרים את המילים לשורות עם המקלדת, וייצוא SRT נקי. הכל רץ אצלך על המחשב, שום דבר לא עולה לענן, בלי מנויים. נבנה על קריינות בעברית ועובד מצוין עם המודלים של ivrit.ai.

### התקנה של הפאנל לפרימייר (מק)

1. חלץ את הזיפ והעבר את תיקיית `freecap` למקום קבוע, למשל Documents (לא להשאיר ב-Downloads, הפאנל רץ מהתיקייה הזו).
2. פתח טרמינל (Cmd+רווח, הקלד Terminal) והרץ `python3 --version`. אם המק מציע להתקין כלי פיתוח, אשר וחכה. אפשר גם להתקין מ-python.org.
3. התקן את מנוע התמלול (פעם אחת): `pip3 install faster-whisper`
4. הקלד בטרמינל `bash `, גרור לתוך החלון את הקובץ `premiere/install-mac.sh` מתוך התיקייה (זה מדביק את הנתיב), ולחץ Enter.
5. הפעל את פרימייר מחדש: Window > Extensions > FreeCap.

בתמלול הראשון יורד מודל של כ-3 ג'יגה (חד פעמי, רואים התקדמות בפאנל). מאז, תמלול מתחיל תוך שניות.

### שימוש בלי פרימייר

פותחים את `editor/index.html` בדפדפן בלחיצה כפולה, טוענים SRT או JSON ואת הווידאו, עורכים ומייצאים.
