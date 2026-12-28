// ═══════════════════════════════════════════════════════════════════
//  ANIA ORTOGRAFÍA v1.0 (v7.33) — CORRECTOR QUE SEÑALA ERRORES
//  Investigación aplicada (repositorios libres):
//   · algoritmo de Peter Norvig ("How to Write a Spelling Corrector",
//     dominio público) + ideas de SymSpell (wolfgarbe/symspell, MIT)
//   · léxico base: 1461 palabras de frecuencia de hermitdave/
//     FrequencyWords (CC-BY-SA-4.0, fuente OpenSubtitles2016)
//     + vocabulario cubano/tecnológico/personal de la suite
//   · pares de confusión estilo LanguageTool (languagetool-org,
//     LGPL): haber/a ver, ay/hay/ahí, e/he, sino/si no, vaya/valla...
//  Señala en las transcripciones: ortografía, palabras repetidas,
//  espacios dobles, mayúscula inicial, puntuación final y confusas.
//  Aprende palabras nuevas tuyas y funciona 100% offline.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_orto_vocab';
  const LETRAS = 'abcdefghijklmnopqrstuvwxyzáéíóúüñ';
  let base = null;      // Set del léxico base (de ania-lexico.js)
  let mias = [];        // palabras aprendidas del usuario
  try { mias = JSON.parse(localStorage.getItem(CLAVE) || '[]'); } catch (e) { mias = []; }
  if (!Array.isArray(mias)) mias = [];

  function diccionario() {
    if (!base) {
      base = new Set();
      if (window.ANIA_LEXICO_BASE && typeof window.ANIA_LEXICO_BASE.split === 'function') {
        window.ANIA_LEXICO_BASE.split(/\s+/).forEach(w => { if (w) base.add(w); });
      }
      mias.forEach(w => base.add(w));
    }
    return base;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  function aprende(palabra) {
    const p = String(palabra || '').toLowerCase().trim().replace(/[.,;:¡!¿?"]/g, '');
    if (!p || p.length < 2 || p.length > 24 || !/^[a-záéíóúüñ]+$/.test(p)) {
      return 'Esa palabra no se puede aprender: usa letras (2–24).';
    }
    if (diccionario().has(p)) {
      if (base.has(p) && mias.includes(p)) return 'Ya la sé: "' + p + '" está en mi vocabulario.';
      if (!mias.includes(p)) mias.push(p);
    } else {
      mias.push(p);
      diccionario().add(p);
    }
    try { localStorage.setItem(CLAVE, JSON.stringify(mias)); } catch (e) {}
    return '✓ Aprendí "' + p + '" (' + mias.length + ' palabras tuyas guardadas). No la volveré a señalar.';
  }

  // ── generación de candidatos (Norvig) ──
  function edits1(p) {
    const out = new Set();
    for (let i = 0; i <= p.length; i++) {
      const a = p.slice(0, i), b = p.slice(i);
      if (b) out.add(a + b.slice(1));                          // borrado
      if (b.length > 1) out.add(a + b[1] + b[0] + b.slice(2)); // transposición
      if (b) for (const c of LETRAS) out.add(a + c + b.slice(1)); // sustitución
      for (const c of LETRAS) out.add(a + c + b);              // inserción
    }
    return out;
  }
  function conocidos(cands) {
    const d = diccionario();
    const res = [];
    for (const c of cands) {
      if (d.has(c) && c.length >= 2) res.push(c);
    }
    return res;
  }
  function sugerencias(p) {
    const d = diccionario();
    if (d.has(p)) return [];
    let c = conocidos(edits1(p));
    if (!c.length) {
      // edits2 con filtro de primera letra (rápido y suficiente)
      const e1 = edits1(p);
      const e2 = new Set();
      for (const x of e1) {
        if (x[0] !== p[0]) continue;
        for (const y of edits1(x)) e2.add(y);
      }
      c = conocidos(e2);
    }
    c.sort((a, b) => a.length - b.length);
    return c.slice(0, 4);
  }

  // ── pares de confusión clásicos (estilo LanguageTool) ──
  const CONFUSAS = [
    { mal: 'haber a ver', re: /\bhaber\b(?=\s+(si|que|de|visto|estado))/i, msg: '¿"haber" o "a ver"? Para "vamos a comprobar" es "a ver".' },
    { mal: 'a ver haber', re: /\baver\b/i, msg: '"aver" no existe: es "a ver" (comprobar) o "haber" (verbo).' },
    { mal: 'ay', re: /\bay\b(?!\s*hay)/i, msg: '¿"ay" (exclamación), "hay" (verbo haber) o "ahí" (lugar)?' },
    { mal: 'tubo', re: /\btubo\b(?=\s+(que|de|mucho|poco))/i, msg: '¿"tubo" (de plomería) o "tuvo" (verbo tener)?' },
    { mal: 'sino', re: /\bsino\b(?=\s+(que|está|es))/i, msg: '¿"sino que" o "si no" (condición)?' },
    { mal: 'valla', re: /\bvalla\b(?=\s+(a|para))/i, msg: '¿"valla" (cerca) o "vaya" (verbo ir)?' },
    { mal: 'echo', re: /\becho\b(?=\s+(de menos|a|en))/i, msg: '¿"echo" (verbo echar) o "hecho" (participio)?' },
    { mal: 'aser', re: /\baser\b/i, msg: '"aser" no existe: es "hacer" o "asir".' },
    { mal: 'cexion', re: /\b[a-z]*cion\b/i, msg: 'Las terminaciones son "-ción": atención, canción, información.' },
    { mal: 'mas', re: /\bmas\b(?!\s+de)/i, msg: 'Sin tilde "mas" significa "pero". Si comparas cantidad, es "más".' },
    { mal: 'si', re: /\bsi\b(?=\s+(es|era|quieres|puedes))/i, msg: '¿"si" (condición) o "sí" (afirmación)?' },
    { mal: 'que', re: /\bque\b\s+\bque\b/i, msg: 'Repetido doble "que que".' }
  ];

  // ── análisis completo de un texto ──
  function revisa(texto) {
    const t = String(texto || '');
    const hallazgos = [];
    const partes = t.split(/(\s+)/);   // conserva espacios para editar exacto
    let pos = 0;
    for (let i = 0; i < partes.length; i++) {
      const pieza = partes[i];
      const inicio = pos;
      pos += pieza.length;
      if (!pieza || /^\s+$/.test(pieza)) continue;
      const limpia = pieza.replace(/[.,;:¡!¿?"()]/g, '').toLowerCase();
      if (!limpia || limpia.length < 2) continue;
      if (/^[a-záéíóúüñ]+$/.test(limpia) && !diccionario().has(limpia) &&
          limpia.length >= 3) {
        hallazgos.push({
          tipo: 'ortografía', inicio, fin: inicio + pieza.length,
          palabra: pieza.replace(/[.,;:¡!¿?"()]/g, ''),
          texto: pieza, sugerencias: sugerencias(limpia)
        });
      }
    }
    // duplicadas
    const norm = t.toLowerCase();
    let m, re2 = /\b([a-záéíóúüñ]{2,12})\s+\1\b/gi;
    while ((m = re2.exec(norm)) !== null) {
      hallazgos.push({ tipo: 'duplicada', inicio: m.index, fin: m.index + m[0].length,
        palabra: m[0], msg: 'Palabra repetida: "' + m[1] + ' ' + m[1] + '".' });
    }
    // espacios dobles
    let idx = t.indexOf('  ');
    if (idx >= 0) hallazgos.push({ tipo: 'espacios', inicio: idx, fin: idx + 2,
      palabra: '  ', msg: 'Espacios dobles.' });
    // confusas
    for (const c of CONFUSAS) {
      const mm = t.match(c.re);
      if (mm) hallazgos.push({ tipo: 'confusa', inicio: mm.index, fin: mm.index + mm[0].length,
        palabra: mm[0], msg: c.msg });
    }
    // mayúscula inicial
    const primer = t.replace(/^\s+/, '')[0];
    if (primer && /[a-záéíóúñ]/.test(primer)) {
      hallazgos.push({ tipo: 'mayúscula', inicio: 0, fin: t.length - t.replace(/^\s+/, '').length + 1,
        palabra: primer, msg: 'La primera palabra debería empezar con mayúscula.' });
    }
    // puntuación final
    const fin = t.replace(/\s+$/, '');
    if (fin.length > 12 && !/[.!?…]$/.test(fin)) {
      hallazgos.push({ tipo: 'puntuación', inicio: fin.length - 1, fin: fin.length,
        palabra: fin.slice(-6), msg: 'Falta el punto final.' });
    }
    return hallazgos;
  }

  function aplica(texto, h) {
    let r = String(texto || '');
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
    let t = String(texto || '');
    // orden seguro: puntuación, espacios, duplicadas, mayúscula, y orto. una a una
    const hs = revisa(t).sort((a, b) => b.inicio - a.inicio);
    for (const h of hs) {
      if (h.tipo === 'ortografía' && (!h.sugerencias || !h.sugerencias.length)) continue;
      if (h.tipo === 'confusa') continue;   // las confusas necesitan criterio humano
      t = aplica(t, h);
    }
    return t;
  }
  function informe(texto) {
    const hs = revisa(texto);
    if (!hs.length) return '✍️ Revisión limpia: no veo errores de ortografía ni de formato. (Mi vocabulario: ' +
      diccionario().size + ' palabras + lo que me enseñes.)';
    let s = '✍️ Encontré ' + hs.length + ' detalle' + (hs.length > 1 ? 's' : '') + ':';
    const iconos = { ortografía: '🔤', duplicada: '⧉', espacios: '␣', confusa: '🤔', 'mayúscula': '🅰', 'puntuación': '❗' };
    for (const h of hs.slice(0, 8)) {
      s += '\n· ' + (iconos[h.tipo] || '•') + ' [' + h.tipo + '] "' + (h.palabra || '') + '"' +
        (h.msg ? ' — ' + h.msg : '') +
        (h.sugerencias && h.sugerencias.length ? ' → ¿' + h.sugerencias.slice(0, 3).join(', ') + '?' : '');
    }
    if (hs.length > 8) s += '\n… y ' + (hs.length - 8) + ' más en el panel de Ortografía.';
    s += '\nPuedo corregir lo automático con "corrige: ..." — las confusas las decides tú.';
    return s;
  }

  // ── integración con TRANSCRIBE (el panel de revisión del dictado) ──
  function revisaTextarea() {
    const ta = document.getElementById('trTexto');
    if (!ta || !ta.value.trim()) return;
    const hs = revisa(ta.value);
    const panel = document.getElementById('trRevision');
    if (!panel) return;
    if (!hs.length) {
      panel.innerHTML = '<div style="background:rgba(56,248,200,.08);border-radius:10px;padding:8px 10px;font-size:12.5px;color:#38f8c8">✍ Revisión limpia — sin errores detectados (' + diccionario().size + ' palabras en mi vocabulario).</div>';
      return;
    }
    let h = '<div style="background:rgba(255,176,32,.08);border-radius:10px;padding:8px 10px;font-size:12.5px">' +
      '<b style="color:#ffb020">✍ ' + hs.length + ' detalle(s) detectado(s)</b>';
    for (const x of hs.slice(0, 6)) {
      const sug = x.sugerencias && x.sugerencias.length
        ? ' <button class="btn sm" data-orto-fix style="padding:1px 6px;font-size:11px">→ ' +
          esc(x.sugerencias[0]) + '</button>'
        : '';
      h += '<div style="margin-top:5px;color:#a9c3d8"><b>' + (x.tipo.toUpperCase()) + '</b> ' +
        esc((x.palabra || '').slice(0, 22)) + (x.msg ? ' — ' + esc(x.msg) : '') + sug + '</div>';
    }
    h += '<div class="row" style="gap:6px;margin-top:8px">' +
      '<button class="btn sm accent" id="trCorrigeTodo">corregir lo automático</button>' +
      '<button class="btn sm" id="trAprende">aprender palabra</button></div></div>';
    panel.innerHTML = h;
    panel.querySelectorAll('[data-orto-fix]').forEach((b, i) => {
      b.onclick = () => {
        const hh = revisa(ta.value).filter(x => x.tipo === 'ortografía');
        if (hh[i]) { ta.value = aplica(ta.value, hh[i]); revisaTextarea(); }
      };
    });
    const ct = document.getElementById('trCorrigeTodo');
    if (ct) ct.onclick = () => { ta.value = aplicaTodo(ta.value); revisaTextarea(); };
    const ap = document.getElementById('trAprende');
    if (ap) ap.onclick = () => {
      const w = prompt('Palabra que debo aprender:');
      if (w) { toast(aprende(w)); revisaTextarea(); }
    };
  }

  window.ANIA_ORTO = { revisa, aplica, aplicaTodo, informe, aprende, revisaTextarea,
    vocabulario: () => diccionario().size, mias: () => mias };
})();
