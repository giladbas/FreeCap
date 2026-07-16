#!/usr/bin/env python3
"""Regenerate premiere/panel/index.html from editor/index.html.

The Premiere panel is the editor plus a CEP layer: transcribe/send buttons,
a job card with real progress, an onboarding empty state, and the
ExtendScript/Node glue. Run this after changing the editor:

  python3 scripts/build-panel.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "editor" / "index.html"
DST = ROOT / "premiere" / "panel" / "index.html"

html = SRC.read_text(encoding="utf-8")

REPLACEMENTS = [
    # CEP glue + panel title
    ('<title>FreeCap - עורך כתוביות מילה במילה</title>',
     '<title>FreeCap</title>\n<script src="cep.js"></script>'),
    ('<h1>עורך כתוביות - מילה במילה</h1>', '<h1>FreeCap</h1>'),

    # header: transcription language + the two Premiere buttons
    ('<label class="btn" title="טעינת קובץ וידאו או אודיו">',
     '''<select id="pp-lang" title="שפת התמלול">
    <option value="he" selected>עברית</option>
    <option value="">זיהוי אוטומטי</option>
    <option value="en">English</option>
  </select>
  <button id="pp-transcribe" class="primary">תמלל מהטיימליין</button>
  <button id="pp-send">שלח לפרויקט</button>
  <label class="btn" title="טעינת קובץ וידאו או אודיו">'''),

    # toast: allow per-message duration (important messages stay longer)
    ('''function toast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastEl._t);
  toastEl._t = setTimeout(() => toastEl.classList.remove('show'), 1600);
}''',
     '''function toast(msg, ms = 2400) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastEl._t);
  toastEl._t = setTimeout(() => toastEl.classList.remove('show'), ms);
}'''),

    # job card sits at the top of the side panel
    ('<div id="side">',
     '''<div id="side">
    <div id="pp-job" class="pp-hidden">
      <div class="pp-job-row">
        <span id="pp-job-title"></span>
        <button id="pp-cancel">בטל</button>
      </div>
      <div id="pp-bar" class="pp-hidden"><div id="pp-bar-fill"></div></div>
      <div id="pp-job-detail"></div>
    </div>'''),

    # onboarding replaces the generic empty state
    ("""  if (!cues.length) {
    listEl.innerHTML = '<div class="empty">טען קובץ SRT או JSON כדי להתחיל,<br>ווידאו או אודיו בשביל תצוגה מקדימה</div>';
    return;
  }""",
     """  if (!cues.length) {
    listEl.innerHTML = `<div class="onboard">
      <h2>ככה עובדים עם FreeCap</h2>
      <ol>
        <li>פתח סיקוונס וסמן בטיימליין את קליפ הקריינות. בלי בחירה, ניקח את הקליפ הראשון בטראק האודיו.</li>
        <li>לחץ למעלה על <b>תמלל מהטיימליין</b>. הכל רץ מקומית על המחשב שלך: ההרצה הראשונה מורידה מודל של כ-3GB ולוקחת כמה דקות טובות. מהפעם השנייה נשאר רק התמלול עצמו.</li>
        <li>ערוך עם המקלדת: חצים לניווט, Shift לבחירת טווח, M מאחד מילים לשורה, S מפצל, Enter מתקן מילה.</li>
        <li>לחץ <b>שלח לפרויקט</b>, גרור את ה-SRT מחלון הפרויקט לסיקוונס, ופרימייר יפתח טראק כתוביות.</li>
      </ol>
      <p>עובד גם בלי פרימייר: טען SRT או JSON עם הכפתורים למעלה.</p>
    </div>`;
    return;
  }"""),

    # panel styles
    ('  input[type=file] { display: none; }',
     '''  input[type=file] { display: none; }
  #pp-lang { background: #2c3342; color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 5px; font-family: inherit; }
  #pp-job {
    background: #1a1e26;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex-shrink: 0;
  }
  #pp-job.pp-hidden { display: none; }
  #pp-job.pp-error { border-color: #a04545; }
  #pp-job.pp-error #pp-job-title { color: #ff9a9a; }
  .pp-job-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  #pp-job-title { font-size: 13px; font-weight: 600; }
  #pp-job-detail { font-size: 12px; color: var(--dim); line-height: 1.5; }
  #pp-bar { height: 6px; background: #10131a; border-radius: 3px; overflow: hidden; }
  #pp-bar.pp-hidden { display: none; }
  #pp-bar-fill { height: 100%; width: 0; background: var(--accent); border-radius: 3px; transition: width .3s; }
  #pp-bar-fill.pp-indeterminate {
    animation: ppslide 1.4s linear infinite;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
  }
  @keyframes ppslide { from { transform: translateX(100%); } to { transform: translateX(-100%); } }
  #pp-cancel { padding: 3px 10px; font-size: 12px; }
  #pp-cancel.pp-hidden { display: none; }
  .onboard {
    text-align: right;
    color: var(--text);
    background: var(--row);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 22px;
    margin: 14px auto;
    max-width: 560px;
    font-size: 14px;
    line-height: 1.9;
  }
  .onboard h2 { font-size: 16px; margin-bottom: 8px; }
  .onboard ol { padding-inline-start: 18px; display: flex; flex-direction: column; gap: 6px; }
  .onboard p { color: var(--dim); margin-top: 10px; font-size: 12.5px; }'''),
]

CEP_LOGIC = r'''
// ---- Premiere (CEP) integration ----
const PP = window.FC_CEP && window.FC_CEP.available;
let ppChild = null;

const jobEl = document.getElementById('pp-job');
const jobTitle = document.getElementById('pp-job-title');
const jobDetail = document.getElementById('pp-job-detail');
const jobBar = document.getElementById('pp-bar');
const jobFill = document.getElementById('pp-bar-fill');
const btnTranscribe = document.getElementById('pp-transcribe');
const btnCancel = document.getElementById('pp-cancel');

function jobShow(title) {
  jobEl.classList.remove('pp-hidden', 'pp-error');
  jobTitle.textContent = title;
  jobDetail.textContent = '';
  jobBar.classList.add('pp-hidden');
  jobFill.style.width = '0%';
  jobFill.classList.remove('pp-indeterminate');
  btnCancel.classList.remove('pp-hidden');
}
function jobIndeterminate(detail) {
  jobBar.classList.remove('pp-hidden');
  jobFill.classList.add('pp-indeterminate');
  jobFill.style.width = '100%';
  if (detail !== undefined) jobDetail.textContent = detail;
}
function jobProgress(pct, detail) {
  jobBar.classList.remove('pp-hidden');
  jobFill.classList.remove('pp-indeterminate');
  jobFill.style.width = pct + '%';
  if (detail !== undefined) jobDetail.textContent = detail;
}
function jobError(msg, fix) {
  jobEl.classList.remove('pp-hidden');
  jobEl.classList.add('pp-error');
  jobBar.classList.add('pp-hidden');
  jobTitle.textContent = msg;
  jobDetail.textContent = fix || '';
  btnCancel.classList.add('pp-hidden');
}
function jobHide() { jobEl.classList.add('pp-hidden'); }

function fmtClock(sec) {
  const m = Math.floor(sec / 60), s = Math.round(sec % 60);
  return m + ':' + String(s).padStart(2, '0');
}
function shq(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'"; }

function friendlyError(code, errbuf) {
  const tail = (errbuf || '').split('\n').filter(Boolean).slice(-3).join(' | ');
  if (code === 127 || /command not found:?\s*python3/.test(tail))
    return ['לא נמצא Python במחשב', 'התקן מ-python.org, ואז בטרמינל: pip3 install faster-whisper'];
  if (/faster-whisper is not installed|no_faster_whisper/.test(tail))
    return ['חסרה ספריית התמלול', 'פתח טרמינל והרץ: pip3 install faster-whisper'];
  if (/no_speech/.test(tail))
    return ['לא זוהה דיבור בקליפ', 'בדוק שבחרת בטיימליין את קליפ הקריינות הנכון'];
  if (/file_not_found/.test(tail))
    return ['קובץ המדיה של הקליפ לא נמצא בדיסק', 'אולי המדיה אופליין? בדוק בפרימייר ונסה שוב'];
  return ['התמלול נכשל (קוד ' + code + ')', tail.slice(0, 180) || 'בלי פלט שגיאה, ספר לי ואבדוק'];
}

btnCancel.addEventListener('click', () => {
  if (ppChild) { const c = ppChild; ppChild = null; c.kill('SIGTERM'); }
  jobHide();
  btnTranscribe.disabled = false;
  toast('התמלול בוטל');
});

// the exported sequence audio matches the timeline 1:1, shifted only by the
// sequence in-point; the preview player plays that exported file
function makeOffsetTimeMap(inPoint) {
  if (!inPoint) return null; // identity - the core already behaves correctly
  return {
    toTimeline(mediaT) { return mediaT + inPoint; },
    seek(tlT, tlEnd, autoplay) {
      audioEl.currentTime = Math.max(0, tlT - inPoint);
      if (autoplay) {
        cueEndStop = tlEnd == null ? null : tlEnd - inPoint;
        audioEl.play().catch(() => {});
      }
    }
  };
}

// find an audio export preset inside the user's own Premiere installation
function findAudioPreset(fs) {
  const apps = fs.readdirSync('/Applications').filter(n => n.startsWith('Adobe Premiere Pro')).sort().reverse();
  for (const app of apps) {
    const base = '/Applications/' + app + '/' + app + '.app/Contents/MediaIO/systempresets';
    let dirs;
    try { dirs = fs.readdirSync(base); } catch (e) { continue; }
    const all = [];
    for (const d of dirs) {
      let files;
      try { files = fs.readdirSync(base + '/' + d); } catch (e) { continue; }
      for (const f of files) {
        if (f.toLowerCase().endsWith('.epr')) all.push(base + '/' + d + '/' + f);
      }
    }
    const wav = all.find(p => /waveform audio 48/i.test(p)) || all.find(p => /waveform/i.test(p));
    if (wav) return { preset: wav, ext: 'wav' };
    const aac = all.find(p => /stereo aac.*48/i.test(p)) || all.find(p => /stereo aac/i.test(p));
    if (aac) return { preset: aac, ext: 'aac' };
  }
  return null;
}

btnTranscribe.addEventListener('click', () => {
  if (!PP) { toast('הכפתור הזה עובד רק בתוך פרימייר. בדפדפן, טען קבצים עם כפתורי הטעינה.', 4000); return; }

  let node, presetInfo, outPath;
  try {
    const path = window.FC_CEP.nodeRequire('path');
    const fs = window.FC_CEP.nodeRequire('fs');
    const cp = window.FC_CEP.nodeRequire('child_process');
    const os = window.FC_CEP.nodeRequire('os');
    const crypto = window.FC_CEP.nodeRequire('crypto');
    const realExt = fs.realpathSync(window.FC_CEP.extensionPath());
    node = { path, fs, cp, os, crypto, script: path.join(path.resolve(realExt, '..'), 'scripts', 'transcribe.py') };
    presetInfo = findAudioPreset(fs);
    if (!presetInfo) { jobError('לא מצאתי preset ייצוא אודיו בהתקנת פרימייר', 'ספר לי על זה ואוסיף תמיכה בהתקנה שלך'); return; }
    for (const f of fs.readdirSync(os.tmpdir())) {
      if (/^freecap-\d+\.(wav|aac)$/.test(f)) { try { fs.unlinkSync(path.join(os.tmpdir(), f)); } catch (e) {} }
    }
    outPath = path.join(os.tmpdir(), 'freecap-' + Date.now() + '.' + presetInfo.ext);
  } catch (e) {
    jobError('הכנת התמלול נכשלה', String(e).slice(0, 160));
    return;
  }

  jobShow('מייצא את האודיו מהסיקוונס');
  jobIndeterminate('פרימייר מרנדר את טווח ה-in/out (בלי סימון: כל הסיקוונס). מה שמושתק לא ייכנס.');
  btnTranscribe.disabled = true;

  const esc = s => s.replace(/\\/g, '\\\\').replace(/"/g, '\\"');
  window.FC_CEP.evalScript('FC_exportSequenceAudio("' + esc(presetInfo.preset) + '","' + esc(outPath) + '")', res => {
    let info;
    try { info = JSON.parse(res); } catch { btnTranscribe.disabled = false; jobError('פרימייר החזיר תשובה לא צפויה', String(res).slice(0, 120)); return; }
    if (info.error === 'no_sequence') { btnTranscribe.disabled = false; jobError('אין סיקוונס פתוח', 'פתח סיקוונס ונסה שוב'); return; }
    if (info.error) { btnTranscribe.disabled = false; jobError('הייצוא מפרימייר נכשל', info.error); return; }
    let size = 0;
    try { size = node.fs.statSync(outPath).size; } catch (e) {}
    if (size < 1000) { btnTranscribe.disabled = false; jobError('הייצוא לא הפיק קובץ אודיו', String(info.result || '').slice(0, 120)); return; }

    const inPoint = info.inPoint || 0;
    audioEl.src = 'file://' + encodeURI(outPath);
    document.getElementById('media-name').textContent = 'אודיו מהטיימליין: ' + (info.sequence || '');

    const lang = document.getElementById('pp-lang').value;

    const applyWords = (words) => {
      btnTranscribe.disabled = false;
      if (!words.length) { jobError('לא נמצא דיבור באודיו של הסיקוונס', 'בדוק שטראק הקריינות לא מושתק ושה-in/out מכסה אותו'); return; }
      pushUndo();
      cues = words.map(w => ({ text: w.text, start: +(w.start + inPoint).toFixed(3), end: +(w.end + inPoint).toFixed(3) }));
      timeMap = makeOffsetTimeMap(inPoint);
      exportName = (info.sequence || 'captions') + ' - freecap';
      sel = anchor = 0;
      render();
      setSel(0, false);
      jobHide();
      toast('תומללו ' + cues.length + ' מילים מהאודיו של הטיימליין. M מאחד לשורות, Enter מתקן.', 5000);
    };

    // identical timeline audio (same language) transcribed before? reuse it
    let cacheFile = null;
    try {
      const md5 = node.crypto.createHash('md5').update(node.fs.readFileSync(outPath)).digest('hex');
      const cacheDir = node.path.join(node.os.homedir(), '.freecap-cache');
      node.fs.mkdirSync(cacheDir, { recursive: true });
      cacheFile = node.path.join(cacheDir, md5 + '.' + (lang || 'auto') + '.words.json');
      if (node.fs.existsSync(cacheFile)) {
        applyWords(JSON.parse(node.fs.readFileSync(cacheFile, 'utf8')));
        return;
      }
    } catch (e) {}

    jobShow('מתמלל את האודיו של הסיקוונס');
    jobIndeterminate('מכין את מנוע התמלול...');

    const cmd = 'python3 -u ' + shq(node.script) + ' ' + shq(outPath) + ' --progress' + (lang ? ' --language ' + lang : '');
    const child = node.cp.spawn('/bin/zsh', ['-lc', cmd]);
    ppChild = child;
    let errbuf = '', linebuf = '', duration = 0, resultPath = '';

    child.stdout.on('data', d => {
      linebuf += String(d);
      const lines = linebuf.split('\n');
      linebuf = lines.pop();
      for (const line of lines) {
        const m = line.match(/^FC (\w+)\s*(.*)$/);
        if (!m) continue;
        const kind = m[1], rest = m[2];
        if (kind === 'STAGE' && rest === 'model') jobIndeterminate('טוען את המודל. בהרצה הראשונה יש הורדה של כ-3GB, סבלנות.');
        else if (kind === 'STAGE' && rest === 'transcribe') jobIndeterminate('המודל נטען, מתחיל לתמלל...');
        else if (kind === 'DOWNLOAD') jobIndeterminate('מוריד את המודל: ירדו ' + rest + 'MB מתוך בערך 3,100 (קורה רק בפעם הראשונה)');
        else if (kind === 'DURATION') duration = parseFloat(rest) || 0;
        else if (kind === 'PROGRESS') {
          const parts = rest.split(' ');
          const pct = +parts[0], at = +parts[1];
          jobProgress(pct, duration ? ('תומלל ' + fmtClock(at) + ' מתוך ' + fmtClock(duration)) : (pct + '%'));
        }
        else if (kind === 'RESULT') resultPath = rest;
      }
    });

    child.stderr.on('data', d => {
      errbuf += d;
      const m = String(d).match(/(\d{1,3})%/);
      if (m) jobDetail.textContent = 'מוריד את המודל... ' + m[1] + '% (קורה רק בפעם הראשונה)';
    });

    child.on('error', e => {
      ppChild = null;
      btnTranscribe.disabled = false;
      jobError('לא הצלחתי להריץ את התמלול', String(e).slice(0, 150));
    });

    child.on('close', code => {
      if (ppChild !== child) return; // canceled by the user
      ppChild = null;
      if (code !== 0) {
        btnTranscribe.disabled = false;
        const fe = friendlyError(code, errbuf);
        jobError(fe[0], fe[1]);
        return;
      }
      const jsonPath = resultPath || outPath.replace(/\.[^.\/]+$/, '') + '.words.json';
      try {
        const words = JSON.parse(node.fs.readFileSync(jsonPath, 'utf8'));
        if (cacheFile) { try { node.fs.copyFileSync(jsonPath, cacheFile); } catch (e) {} }
        applyWords(words);
      } catch (e) {
        btnTranscribe.disabled = false;
        jobError('התמלול הסתיים אבל קובץ התוצאה חסר', jsonPath);
      }
    });
  });
});

document.getElementById('pp-send').addEventListener('click', () => {
  if (!PP) { toast('הכפתור הזה עובד רק בתוך פרימייר', 3000); return; }
  if (!cues.length) { toast('אין כתוביות לשלוח, קודם תמלל או טען קובץ', 3000); return; }
  const fs = window.FC_CEP.nodeRequire('fs');
  const os = window.FC_CEP.nodeRequire('os');
  const path = window.FC_CEP.nodeRequire('path');
  const out = cues.map((c, i) => {
    const s = Math.max(0, c.start + offSec());
    const e = Math.max(s + 0.05, c.end + offSec());
    return (i + 1) + '\n' + ts(s) + ' --> ' + ts(e) + '\n' + c.text + '\n';
  }).join('\n');
  const srtPath = path.join(os.tmpdir(), exportName.replace(/[\/:*?"<>|]/g, '-') + '.srt');
  try {
    fs.writeFileSync(srtPath, out, 'utf8');
  } catch (e) { jobError('כתיבת ה-SRT נכשלה', String(e).slice(0, 150)); return; }
  const arg = srtPath.replace(/\\/g, '\\\\').replace(/"/g, '\\"');
  window.FC_CEP.evalScript('FC_importFile("' + arg + '")', res => {
    let r; try { r = JSON.parse(res); } catch { r = {}; }
    if (r.ok) toast('ה-SRT יובא לחלון הפרויקט. גרור אותו לסיקוונס ופרימייר יפתח טראק כתוביות.', 6000);
    else jobError('הייבוא לפרויקט נכשל', r.error || String(res).slice(0, 120));
  });
});

// ---- environment self-check on panel open ----
if (PP) {
  try {
    const cp = window.FC_CEP.nodeRequire('child_process');
    const check = cp.spawn('/bin/zsh', ['-lc',
      'command -v python3 >/dev/null || { echo NO_PY; exit 0; }; ' +
      'python3 -c "import faster_whisper" 2>/dev/null && echo READY || echo NO_FW']);
    let out = '';
    check.stdout.on('data', d => out += d);
    check.on('close', () => {
      out = out.trim();
      if (out === 'NO_PY') jobError('לא נמצא Python במחשב', 'התקן מ-python.org, ואז בטרמינל: pip3 install faster-whisper');
      else if (out === 'NO_FW') jobError('חסרה ספריית התמלול', 'פתח טרמינל והרץ: pip3 install faster-whisper');
      // READY: stay quiet, everything works
    });
    check.on('error', e => jobError('לא מצליח להריץ פקודות מקומיות', String(e).slice(0, 120)));
  } catch (e) {
    jobError('Node לא פעיל בפאנל הזה', 'תקלת סביבה של CEP, לא שלך. ספר לי ואעבור למסלול חלופי.');
  }
}

render();
setSel(0, false);
'''

ANCHOR = "render();\nsetSel(0, false);\n</script>"

assert html.count(ANCHOR) == 1, "end-of-script anchor not found"
html = html.replace(ANCHOR, CEP_LOGIC + "</script>")

for old, new in REPLACEMENTS:
    assert html.count(old) == 1, "pattern not found or ambiguous: " + old[:60]
    html = html.replace(old, new)

DST.write_text(html, encoding="utf-8")
print("panel rebuilt:", DST)
