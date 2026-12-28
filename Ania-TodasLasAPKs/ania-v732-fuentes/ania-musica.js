// ═══════════════════════════════════════════════════════════════════
//  ANIA MÚSICA v1.0 (v7.32) — REPRODUCTOR ESTILO AIMP
//  Investigación aplicada (AIMP móvil): listas de reproducción como
//  núcleo, búsqueda dentro de la lista, orden, ecualizador con
//  presets, temporizador de sueño, velocidad, cola editable.
//  · Biblioteca automática vía AniaMedia (MediaStore) — 100% offline
//  · Controles en pantalla de bloqueo (MediaSession)
//  · Comandos por voz desde el chat (via ANIA_MEDIA)
//  · Sin AniaMedia (escritorio/prueba): biblioteca de demostración
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_musica_v1';
  let biblioteca = [];
  let cola = [];            // índices de la biblioteca en el orden de la lista
  let indice = -1;
  let modoDemo = false;
  let audio = null;
  let srcNodo = null, eqBajo = null, eqMedio = null, eqAlto = null;
  let ajustes = { shuffle: false, repeat: 'no', volumen: 1, velocidad: 1, eq: 'plano', tempMin: 0 };
  let pestaña = 'biblioteca';
  let filtro = '';
  let tempTimer = null;

  try {
    const g = JSON.parse(localStorage.getItem(CLAVE) || 'null');
    if (g && typeof g === 'object') {
      if (g.ajustes) ajustes = Object.assign(ajustes, g.ajustes);
      if (g.cola) cola = g.cola;
      if (typeof g.indice === 'number') indice = g.indice;
    }
  } catch (e) {}

  function guardar() {
    try {
      localStorage.setItem(CLAVE, JSON.stringify({ ajustes, cola, indice }));
    } catch (e) {}
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function mmss(seg) {
    if (!isFinite(seg) || seg < 0) seg = 0;
    const m = Math.floor(seg / 60), s = Math.floor(seg % 60);
    return m + ':' + String(s).padStart(2, '0');
  }
  function toast(x) { if (typeof mostrarToast === 'function') mostrarToast(x); }

  // ── demo: pistas sintetizadas (prueba en escritorio / sin puente) ──
  function wavBeep(freq, seg) {
    const sr = 8000, n = Math.floor(sr * seg);
    let b = 'RIFF' + 'WAVE' + 'fmt ' + String.fromCharCode(16, 0, 0, 0) +
      String.fromCharCode(1, 0) + String.fromCharCode(1, 0) +
      String.fromCharCode(0x80, 0x3e, 0, 0) + String.fromCharCode(0x80, 0x3e, 0, 0) +
      String.fromCharCode(1, 0) + String.fromCharCode(8, 0) +
      'data' + String.fromCharCode(n & 255, (n >> 8) & 255, (n >> 16) & 255, (n >> 24) & 255);
    let bin = '';
    for (let i = 0; i < n; i++) {
      const env = Math.min(1, i / 800, (n - i) / 800);
      bin += String.fromCharCode(Math.round(128 + 60 * env * Math.sin(2 * Math.PI * freq * i / sr)));
    }
    return 'data:audio/wav;base64,' + btoa(b + bin);
  }
  function bibliotecaDemo() {
    const temas = [
      ['Piano Ania', 'Ania', 'Origen'], ['Beat Digital', 'Kalm', 'Origen'],
      ['SinTiempo', 'Ania', 'Neón'], ['Bajo Profundo', 'Kalm', 'Neón'],
      ['Melodía 540', 'Corpus', 'Estudio'], ['Amanecer', 'Ania', 'Estudio']
    ];
    return temas.map((t, i) => ({
      titulo: t[0], artista: t[1], album: t[2], duracion: 30000,
      uri: wavBeep(220 + i * 55, 2), demo: true
    }));
  }

  function carga(fuerza) {
    if (biblioteca.length && !fuerza) return;
    try {
      if (window.AniaMedia && typeof window.AniaMedia.aniaMusica === 'function') {
        biblioteca = JSON.parse(window.AniaMedia.aniaMusica() || '[]');
        modoDemo = false;
      }
    } catch (e) { biblioteca = []; }
    if (!biblioteca.length) {
      biblioteca = bibliotecaDemo();
      modoDemo = true;
    }
    if (!cola.length) {
      cola = biblioteca.map((_, i) => i);
    }
    guardar();
  }

  // ── audio + WebAudio EQ ──
  function audioEl() {
    if (audio) return audio;
    audio = new Audio();
    audio.addEventListener('ended', () => { if (ajustes.repeat !== 'una') siguiente(true); });
    audio.addEventListener('error', () => {
      toast('No pude reproducir esa pista');
    });
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC && typeof AC === 'function') {
        const ctx = new AC();
        srcNodo = ctx.createMediaElementSource(audio);
        eqBajo = ctx.createBiquadFilter(); eqBajo.type = 'lowshelf'; eqBajo.frequency.value = 200;
        eqMedio = ctx.createBiquadFilter(); eqMedio.type = 'peaking'; eqMedio.frequency.value = 1000;
        eqAlto = ctx.createBiquadFilter(); eqAlto.type = 'highshelf'; eqAlto.frequency.value = 4000;
        const gan = ctx.createGain();
        srcNodo.connect(eqBajo); eqBajo.connect(eqMedio); eqMedio.connect(eqAlto);
        eqAlto.connect(gan); gan.connect(ctx.destination);
        aplicaEq();
      }
    } catch (e) { /* sin EQ en este navegador */ }
    return audio;
  }
  const EQ_PRESETS = {
    plano: [0, 0, 0], bajo: [8, -2, 0], vocal: [-3, 6, 2], rock: [5, -1, 4],
    treble: [0, 0, 6]
  };
  function aplicaEq() {
    const p = EQ_PRESETS[ajustes.eq] || [0, 0, 0];
    if (eqBajo) { eqBajo.gain.value = p[0]; eqMedio.gain.value = p[1]; eqAlto.gain.value = p[2]; }
  }
  function aplicaMediaSession() {
    try {
      if (!navigator.mediaSession) return;
      const t = actual();
      navigator.mediaSession.metadata = new MediaMetadata({
        title: t ? t.titulo : 'Ania Música',
        artist: t ? t.artista : '',
        album: t ? t.album : 'Ania'
      });
      navigator.mediaSession.setActionHandler('play', () => { play(); });
      navigator.mediaSession.setActionHandler('pause', () => { pausa(); });
      navigator.mediaSession.setActionHandler('previoustrack', () => { anterior(); });
      navigator.mediaSession.setActionHandler('nexttrack', () => { siguiente(); });
    } catch (e) {}
  }

  function actual() { return indice >= 0 && indice < cola.length ? biblioteca[cola[indice]] : null; }

  function tocaIndice(i) {
    if (!cola.length) return;
    indice = Math.max(0, Math.min(cola.length - 1, i));
    const t = actual();
    if (!t) return;
    const a = audioEl();
    a.src = t.uri;
    a.playbackRate = ajustes.velocidad;
    a.volume = ajustes.volumen;
    const p = a.play();
    if (p && p.catch) p.catch(() => toast('El navegador frenó el audio: toca ▶ para empezar'));
    guardaUltima();
    aplicaMediaSession();
    renderMusica();
  }
  function guardaUltima() {
    try {
      localStorage.setItem('ania_musica_ultima', JSON.stringify({ cola, indice }));
    } catch (e) {}
  }

  function tocar(nombre) {
    carga();
    if (!biblioteca.length) return 'No encontré música en el móvil todavía.';
    if (!nombre) { tocaIndice(indice >= 0 ? indice : 0); return '🎵 Sigo con la música.'; }
    const q = String(nombre).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
    let i = biblioteca.findIndex(t => {
      const s = (t.titulo + ' ' + t.artista).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      return s.includes(q);
    });
    if (i < 0) {
      // coincidencia por palabras sueltas (ej. "tema piano")
      const palabras = q.split(/\s+/).filter(w => w.length > 2);
      i = biblioteca.findIndex(t => {
        const s = (t.titulo + ' ' + t.artista).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
        return palabras.length && palabras.some(w => s.includes(w));
      });
    }
    if (i < 0) return 'No tengo "' + nombre + '" en la biblioteca. Tengo ' + biblioteca.length + ' pistas.';
    cola = [i].concat(cola.filter(x => x !== i));   // la pedida suena primero
    guardar();
    tocaIndice(0);
    return '🎵 Suena "' + biblioteca[i].titulo + '" de ' + biblioteca[i].artista +
      (modoDemo ? ' (modo demostración)' : '') + '.';
  }
  function play() { carga(); if (!audio || !actual()) return tocaIndice(0); audio.play().catch(() => {}); return '▶ ' + (actual() ? actual().titulo : ''); }
  function pausa() { if (audio) audio.pause(); return '⏸ Música en pausa.'; }
  function sigue() { if (audio && !actual()) return tocar(''); if (audio) { audio.play().catch(() => {}); return '▶ Seguimos.'; } return tocar(''); }
  function siguiente(auto) {
    carga();
    if (!cola.length) return 'No hay música cargada.';
    if (ajustes.shuffle) {
      let n = indice;
      if (cola.length > 1) { while (n === indice) n = Math.floor(Math.random() * cola.length); }
      indice = n;
    } else {
      indice++;
      if (indice >= cola.length) {
        if (ajustes.repeat === 'todas' || auto) indice = 0;
        else { indice = cola.length - 1; if (audio) audio.pause(); guardar(); renderMusica(); return 'Fin de la lista.'; }
      }
    }
    guardar();
    tocaIndice(indice);
    return '⏭ ' + (actual() ? actual().titulo : '');
  }
  function anterior() {
    carga();
    if (!cola.length) return 'No hay música cargada.';
    if (audio && audio.currentTime > 3) { audio.currentTime = 0; return '↺ Al principio de la pista.'; }
    indice = (indice - 1 + cola.length) % cola.length;
    guardar();
    tocaIndice(indice);
    return '⏮ ' + (actual() ? actual().titulo : '');
  }
  function volumen(x) {
    const v = parseFloat(String(x).replace(',', '.'));
    ajustes.volumen = isFinite(v) ? Math.max(0, Math.min(1, v > 10 ? v / 100 : v)) : ajustes.volumen;
    if (audio) audio.volume = ajustes.volumen;
    guardar();
    return '🔊 Volumen ' + Math.round(ajustes.volumen * 100) + '%.';
  }
  function temporizador(min) {
    const m = parseInt(min, 10);
    if (tempTimer) { clearTimeout(tempTimer); tempTimer = null; }
    if (m > 0) {
      ajustes.tempMin = m; guardar();
      tempTimer = setTimeout(() => { pausa(); ajustes.tempMin = 0; guardar(); }, m * 60000);
      return '😴 La música se apagará sola en ' + m + ' minutos.';
    }
    ajustes.tempMin = 0; guardar();
    return 'Temporizador de sueño cancelado.';
  }
  function estado() {
    carga();
    const t = actual();
    if (!t) return 'No estoy reproduciendo nada. Tengo ' + biblioteca.length + ' pistas listas: dime "pon música" o "pon [nombre]".';
    let s = '🎵 "' + t.titulo + '" — ' + t.artista + (t.album && t.album !== 'Sencillo' ? ' (' + t.album + ')' : '') +
      ' · pista ' + (indice + 1) + ' de ' + cola.length +
      ' · ' + mmss(audio ? audio.currentTime : 0) + '/' + mmss(audio && isFinite(audio.duration) ? audio.duration : t.duracion / 1000) +
      (ajustes.shuffle ? ' · aleatorio' : '') +
      (ajustes.repeat !== 'no' ? ' · repetir ' + (ajustes.repeat === 'una' ? 'pista' : 'lista') : '') +
      (ajustes.tempMin ? ' · apagón en ' + ajustes.tempMin + ' min' : '');
    return s;
  }

  // ── UI ──
  function filtraLista() {
    if (!filtro) return cola.map((x, i) => ({ t: biblioteca[x], pos: i }));
    const f = filtro.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    return cola.map((x, i) => ({ t: biblioteca[x], pos: i }))
      .filter(o => (o.t.titulo + ' ' + o.t.artista + ' ' + o.t.album).toLowerCase()
        .normalize('NFD').replace(/[\u0300-\u036f]/g, '').includes(f));
  }
  function renderMusica() {
    const c = document.getElementById('musCuerpo');
    if (!c) return;
    carga();
    const t = actual();
    let h = '';
    h += '<div class="row" style="gap:6px;flex-wrap:wrap;margin-bottom:8px">' +
      '<button class="btn sm ' + (pestaña === 'biblioteca' ? 'accent' : '') + '" data-mu-tab="biblioteca">📚 BIBLIOTECA (' + biblioteca.length + ')</button>' +
      '<button class="btn sm ' + (pestaña === 'cola' ? 'accent' : '') + '" data-mu-tab="cola">📜 COLA (' + cola.length + ')</button>' +
      '<button class="btn sm ' + (pestaña === 'eq' ? 'accent' : '') + '" data-mu-tab="eq">🎚 EQ</button>' +
      (modoDemo ? '<span class="chip" style="color:#ffb020">modo demostración</span>' : '') + '</div>';
    if (pestaña === 'eq') {
      const pre = ['plano', 'bajo', 'vocal', 'rock', 'treble'];
      h += '<div class="sect">ECUALIZADOR (presets)</div><div class="row" style="gap:6px;flex-wrap:wrap">';
      for (const p of pre) {
        h += '<button class="btn sm ' + (ajustes.eq === p ? 'accent' : '') + '" data-mu-eq="' + p + '">' +
          p.toUpperCase() + '</button>';
      }
      h += '</div><div class="sect">VELOCIDAD</div><div class="row" style="gap:6px;flex-wrap:wrap">';
      for (const v of [0.75, 1, 1.25, 1.5, 2]) {
        h += '<button class="btn sm ' + (ajustes.velocidad === v ? 'accent' : '') + '" data-mu-vel="' + v + '">' + v + '×</button>';
      }
      h += '</div><div class="sect">TEMPORIZADOR DE SUEÑO</div><div class="row" style="gap:6px;flex-wrap:wrap">';
      for (const m of [0, 15, 30, 60]) {
        h += '<button class="btn sm ' + (ajustes.tempMin === m ? 'accent' : '') + '" data-mu-temp="' + m + '">' +
          (m ? m + ' min' : 'sin') + '</button>';
      }
      h += '</div>';
    } else {
      h += '<input id="musFiltro" class="field" placeholder="Buscar en la lista (título, artista, álbum)" value="' +
        esc(filtro) + '">';
      h += '<div style="max-height:260px;overflow-y:auto;margin-top:8px">';
      const lista = filtraLista();
      if (!lista.length) h += '<p class="dim">Nada coincide con la búsqueda.</p>';
      for (const o of lista) {
        const suena = o.pos === indice;
        h += '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 10px;margin:5px 0;' +
          'background:rgba(' + (suena ? '28,200,255,.14' : '255,255,255,.04') + ');border-radius:10px;font-size:13px">' +
          '<span style="min-width:0;flex:1;cursor:pointer" data-mu-play="' + o.pos + '">' +
          (suena ? '<b style="color:#1cc8ff">▶ </b>' : '') +
          '<b>' + esc(o.t.titulo) + '</b> · ' + esc(o.t.artista) +
          '<br><small style="color:#6f86a8">' + esc(o.t.album) + ' · ' + mmss(o.t.duracion / 1000) + '</small></span>' +
          '<span style="white-space:nowrap">' +
          '<button class="btn sm" data-mu-cola="' + o.pos + '" style="padding:2px 8px">+ cola</button></span></div>';
      }
      h += '</div>';
    }
    // consola fija abajo
    h += '<hr class="hr"><div style="background:rgba(28,200,255,.06);border-radius:12px;padding:10px">' +
      '<div style="font-size:13px"><b style="color:#1cc8ff">' + (t ? '▶ ' + esc(t.titulo) : '— nada sonando') + '</b> ' +
      (t ? '<small style="color:#6f86a8">' + esc(t.artista) + '</small>' : '') + '</div>' +
      '<div class="row" style="gap:4px;margin-top:8px;justify-content:center;flex-wrap:wrap">' +
      '<button class="btn sm" data-mu-ctl="anterior">⏮</button>' +
      '<button class="btn sm accent" data-mu-ctl="pausa">⏸</button>' +
      '<button class="btn sm accent" data-mu-ctl="play">▶</button>' +
      '<button class="btn sm" data-mu-ctl="siguiente">⏭</button>' +
      '<button class="btn sm ' + (ajustes.shuffle ? 'accent' : '') + '" data-mu-ctl="shuffle">🔀</button>' +
      '<button class="btn sm ' + (ajustes.repeat !== 'no' ? 'accent' : '') + '" data-mu-ctl="repeat">🔁' +
      (ajustes.repeat === 'una' ? '1' : ajustes.repeat === 'todas' ? 'T' : '') + '</button>' +
      '</div>' +
      '<div class="row" style="gap:8px;margin-top:8px;align-items:center">' +
      '<input id="musVol" type="range" min="0" max="100" value="' + Math.round(ajustes.volumen * 100) + '" style="flex:1">' +
      '<small style="color:#6f86a8">🔊</small></div></div>';
    c.innerHTML = h;
    cablea();
  }
  function cablea() {
    document.querySelectorAll('[data-mu-tab]').forEach(b => {
      b.onclick = () => { pestaña = b.dataset.muTab; renderMusica(); };
    });
    const f = document.getElementById('musFiltro');
    if (f) f.oninput = () => { filtro = f.value; cablea(); renderMusica(); const nf = document.getElementById('musFiltro'); if (nf) { nf.focus(); nf.setSelectionRange(nf.value.length, nf.value.length); } };
    document.querySelectorAll('[data-mu-play]').forEach(b => {
      b.onclick = () => { tocaIndice(parseInt(b.dataset.muPlay, 10)); };
    });
    document.querySelectorAll('[data-mu-cola]').forEach(b => {
      b.onclick = () => {
        const p = parseInt(b.dataset.muCola, 10);
        const ref = cola[p];
        cola.splice(indice + 1, 0, ref);
        guardar(); toast('Añadida a la cola'); renderMusica();
      };
    });
    document.querySelectorAll('[data-mu-eq]').forEach(b => {
      b.onclick = () => { ajustes.eq = b.dataset.muEq; aplicaEq(); guardar(); renderMusica(); };
    });
    document.querySelectorAll('[data-mu-vel]').forEach(b => {
      b.onclick = () => { ajustes.velocidad = parseFloat(b.dataset.muVel); if (audio) audio.playbackRate = ajustes.velocidad; guardar(); renderMusica(); };
    });
    document.querySelectorAll('[data-mu-temp]').forEach(b => {
      b.onclick = () => { toast(temporizador(b.dataset.muTemp)); renderMusica(); };
    });
    document.querySelectorAll('[data-mu-ctl]').forEach(b => {
      b.onclick = () => {
        const c = b.dataset.muCtl;
        if (c === 'anterior') anterior();
        else if (c === 'siguiente') siguiente();
        else if (c === 'pausa') { pausa(); renderMusica(); }
        else if (c === 'play') { play(); renderMusica(); }
        else if (c === 'shuffle') { ajustes.shuffle = !ajustes.shuffle; guardar(); renderMusica(); }
        else if (c === 'repeat') {
          ajustes.repeat = ajustes.repeat === 'no' ? 'todas' : ajustes.repeat === 'todas' ? 'una' : 'no';
          guardar(); renderMusica();
        }
      };
    });
    const vol = document.getElementById('musVol');
    if (vol) vol.oninput = () => { volumen(vol.value); };
  }

  // enganche al sistema de modales (mismo patrón que inventario/agenda)
  function enganchar() {
    if (typeof window.abrirModal !== 'function') { setTimeout(enganchar, 300); return; }
    if (window.abrirModal.__musica) return;
    const _am = window.abrirModal;
    window.abrirModal = function (id) {
      const r = _am.apply(window, arguments);
      if (id === 'musica') { pestaña = 'biblioteca'; filtro = ''; renderMusica(); }
      return r;
    };
    window.abrirModal.__musica = true;
  }
  enganchar();

  window.ANIA_MUSICA = {
    carga, tocar, play, pausa, sigue, siguiente, anterior, volumen, temporizador,
    estado, renderMusica,
    biblioteca: () => biblioteca,
    demo: () => modoDemo
  };
})();
