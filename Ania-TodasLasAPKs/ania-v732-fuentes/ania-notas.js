// ═══════════════════════════════════════════════════════════════════
//  ANIA NOTAS v1.0 (v7.32) — GESTOR DE NOTAS ESTILO NOTAS DE TAREAS
//  Investigación aplicada (ColorNote / Keep):
//   · muchas notas independientes (título + cuerpo)
//   · organización por COLOR y por CATEGORÍA/etiqueta
//   · notas fijadas arriba, búsqueda global instantánea
//   · recordatorios: enlaza con las alarmas de Ania (si existen)
//   · exportar todas las notas a un archivo de texto
//   · ANIA APRENDE: el chat puede buscar y citar el contenido de
//     cualquier nota (window.ANIA_NOTAS.intento)
//  100% offline · datos en el propio teléfono
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_notas_v1';
  const COLORES = ['#1cc8ff', '#38f8c8', '#ffb020', '#ff5c6e', '#b28bff', '#9fd48a'];
  let notas = [];
  let filtroCat = '';
  let filtroQ = '';
  let editando = '';

  try {
    const g = JSON.parse(localStorage.getItem(CLAVE) || 'null');
    if (Array.isArray(g)) notas = g;
  } catch (e) {}

  function guardar() {
    try { localStorage.setItem(CLAVE, JSON.stringify(notas)); } catch (e) {}
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }
  function fechaLegible(ms) {
    const d = new Date(ms);
    return d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear() + ' ' +
      String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  }
  function categorias() {
    const set = {};
    for (const n of notas) if (n.categoria) set[n.categoria] = 1;
    return Object.keys(set).sort();
  }

  function nueva(titulo, cuerpo, categoria, color) {
    const t = String(titulo || '').trim().slice(0, 80);
    const c = String(cuerpo || '').trim().slice(0, 5000);
    if (!t && !c) return { error: 'La nota está vacía — dime qué anoto.' };
    const nota = {
      id: Date.now() + '_' + Math.floor(Math.random() * 9999),
      titulo: t || c.split('\n')[0].slice(0, 40),
      cuerpo: c, categoria: String(categoria || '').trim().slice(0, 24),
      color: COLORES.includes(color) ? color : COLORES[notas.length % COLORES.length],
      fijada: false, creada: Date.now(), editada: Date.now()
    };
    notas.unshift(nota);
    guardar();
    aprende(nota);
    return { ok: true, nota, mensaje: '📝 Nota guardada: "' + nota.titulo + '"' +
      (nota.categoria ? ' (categoría ' + nota.categoria + ')' : '') +
      '. Ya la sé de memoria: pregúntame por ella cuando quieras.' };
  }
  function edita(id, titulo, cuerpo, categoria) {
    const n = notas.find(x => x.id === id);
    if (!n) return { error: 'No encontré esa nota.' };
    if (titulo !== undefined) n.titulo = String(titulo).trim().slice(0, 80);
    if (cuerpo !== undefined) n.cuerpo = String(cuerpo).trim().slice(0, 5000);
    if (categoria !== undefined) n.categoria = String(categoria).trim().slice(0, 24);
    n.editada = Date.now();
    guardar();
    aprende(n);
    return { ok: true, mensaje: 'Nota actualizada: "' + n.titulo + '".' };
  }
  function borra(id) {
    const i = notas.findIndex(x => x.id === id);
    if (i < 0) return { error: 'No encontré esa nota.' };
    const t = notas[i].titulo;
    notas.splice(i, 1);
    guardar();
    return { ok: true, mensaje: '🗑 Nota borrada: "' + t + '".' };
  }
  function fija(id) {
    const n = notas.find(x => x.id === id);
    if (!n) return { error: 'No encontré esa nota.' };
    n.fijada = !n.fijada;
    guardar();
    return { ok: true, mensaje: n.fijada ? '📌 Nota fijada arriba.' : 'Nota desfijada.' };
  }
  function aprende(n) {
    // el cerebro conversacional de Ania se queda con el título como saber
    try {
      if (window.CEREBRO && n.titulo && typeof CEREBRO.aprender === 'function') {
        CEREBRO.aprender('tengo una nota sobre ' + norm(n.titulo).slice(0, 60));
      }
    } catch (e) {}
  }

  // ── chat: ANIA_NOTAS.intento ──
  function busca(q) {
    const f = norm(q).trim();
    if (!f) return [];
    return notas.filter(n => norm(n.titulo + ' ' + n.cuerpo + ' ' + n.categoria).includes(f));
  }
  function tarjeta(n) {
    let s = '📝 "' + n.titulo + '"' + (n.categoria ? ' [' + n.categoria + ']' : '') +
      (n.fijada ? ' 📌' : '') + ' (editada ' + fechaLegible(n.editada) + ')';
    if (n.cuerpo && n.cuerpo !== n.titulo) s += '\n' + n.cuerpo.slice(0, 300) + (n.cuerpo.length > 300 ? '…' : '');
    return s;
  }
  function resumenTexto() {
    if (!notas.length) return 'Aún no tengo notas guardadas. Dime "nota: ..." y la anoto al instante.';
    let s = '📝 Tengo ' + notas.length + ' nota' + (notas.length > 1 ? 's' : '') + ':';
    const orden = notas.slice().sort((a, b) => (b.fijada ? 1 : 0) - (a.fijada ? 1 : 0) || b.editada - a.editada);
    for (const n of orden.slice(0, 12)) {
      s += '\n· ' + (n.fijada ? '📌 ' : '') + n.titulo +
        (n.categoria ? ' [' + n.categoria + ']' : '') +
        (n.cuerpo && n.cuerpo !== n.titulo ? ' — ' + n.cuerpo.slice(0, 60) + (n.cuerpo.length > 60 ? '…' : '') : '');
    }
    if (notas.length > 12) s += '\n… y ' + (notas.length - 12) + ' más.';
    return s;
  }
  function intento(texto) {
    try {
      const t = norm(texto);
      if (!t) return null;
      // "nota: ..." / "apunta ..." / "recuerda que ..." → crear
      let m = t.match(/^(?:nota|nota nueva|apunta|apuntame|apúntame|anota|recuerda que|recuerdame|recuérdame)\s*[:,-]?\s+(.{3,400})$/);
      if (m) {
        let cat = '';
        const mc = m[1].match(/^(.*)\s+en\s+la\s+categoría\s+([a-zñ0-9 ]{2,24})$/);
        if (mc) { m[1] = mc[1]; cat = mc[2].trim(); }
        const r = nueva(m[1], m[1], cat);
        return r.error ? r.error : r.mensaje;
      }
      if (/mis notas|que notas|cu[áa]ntas notas|notas que tengo|lista de notas/.test(t)) {
        return resumenTexto();
      }
      m = t.match(/(?:que dice|leeme|enséñame|muéstrame|abre)\s+(?:la\s+)?(?:nota\s+)?(.{2,50})/);
      if (m) {
        const res = busca(m[1]);
        if (res.length) return tarjeta(res[0]);
        return null;
      }
      m = t.match(/(?:busca|buscame|búscame)\s+(?:en\s+mis\s+notas\s+)?(.{2,50})/);
      if (m) {
        const res = busca(m[1]);
        if (!res.length) return 'No encontré "' + m[1] + '" en mis notas.';
        let s = '📝 ' + res.length + ' nota' + (res.length > 1 ? 's' : '') + ' con "' + m[1] + '":';
        for (const n of res.slice(0, 6)) s += '\n· ' + n.titulo + (n.categoria ? ' [' + n.categoria + ']' : '');
        return s;
      }
      m = t.match(/borra\s+(?:la\s+)?(?:nota\s+)?(.{2,50})/);
      if (m) {
        const res = busca(m[1]);
        if (!res.length) return 'No encontré esa nota.';
        const r = borra(res[0].id);
        return r.error || r.mensaje;
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  // ── UI ──
  function renderNotas() {
    const c = document.getElementById('notCuerpo');
    if (!c) return;
    let h = '<div class="row" style="gap:8px;margin-bottom:8px">' +
      '<button class="btn accent" id="notNueva">＋ NUEVA NOTA</button>' +
      '<button class="btn sm" id="notExporta">⬇ exportar todas</button></div>';
    const cats = categorias();
    if (cats.length) {
      h += '<div class="row" style="gap:6px;flex-wrap:wrap;margin-bottom:8px">' +
        '<button class="btn sm ' + (!filtroCat ? 'accent' : '') + '" data-not-cat="">todas</button>';
      for (const k of cats) {
        h += '<button class="btn sm ' + (filtroCat === k ? 'accent' : '') + '" data-not-cat="' + esc(k) + '">' +
          esc(k) + '</button>';
      }
      h += '</div>';
    }
    h += '<input id="notFiltro" class="field" placeholder="Buscar en todas mis notas…" value="' + esc(filtroQ) + '">';
    // editor inline
    if (editando === 'nueva' || editando) {
      const n = editando !== 'nueva' ? notas.find(x => x.id === editando) : null;
      h += '<div style="background:rgba(28,200,255,.07);border-radius:12px;padding:10px;margin-top:8px">' +
        '<input id="notEdTitulo" class="field" placeholder="Título" value="' + esc(n ? n.titulo : '') + '">' +
        '<textarea id="notEdCuerpo" class="field" rows="5" placeholder="Escribe la nota… (Ania la aprenderá)" ' +
        'style="margin-top:6px">' + esc(n ? n.cuerpo : '') + '</textarea>' +
        '<div class="row" style="gap:6px;flex-wrap:wrap;margin-top:6px">' +
        '<input id="notEdCat" class="field" placeholder="Categoría (opcional)" value="' + esc(n ? n.categoria : '') +
        '" style="flex:1;min-width:140px">' +
        '<div class="row" style="gap:4px">';
      for (const col of COLORES) {
        const sel = n ? n.color === col : false;
        h += '<button data-not-color="' + col + '" style="width:26px;height:26px;border-radius:50%;border:' +
          (sel ? '2px solid #fff' : '2px solid transparent') + ';background:' + col + '"></button>';
      }
      h += '</div></div>' +
        '<div class="row" style="gap:6px;margin-top:8px">' +
        '<button class="btn accent" id="notGuarda">GUARDAR</button>' +
        '<button class="btn sm" id="notCancela">cancelar</button></div></div>';
    }
    // lista
    let lista = notas.slice().sort((a, b) => (b.fijada ? 1 : 0) - (a.fijada ? 1 : 0) || b.editada - a.editada);
    if (filtroCat) lista = lista.filter(n => n.categoria === filtroCat);
    if (filtroQ) lista = lista.filter(n => norm(n.titulo + ' ' + n.cuerpo + ' ' + n.categoria).includes(norm(filtroQ)));
    h += '<p class="dim" style="margin-top:8px">' + lista.length + ' de ' + notas.length + ' notas</p>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px">';
    for (const n of lista) {
      h += '<div style="background:' + n.color + '22;border:1px solid ' + n.color + '55;border-radius:12px;' +
        'padding:10px;font-size:12.5px;cursor:pointer;min-height:86px" data-not-abre="' + n.id + '">' +
        '<div style="display:flex;justify-content:space-between;gap:4px"><b>' + esc(n.titulo) + '</b>' +
        (n.fijada ? '📌' : '') + '</div>' +
        '<div style="color:#a9c3d8;max-height:60px;overflow:hidden;margin-top:4px;white-space:pre-wrap">' +
        esc((n.cuerpo || '').slice(0, 120)) + '</div>' +
        '<small style="color:#6f86a8">' + (n.categoria ? '[' + esc(n.categoria) + '] ' : '') +
        fechaLegible(n.editada) + '</small>' +
        '<div style="margin-top:6px;display:flex;gap:4px">' +
        '<button class="btn sm" data-not-fija="' + n.id + '" style="padding:2px 6px">📌</button>' +
        '<button class="btn sm" data-not-borra="' + n.id + '" style="padding:2px 6px">🗑</button></div></div>';
    }
    h += '</div>';
    c.innerHTML = h;
    cablea();
  }
  let colorElegido = '';
  function cablea() {
    const nn = document.getElementById('notNueva');
    if (nn) nn.onclick = () => { editando = 'nueva'; colorElegido = COLORES[notas.length % COLORES.length]; renderNotas(); };
    const ex = document.getElementById('notExporta');
    if (ex) ex.onclick = () => {
      let txt = 'NOTAS DE ANIA (' + new Date().toLocaleString('es') + ')\n\n';
      for (const n of notas) {
        txt += '══ ' + n.titulo + (n.categoria ? ' [' + n.categoria + ']' : '') + ' ══\n' +
          (n.cuerpo || '') + '\n(editada ' + fechaLegible(n.editada) + ')\n\n';
      }
      try {
        const blob = new Blob([txt], { type: 'text/plain' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'notas-ania.txt';
        a.click();
        toast('Notas exportadas');
      } catch (e) { toast('No pude exportar aquí'); }
    };
    document.querySelectorAll('[data-not-cat]').forEach(b => {
      b.onclick = () => { filtroCat = b.dataset.notCat; renderNotas(); };
    });
    const f = document.getElementById('notFiltro');
    if (f) f.oninput = () => { filtroQ = f.value; cablea(); renderNotas(); const nf = document.getElementById('notFiltro'); if (nf) { nf.focus(); nf.setSelectionRange(nf.value.length, nf.value.length); } };
    document.querySelectorAll('[data-not-abre]').forEach(b => {
      b.onclick = () => { editando = b.dataset.notAbre; renderNotas(); };
    });
    document.querySelectorAll('[data-not-fija]').forEach(b => {
      b.onclick = (e) => { e.stopPropagation(); const r = fija(b.dataset.notFija); toast(r.error || r.mensaje); renderNotas(); };
    });
    document.querySelectorAll('[data-not-borra]').forEach(b => {
      b.onclick = (e) => { e.stopPropagation(); const r = borra(b.dataset.notBorra); toast(r.error || r.mensaje); renderNotas(); };
    });
    document.querySelectorAll('[data-not-color]').forEach(b => {
      b.onclick = () => { colorElegido = b.dataset.notColor; renderNotas(); };
    });
    const g = document.getElementById('notGuarda');
    if (g) g.onclick = () => {
      const ti = document.getElementById('notEdTitulo').value;
      const cu = document.getElementById('notEdCuerpo').value;
      const ca = document.getElementById('notEdCat').value;
      const r = editando !== 'nueva'
        ? edita(editando, ti, cu, ca)
        : nueva(ti, cu, ca, colorElegido);
      toast(r.error || r.mensaje);
      if (r.ok) { editando = ''; renderNotas(); }
    };
    const cc = document.getElementById('notCancela');
    if (cc) cc.onclick = () => { editando = ''; renderNotas(); };
  }

  function enganchar() {
    if (typeof window.abrirModal !== 'function') { setTimeout(enganchar, 300); return; }
    if (window.abrirModal.__notas) return;
    const _am = window.abrirModal;
    window.abrirModal = function (id) {
      const r = _am.apply(window, arguments);
      if (id === 'notas') { editando = ''; filtroQ = ''; renderNotas(); }
      return r;
    };
    window.abrirModal.__notas = true;
  }
  enganchar();

  window.ANIA_NOTAS = { nueva, edita, borra, fija, busca, intento, renderNotas, resumenTexto };
})();
