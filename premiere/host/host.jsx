// FreeCap - ExtendScript bridge for Premiere Pro (ES3, runs inside Premiere)

function FC_esc(s) {
    return String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"');
}

// Returns JSON: media file paths from the active sequence.
// Timeline selection wins; otherwise every unique file on the audio tracks.
function FC_getSequenceMedia() {
    try {
        var seq = app.project.activeSequence;
        if (!seq) return '{"error":"no_sequence"}';
        var paths = [];
        var seen = {};
        var i, clip, p;

        var sel = seq.getSelection();
        for (i = 0; i < sel.length; i++) {
            clip = sel[i];
            if (clip && clip.projectItem && clip.projectItem.getMediaPath) {
                p = clip.projectItem.getMediaPath();
                if (p && !seen[p]) { seen[p] = 1; paths.push(p); }
            }
        }

        if (paths.length === 0) {
            for (var t = 0; t < seq.audioTracks.numTracks; t++) {
                var track = seq.audioTracks[t];
                for (var c = 0; c < track.clips.numItems; c++) {
                    clip = track.clips[c];
                    if (clip && clip.projectItem && clip.projectItem.getMediaPath) {
                        p = clip.projectItem.getMediaPath();
                        if (p && !seen[p]) { seen[p] = 1; paths.push(p); }
                    }
                }
            }
        }

        var out = '{"sequence":"' + FC_esc(seq.name) + '","paths":[';
        for (i = 0; i < paths.length; i++) {
            out += (i ? ',' : '') + '"' + FC_esc(paths[i]) + '"';
        }
        out += ']}';
        return out;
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
