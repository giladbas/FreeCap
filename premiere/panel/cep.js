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
