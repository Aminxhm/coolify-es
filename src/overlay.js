/* Traducción al español de España del panel de Coolify (capa no oficial). */
(function () {
  if (window.__coolifyEs) return;
  window.__coolifyEs = true;
  var D = /*DATA*/null;
  var E = new Map(Object.entries(D.e));
  var S = new Map(Object.entries(D.s || {}));
  var P = D.p.map(function (p) { return { r: new RegExp('^' + p[0] + '$'), t: p[1], l: p[2] }; });
  var cache = new Map();
  var doneText = new WeakMap(), doneAttr = new WeakMap();
  var SKIP = { SCRIPT: 1, STYLE: 1, CODE: 1, PRE: 1, TEXTAREA: 1, NOSCRIPT: 1, KBD: 1, SAMP: 1 };
  var ATTRS = ['placeholder', 'title', 'aria-label', 'alt', 'data-tip', 'data-tooltip'];

  function tr(s) {
    if (cache.has(s)) return cache.get(s);
    var r = E.get(s);
    if (r === undefined) {
      r = null;
      for (var i = 0; i < P.length; i++) {
        var p = P[i];
        if (p.l && s.indexOf(p.l) < 0) continue;
        var m = p.r.exec(s);
        if (m) {
          r = p.t.replace(/\$(\d+)/g, function (_, n) {
            var g = m[+n] || '';
            var x = E.get(g);
            if (x === undefined) x = S.get(g);
            if (x === undefined && g !== s) x = tr(g);
            return x !== undefined && x !== null ? x : g;
          });
          break;
        }
      }
    }
    if (cache.size > 20000) cache.clear();
    cache.set(s, r);
    return r;
  }

  function norm(v) { return v.replace(/\s+/g, ' ').trim(); }

  function skipEl(el) {
    for (var e = el; e && e.nodeType === 1; e = e.parentNode) {
      if (SKIP[e.tagName]) return true;
      if (e.isContentEditable) return true;
      var c = e.classList;
      if (c && (c.contains('monaco-editor') || c.contains('xterm') || c.contains('cm-editor'))) return true;
      if (e.hasAttribute && e.hasAttribute('data-no-translate')) return true;
    }
    return false;
  }

  function doText(n) {
    var v = n.nodeValue;
    if (!v || !/[A-Za-z]{2}/.test(v)) return;
    if (doneText.get(n) === v) return; // ya lo tradujimos nosotros
    var k = norm(v);
    if (k.length < 2) return;
    var t = tr(k);
    if (t === null || t === k) return;
    if (skipEl(n.parentNode)) return;
    var lead = v.match(/^\s*/)[0], trail = v.match(/\s*$/)[0];
    var nv = lead + t + trail;
    doneText.set(n, nv);
    n.nodeValue = nv;
  }

  function doAttrs(el) {
    for (var i = 0; i < ATTRS.length; i++) {
      var a = ATTRS[i];
      var v = el.getAttribute(a);
      if (!v) continue;
      var d = doneAttr.get(el);
      if (d && d[a] === v) continue;
      var t = tr(norm(v));
      if (t !== null && t !== v) { if (!d) { d = {}; doneAttr.set(el, d); } d[a] = t; el.setAttribute(a, t); }
    }
    if (el.tagName === 'INPUT' && /^(button|submit|reset)$/i.test(el.type) && el.value) {
      var tv = tr(norm(el.value));
      if (tv !== null) el.value = tv;
    }
  }

  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { doText(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
    if (root.nodeType === 1) { if (SKIP[root.tagName]) return; doAttrs(root); }
    var w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (n.nodeType === 1 && SKIP[n.tagName]) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) doText(n); else doAttrs(n);
    }
  }

  var queue = new Set(), scheduled = false;
  function flush() {
    scheduled = false;
    var q = Array.from(queue); queue.clear();
    for (var i = 0; i < q.length; i++) if (q[i].isConnected) walk(q[i]);
    if (document.title) { var t = tr(norm(document.title)); if (t) document.title = t; }
  }
  function enqueue(n) {
    queue.add(n);
    if (!scheduled) { scheduled = true; (window.queueMicrotask || setTimeout)(flush); }
  }

  var mo = new MutationObserver(function (ms) {
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i];
      if (m.type === 'childList') {
        for (var j = 0; j < m.addedNodes.length; j++) enqueue(m.addedNodes[j]);
      } else if (m.type === 'characterData') {
        enqueue(m.target);
      } else if (m.type === 'attributes') {
        enqueue(m.target.nodeType === 1 ? m.target : m.target.parentNode);
      }
    }
  });

  function start() {
    document.documentElement.setAttribute('lang', 'es');
    walk(document.documentElement);
    if (document.title) { var t = tr(norm(document.title)); if (t) document.title = t; }
    mo.observe(document.documentElement, {
      childList: true, subtree: true, characterData: true,
      attributes: true, attributeFilter: ATTRS.concat(['value'])
    });
  }
  // Traduce mientras se carga el HTML y vuelve a pasar al terminar
  start();
  document.addEventListener('DOMContentLoaded', function () { walk(document.body); });
  document.addEventListener('livewire:navigated', function () {
    document.documentElement.setAttribute('lang', 'es');
    walk(document.documentElement);
  });
  window.coolifyEs = { tr: tr, walk: walk };
})();
