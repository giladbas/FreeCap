// FreeCap - minimal CEP glue. When opened in a normal browser (no Premiere),
// FC_CEP.available is false and the Premiere buttons explain themselves.
window.FC_CEP = {
  available: typeof window.__adobe_cep__ !== 'undefined',

  evalScript: function (script, cb) {
    window.__adobe_cep__.evalScript(script, cb || function () {});
  },

  extensionPath: function () {
    // some CEP hosts return a file:// URI, others a plain path - normalize
    var p = decodeURI(window.__adobe_cep__.getSystemPath('extension'));
    return p.replace(/^file:\/\//, '');
  },

  nodeRequire: function (mod) {
    if (window.cep_node && window.cep_node.require) return window.cep_node.require(mod);
    if (typeof require !== 'undefined') return require(mod);
    throw new Error('Node.js is not enabled in this CEP host');
  }
};

// CEP forwards key events to the host app unless the panel declares interest
// in them, so without this every shortcut lands in Premiere and macOS beeps.
// keyCode here is the OS virtual key code (positional, so Hebrew layout maps
// to the same codes). Typing inside text inputs is unaffected either way.
(function () {
  if (!window.FC_CEP.available || !window.__adobe_cep__.registerKeyEventsInterest) return;
  var mac = navigator.platform.indexOf('Mac') === 0;
  var K = mac
    ? { up: 126, down: 125, left: 123, right: 124, enter: 36, space: 49, backspace: 51, del: 117, esc: 53, m: 46, s: 1, p: 35, z: 6 }
    : { up: 38, down: 40, left: 37, right: 39, enter: 13, space: 32, backspace: 8, del: 46, esc: 27, m: 77, s: 83, p: 80, z: 90 };
  var undoMod = mac ? 'metaKey' : 'ctrlKey';
  var interest = [];
  function add(code, mods) {
    var e = { keyCode: code };
    (mods || []).forEach(function (m) { e[m] = true; });
    interest.push(e);
  }
  [K.up, K.down].forEach(function (c) { add(c); add(c, ['shiftKey']); });          // navigate + range select
  [K.left, K.right].forEach(function (c) { add(c, ['altKey']); add(c, ['altKey', 'shiftKey']); }); // nudge timing
  [K.enter, K.space, K.backspace, K.del, K.esc, K.m, K.s, K.p].forEach(function (c) { add(c); });
  add(K.z, [undoMod]); add(K.z, [undoMod, 'shiftKey']);                            // undo / redo
  add(K.s, [undoMod]);                                                             // export SRT
  window.__adobe_cep__.registerKeyEventsInterest(JSON.stringify(interest));
})();
