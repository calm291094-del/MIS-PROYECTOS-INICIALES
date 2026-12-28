// ═══════════════════════════════════════════════════════════════════
//  ORTOGRAFÍA DEL TRANSCRIPTOR v1.4 — el diccionario que señala errores
//  Portado de Ania v7.33 (misma técnica y licencias):
//   · algoritmo de Peter Norvig (dominio público) + idea SymSpell (MIT)
//   · léxico base: 1461 palabras de FrequencyWords (CC-BY-SA-4.0,
//     OpenSubtitles2016) en ania-lexico.js + vocabulario cubano
//   · pares de confusión estilo LanguageTool (LGPL)
//  Señala: ortografía con sugerencias, palabras repetidas, espacios
//  dobles, mayúscula inicial, punto final y confusas. Aprende palabras.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  var CLAVE = 'trans_orto_vocab';
  var LETRAS = 'abcdefghijklmnopqrstuvwxyzáéíóúüñ';
  var base = null;
  var mias = [];
  try { mias = JSON.parse(localStorage.getItem(CLAVE) || '[]'); } catch (e) { mias = []; }
  if (!Object.prototype.toString.call(mias).match('Array')) mias = [];

  function diccionario() {
    if (!base) {
      base = new Set();
      if (window.ANIA_LEXICO_BASE && typeof window.ANIA_LEXICO_BASE.split === 'function') {
        window.ANIA_LEXICO_BASE.split(/\s+/).forEach(function (w) { if (w) base.add(w); });
      }
      mias.forEach(function (w) { base.add(w); });
    }
    return base;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function aprende(palabra) {
    var p = String(palabra || '').toLowerCase().trim().replace(/[.,;:¡!¿?"]/g, '');
    if (!p || p.length < 2 || p.length > 24 || !/^[a-záéíóúüñ]+$/.test(p)) {
      return 'Esa palabra no se puede aprender: usa letras (2–24).';
    }
    if (diccionario().has(p) && !mias.includes(p)) mias.push(p);
    else if (!diccionario().has(p)) { mias.push(p); diccionario().add(p); }
    else return 'Ya la sé: "' + p + '" está en mi vocabulario.';
    try { localStorage.setItem(CLAVE, JSON.stringify(mias)); } catch (e) { }
    return '✓ Aprendí "' + p + '" (' + mias.length + ' palabras tuyas guardadas). No la volveré a señalar.';
  }

  // ── candidatos de Norvig ──
  function edits1(p) {
    var out = new Set(), i, a, b, c;
    for (i = 0; i <= p.length; i++) {
      a = p.slice(0, i); b = p.slice(i);
      if (b) out.add(a + b.slice(1));
      if (b.length > 1) out.add(a + b[1] + b[0] + b.slice(2));
      if (b) for (c of LETRAS) out.add(a + c + b.slice(1));
      for (c of LETRAS) out.add(a + c + b);
    }
    return out;
  }
  function conocidos(cands) {
    var d = diccionario(), res = [];
    cands.forEach(function (c) { if (d.has(c) && c.length >= 2) res.push(c); });
    return res;
  }
  function sugerencias(p) {
    var d = diccionario();
    if (d.has(p)) return [];
    var c = conocidos(edits1(p));
    if (!c.length) {
      var e1 = edits1(p), e2 = new Set();
      e1.forEach(function (x) {
        if (x[0] !== p[0]) return;
        edits1(x).forEach(function (y) { e2.add(y); });
      });
      c = conocidos(e2);
    }
    c.sort(function (a, b) { return a.length - b.length; });
    return c.slice(0, 4);
  }

  // ── pares de confusión ──
  var CONFUSAS = [
    { re: /\bhaber\b(?=\s+(si|que|de|visto|estado))/i, msg: '¿"haber" o "a ver"? Para "vamos a comprobar" es "a ver".' },
    { re: /\baver\b/i, msg: '"aver" no existe: es "a ver" (comprobar) o "haber" (verbo).' },
    { re: /\btubo\b(?=\s+(que|de|mucho|poco))/i, msg: '¿"tubo" (de plomería) o "tuvo" (verbo tener)?' },
    { re: /\bsino\b(?=\s+(que|está|es))/i, msg: '¿"sino que" o "si no" (condición)?' },
    { re: /\bvalla\b(?=\s+(a|para))/i, msg: '¿"valla" (cerca) o "vaya" (verbo ir)?' },
    { re: /\becho\b(?=\s+(de menos|a|en))/i, msg: '¿"echo" (verbo echar) o "hecho" (participio)?' },
    { re: /\baser\b/i, msg: '"aser" no existe: es "hacer" o "asir".' },
    { re: /\b[a-z]*cion\b/i, msg: 'Las terminaciones son "-ción": atención, canción, información.' },
    { re: /\bmas\b(?!\s+de)/i, msg: 'Sin tilde "mas" significa "pero". Si comparas cantidad, es "más".' }
  ];

  // ── análisis ──
  function revisa(texto) {
    var t = String(texto || ''), hallazgos = [];
    var partes = t.split(/(\s+)/), pos = 0, i, pieza, inicio, limpia;
    for (i = 0; i < partes.length; i++) {
      pieza = partes[i]; inicio = pos; pos += pieza.length;
      if (!pieza || /^\s+$/.test(pieza)) continue;
      limpia = pieza.replace(/[.,;:¡!¿?"()]/g, '').toLowerCase();
      if (!limpia || limpia.length < 3) continue;
      if (/^[a-záéíóúüñ]+$/.test(limpia) && !diccionario().has(limpia)) {
        hallazgos.push({ tipo: 'ortografía', inicio: inicio, fin: inicio + pieza.length,
          palabra: limpia, sugerencias: sugerencias(limpia) });
      }
    }
    var m, re2 = /\b([a-záéíóúüñ]{2,12})\s+\1\b/gi;
    while ((m = re2.exec(t.toLowerCase())) !== null) {
      hallazgos.push({ tipo: 'duplicada', inicio: m.index, fin: m.index + m[0].length,
        palabra: m[0], msg: 'Palabra repetida: "' + m[1] + ' ' + m[1] + '".' });
    }
    var idx = t.indexOf('  ');
    if (idx >= 0) hallazgos.push({ tipo: 'espacios', inicio: idx, fin: idx + 2,
      palabra: '  ', msg: 'Espacios dobles.' });
    CONFUSAS.forEach(function (c) {
      var mm = t.match(c.re);
      if (mm) hallazgos.push({ tipo: 'confusa', inicio: mm.index, fin: mm.index + mm[0].length,
        palabra: mm[0], msg: c.msg });
    });
    var primer = t.replace(/^\s+/, '')[0];
    if (primer && /[a-záéíóúñ]/.test(primer)) {
      hallazgos.push({ tipo: 'mayúscula', inicio: 0, fin: 1, palabra: primer,
        msg: 'La primera palabra debería empezar con mayúscula.' });
    }
    var fin = t.replace(/\s+$/, '');
    if (fin.length > 12 && !/[.!?…]$/.test(fin)) {
      hallazgos.push({ tipo: 'puntuación', inicio: fin.length - 1, fin: fin.length,
        palabra: fin.slice(-6), msg: 'Falta el punto final.' });
    }
    return hallazgos;
  }

  function aplica(texto, h) {
    var r = String(texto || '');
    if (h.tipo === 'ortografía' && h.sugerencias && h.sugerencias.length) {
      r = r.slice(0, h.inicio) + h.sugerencias[0] + r.slice(h.fin);
    } else if (h.tipo === 'duplicada') {
      r = r.slice(0, h.inicio) + h.palabra.split(/\s+/)[0] + r.slice(h.fin);
    } else if (h.tipo === 'espacios') {
      r = r.slice(0, h.inicio) + ' ' + r.slice(h.fin);
    } else if (h.tipo === 'mayúscula') {
      r = r.charAt(h.inicio).toUpperCase() + r.slice(h.inicio + 1);
    } else if (h.tipo === 'puntuación') {
      r = r.replace(/\s+$/, '') + '.';
    }
    return r;
  }
  function aplicaTodo(texto) {
    var t = String(texto || '');
    var hs = revisa(t).sort(function (a, b) { return b.inicio - a.inicio; });
    hs.forEach(function (h) {
      if (h.tipo === 'ortografía' && (!h.sugerencias || !h.sugerencias.length)) return;
      if (h.tipo === 'confusa') return;
      t = aplica(t, h);
    });
    return t;
  }
  function informe(texto) {
    var hs = revisa(texto);
    if (!hs.length) return '✍ Revisión limpia: sin errores (' + diccionario().size + ' palabras en mi vocabulario).';
    var s = '✍ ' + hs.length + ' detalle' + (hs.length > 1 ? 's' : '') + ' encontrado' + (hs.length > 1 ? 's' : '') + ':';
    var iconos = { ortografía: '🔤', duplicada: '⧉', espacios: '␣', confusa: '🤔', 'mayúscula': '🅰', 'puntuación': '❗' };
    hs.slice(0, 8).forEach(function (h) {
      s += '\n· ' + (iconos[h.tipo] || '•') + ' [' + h.tipo + '] "' + (h.palabra || '') + '"' +
        (h.msg ? ' — ' + h.msg : '') +
        (h.sugerencias && h.sugerencias.length ? ' → ¿' + h.sugerencias.slice(0, 3).join(', ') + '?' : '');
    });
    if (hs.length > 8) s += '\n… y ' + (hs.length - 8) + ' más.';
    return s;
  }

  // ── panel bajo el editor ──
  function revisaEditor() {
    var ed = document.getElementById('editor');
    if (!ed || !ed.value.trim()) return;
    var hs = revisa(ed.value);
    var panel = document.getElementById('panelRevision');
    if (!panel) return;
    if (!hs.length) {
      panel.innerHTML = '<div style="background:rgba(67,232,149,.08);border-radius:10px;padding:8px 10px;font-size:12.5px;color:#43e895">✍ Revisión limpia — sin errores (' + diccionario().size + ' palabras en vocabulario + ' + mias.length + ' aprendidas).</div>';
      return;
    }
    var h = '<div style="background:rgba(255,176,32,.08);border-radius:10px;padding:8px 10px;font-size:12.5px">' +
      '<b style="color:#ffb020">✍ ' + hs.length + ' detalle(s) detectado(s)</b>';
    hs.slice(0, 6).forEach(function (x) {
      var sug = x.sugerencias && x.sugerencias.length
        ? ' <button class="btn mini" data-orto-fix style="padding:2px 8px;font-size:11px">→ ' + esc(x.sugerencias[0]) + '</button>'
        : '';
      h += '<div style="margin-top:5px;color:#b9c5e8"><b>' + x.tipo.toUpperCase() + '</b> ' +
        esc((x.palabra || '').slice(0, 22)) + (x.msg ? ' — ' + esc(x.msg) : '') + sug + '</div>';
    });
    h += '<div style="display:flex;gap:6px;margin-top:8px;flex-wrap:wrap">' +
      '<button class="btn mini principal" id="trCorrigeTodo">corregir lo automático</button>' +
      '<button class="btn mini" id="trAprende">aprender palabra</button>' +
      '<button class="btn mini" id="trCierraPanel">cerrar</button></div></div>';
    panel.innerHTML = h;
    var fixes = hs.filter(function (x) { return x.tipo === 'ortografía' && x.sugerencias && x.sugerencias.length; });
    panel.querySelectorAll('[data-orto-fix]').forEach(function (b, i) {
      b.onclick = function () {
        var hh = revisa(ed.value).filter(function (x) {
          return x.tipo === 'ortografía' && x.sugerencias && x.sugerencias.length;
        });
        if (hh[i]) { ed.value = aplica(ed.value, hh[i]); revisaEditor(); }
      };
    });
    var ct = document.getElementById('trCorrigeTodo');
    if (ct) ct.onclick = function () { ed.value = aplicaTodo(ed.value); revisaEditor(); };
    var ap = document.getElementById('trAprende');
    if (ap) ap.onclick = function () {
      var w = prompt('Palabra que debo aprender:');
      if (w) { msg(aprende(w)); revisaEditor(); }
    };
    var cc = document.getElementById('trCierraPanel');
    if (cc) cc.onclick = function () { panel.innerHTML = ''; };
  }
  function msg(t) {
    var e = document.getElementById('estado');
    if (e) e.textContent = t;
  }

  window.ANIA_ORTO = { revisa: revisa, aplica: aplica, aplicaTodo: aplicaTodo,
    informe: informe, aprende: aprende, revisaEditor: revisaEditor,
    vocabulario: function () { return diccionario().size; },
    mias: function () { return mias; } };
})();
