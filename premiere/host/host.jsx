// FreeCap - ExtendScript bridge for Premiere Pro (ES3, runs inside Premiere)

function FC_esc(s) {
    return String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"');
}

// Returns JSON: the audio clips as they sit on the timeline, with their
// position (start), source range (inPoint/outPoint) and media path, so the
// panel can map transcribed words to real sequence time - respecting trims,
// moves and gaps. Selection wins; then targeted audio tracks; then the first
// audio track that has clips.
function FC_getSequenceClips() {
    try {
        var seq = app.project.activeSequence;
        if (!seq) return '{"error":"no_sequence"}';
        var clips = [];

        function push(clip) {
            if (!clip || !clip.projectItem || !clip.projectItem.getMediaPath) return;
            var p = clip.projectItem.getMediaPath();
            if (!p) return;
            clips.push('{"path":"' + FC_esc(p) + '"' +
                ',"start":' + clip.start.seconds.toFixed(3) +
                ',"inPoint":' + clip.inPoint.seconds.toFixed(3) +
                ',"outPoint":' + clip.outPoint.seconds.toFixed(3) + '}');
        }

        var i, t, c, track;
        var sel = seq.getSelection();
        for (i = 0; i < sel.length; i++) {
            if (sel[i] && sel[i].mediaType === 'Audio') push(sel[i]);
        }

        if (clips.length === 0) {
            var anyTargeted = false;
            for (t = 0; t < seq.audioTracks.numTracks; t++) {
                track = seq.audioTracks[t];
                var targeted = false;
                try { targeted = track.isTargeted(); } catch (e2) {}
                if (targeted && track.clips.numItems > 0) {
                    for (c = 0; c < track.clips.numItems; c++) push(track.clips[c]);
                    anyTargeted = true;
                }
            }
            if (!anyTargeted) {
                for (t = 0; t < seq.audioTracks.numTracks && clips.length === 0; t++) {
                    track = seq.audioTracks[t];
                    for (c = 0; c < track.clips.numItems; c++) push(track.clips[c]);
                }
            }
        }

        if (clips.length === 0) return '{"error":"no_clips"}';
        return '{"sequence":"' + FC_esc(seq.name) + '","clips":[' + clips.join(',') + ']}';
    } catch (e) {
        return '{"error":"' + FC_esc(e.toString()) + '"}';
    }
}

// Renders the sequence audio (in/out range; entire sequence when no in/out
// is set) to outPath using the given export preset. This is the mix as you
// hear it: trims, moves, gaps, speed changes, mutes - everything included.
function FC_exportSequenceAudio(presetPath, outPath) {
    try {
        var seq = app.project.activeSequence;
        if (!seq) return '{"error":"no_sequence"}';
        var inSec = 0;
        try {
            inSec = seq.getInPointAsTime().seconds;
        } catch (e1) {
            try { inSec = parseFloat(seq.getInPoint()) || 0; } catch (e2) {}
        }
        var r = seq.exportAsMediaDirect(outPath, presetPath, 1); // 1 = in/out range
        return '{"ok":true,"result":"' + FC_esc(String(r)) + '","inPoint":' + inSec.toFixed(3) +
               ',"sequence":"' + FC_esc(seq.name) + '"}';
    } catch (e) {
        return '{"error":"' + FC_esc(e.toString()) + '"}';
    }
}

// Imports a file (the exported SRT) into the project panel.
function FC_importFile(path) {
    try {
        var ok = app.project.importFiles([path], true, app.project.getInsertionBin(), false);
        return ok ? '{"ok":true}' : '{"error":"import returned false"}';
    } catch (e) {
        return '{"error":"' + FC_esc(e.toString()) + '"}';
    }
}
