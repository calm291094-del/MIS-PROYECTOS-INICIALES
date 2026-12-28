// ═══════════════════════════════════════════════════════════════════
//  ANIA VIDEO v1.0 (v7.32) — REPRODUCTOR ESTILO MX PLAYER
//  Investigación aplicada (MX Player):
//   · descubre TODAS las carpetas con vídeos automáticamente (MediaStore)
//   · navegador por carpetas con duración y tamaño
//   · gestos: doble toque ±10 s, barrido horizontal para buscar,
//     vertical izquierda = brillo, derecha = volumen, bloqueo táctil
//   · reanuda cada vídeo donde lo dejaste
//   · zoom/ajustar, velocidad, cuenta atrás para cerrar
//  100% offline · sin AniaMedia: biblioteca de demostración
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_video_v1';
  let biblioteca = [];
  let carpetas = [];        // [{nombre, videos:[índices]}]
  let carpetaActual = -1;
  let viendo = -1;          // índice en biblioteca del vídeo en pantalla
  let modoDemo = false;
  let video = null;
  let bloqueado = false, zoom = false;
  let ajustes = { velocidad: 1, brillo: 1 };
  let posiciones = {};      // uri → segundo donde quedó
  let gestos = { x: 0, y: 0, t: 0, brillo0: 1, vol0: 1, hecho: false };

  try {
    const g = JSON.parse(localStorage.getItem(CLAVE) || 'null');
    if (g && typeof g === 'object') {
      if (g.ajustes) ajustes = Object.assign(ajustes, g.ajustes);
      if (g.posiciones) posiciones = g.posiciones;
    }
  } catch (e) {}

  function guardar() {
    try { localStorage.setItem(CLAVE, JSON.stringify({ ajustes, posiciones })); } catch (e) {}
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function mmss(seg) {
    if (!isFinite(seg) || seg < 0) seg = 0;
    const h = Math.floor(seg / 3600), m = Math.floor((seg % 3600) / 60), s = Math.floor(seg % 60);
    return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s).padStart(2, '0');
  }
  function tamano(b) {
    if (b > 1073741824) return (b / 1073741824).toFixed(1) + ' GB';
    if (b > 1048576) return Math.round(b / 1048576) + ' MB';
    return Math.round(b / 1024) + ' KB';
  }
  function toast(x) { if (typeof mostrarToast === 'function') mostrarToast(x); }

  function demoVideos() {
    const caps = ['Trailer Ania', 'Kalm Gameplay', 'Guardián Demo', 'Tutorial 540', 'Familia', 'Prueba cámara'];
    return caps.map((c, i) => ({
      titulo: c, carpeta: i < 3 ? 'Descargas' : i < 5 ? 'Grabaciones' : 'Cámara',
      duracion: (90 + i * 45) * 1000, tamano: (20 + i * 13) * 1048576,
      uri: 'demo:' + i, demo: true
    }));
  }

  function carga(fuerza) {
    if (biblioteca.length && !fuerza) return;
    try {
      if (window.AniaMedia && typeof window.AniaMedia.aniaVideos === 'function') {
        biblioteca = JSON.parse(window.AniaMedia.aniaVideos() || '[]');
        modoDemo = false;
      }
    } catch (e) { biblioteca = []; }
    if (!biblioteca.length) { biblioteca = demoVideos(); modoDemo = true; }
    carpetas = [];
    const mapa = {};
    biblioteca.forEach((v, i) => {
      const k = v.carpeta || 'Videos';
      if (!(k in mapa)) { mapa[k] = carpetas.length; carpetas.push({ nombre: k, videos: [] }); }
      carpetas[mapa[k]].videos.push(i);
    });
    carpetas.sort((a, b) => b.videos.length - a.videos.length);
  }

  // ── reproductor a pantalla completa ──
  function abre(i) {
    carga();
    if (i < 0 || i >= biblioteca.length) return 'No encontré ese vídeo.';
    viendo = i;
    cierraOverlay();
    const v = biblioteca[i];
    const ov = document.createElement('div');
    ov.id = 'vidOverlay';
    ov.style.cssText = 'position:fixed;inset:0;background:#000;z-index:99999;display:flex;flex-direction:column';
    ov.innerHTML =
      '<video id="vidEl" playsinline style="flex:1;width:100%;object-fit:contain;background:#000"></video>' +
      '<div id="vidCtl" style="position:absolute;left:0;right:0;bottom:0;padding:10px 14px;' +
      'background:linear-gradient(transparent,rgba(0,0,0,.85));color:#dff1ff">' +
      '<div id="vidT" style="font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
      esc(v.titulo) + ' <small style="color:#9fb">· ' + esc(v.carpeta) + '</small></div>' +
      '<div class="row" style="gap:6px;align-items:center;margin-top:6px">' +
      '<button class="btn sm" id="vidPlay">▶</button>' +
      '<input id="vidSeek" type="range" min="0" max="1000" value="0" style="flex:1">' +
      '<small id="vidTiempos" style="color:#9fb;white-space:nowrap">0:00</small>' +
      '<button class="btn sm" id="vidZoom">⛶</button>' +
      '<button class="btn sm" id="vidVel">' + ajustes.velocidad + '×</button>' +
      '<button class="btn sm" id="vidLock">🔓</button>' +
      '<button class="btn sm" id="vidCierra">✕</button></div></div>' +
      '<div id="vidFlash" style="position:absolute;top:44%;left:0;right:0;text-align:center;color:#fff;' +
      'font-size:22px;text-shadow:0 1px 6px #000;opacity:0;transition:opacity .3s;pointer-events:none"></div>';
    document.body.appendChild(ov);
    video = document.getElementById('vidEl');
    video.src = v.demo ? '' : v.uri;
    video.playbackRate = ajustes.velocidad;
    video.style.filter = 'brightness(' + ajustes.brillo + ')';
    // reanudar donde quedó (feature MX)
    const quedó = posiciones[v.uri] || 0;
    video.addEventListener('loadedmetadata', () => {
      if (quedó > 2 && quedó < video.duration - 5) {
        video.currentTime = quedó;
        flash('↩ Reanudado en ' + mmss(quedó));
      }
    });
    video.addEventListener('timeupdate', () => {
      const sk = document.getElementById('vidSeek');
      const tt = document.getElementById('vidTiempos');
      if (sk && video.duration) sk.value = Math.round(video.currentTime / video.duration * 1000);
      if (tt) tt.textContent = mmss(video.currentTime) + ' / ' + mmss(video.duration || v.duracion / 1000);
      if (video.duration) {
        posiciones[v.uri] = Math.floor(video.currentTime);
        if (Math.floor(video.currentTime) % 5 === 0) guardar();
      }
    });
    video.addEventListener('ended', () => { guardaPos(); cierraOverlay(); renderVideo(); });
    video.addEventListener('error', () => {
      if (!v.demo) flash('No pude abrir este vídeo');
    });
    if (!v.demo) { const p = video.play(); if (p && p.catch) p.catch(() => { flash('Toca ▶ para empezar'); }); }
    else arrancaDemo();
    gestosVideo(ov);
    cierraAlDeslizarAbajo(ov);
  }
  let demoTimer = null;
  function arrancaDemo() {
    // en demo sin archivo real: simulamos el tiempo del vídeo
    let seg = posiciones[biblioteca[viendo].uri] || 0;
    const dur = biblioteca[viendo].duracion / 1000;
    flash('▶ (modo demostración)');
    demoTimer = setInterval(() => {
      seg += ajustes.velocidad;
      if (seg >= dur) { clearInterval(demoTimer); cierraOverlay(); renderVideo(); return; }
      posiciones[biblioteca[viendo].uri] = Math.floor(seg);
      if (Math.floor(seg) % 5 === 0) guardar();
      const sk = document.getElementById('vidSeek');
      const tt = document.getElementById('vidTiempos');
      if (sk) sk.value = Math.round(seg / dur * 1000);
      if (tt) tt.textContent = mmss(seg) + ' / ' + mmss(dur);
    }, 1000);
  }
  function flash(txt) {
    const f = document.getElementById('vidFlash');
    if (!f) return;
    f.textContent = txt;
    f.style.opacity = '1';
    setTimeout(() => { f.style.opacity = '0'; }, 900);
  }
  function guardaPos() {
    if (viendo >= 0) {
      const v = biblioteca[viendo];
      if (video && video.duration) posiciones[v.uri] = Math.floor(video.currentTime);
      else if (v.demo) { /* el timer guarda en vivo */ }
      guardar();
    }
  }
  function cierraOverlay() {
    if (demoTimer) { clearInterval(demoTimer); demoTimer = null; }
    const ov = document.getElementById('vidOverlay');
    if (ov) ov.remove();
    if (video) { try { video.pause(); } catch (e) {} video = null; }
  }
  function cierra() { guardaPos(); viendo = -1; cierraOverlay(); return 'Vídeo cerrado — quedaré anotado por donde iba.'; }

  function gestosVideo(ov) {
    ov.addEventListener('dblclick', (e) => {
      if (bloqueado) return;
      const x = e.clientX, w = window.innerWidth;
      if (video && video.duration) {
        video.currentTime = Math.max(0, Math.min(video.duration - 1,
          video.currentTime + (x < w / 2 ? -10 : 10)));
        flash((x < w / 2 ? '⏪ 10 s' : '⏩ 10 s'));
      }
    });
    ov.addEventListener('touchstart', (e) => {
      if (bloqueado || e.touches.length !== 1) return;
      const t = e.touches[0];
      gestos = { x: t.clientX, y: t.clientY, t: Date.now(), brillo0: ajustes.brillo,
        vol0: video ? video.volume : 1, hecho: false };
    }, { passive: true });
    ov.addEventListener('touchmove', (e) => {
      if (bloqueado || e.touches.length !== 1) return;
      const t = e.touches[0];
      const dx = t.clientX - gestos.x, dy = gestos.y - t.clientY;
      const w = window.innerWidth, h = window.innerHeight;
      if (!gestos.hecho && Math.abs(dx) > 24 && Math.abs(dx) > Math.abs(dy)) {
        // barrido horizontal: buscar
        if (video && video.duration) {
          video.currentTime = Math.max(0, Math.min(video.duration - 1, video.currentTime + dx / 40));
          flash(mmss(video.currentTime));
          gestos.x = t.clientX;
        }
        return;
      }
      if (Math.abs(dy) > 24) {
        gestos.hecho = true;
        const f = dy / h;
        if (gestos.x < w * 0.45) {
          ajustes.brillo = Math.max(0.15, Math.min(1, gestos.brillo0 + f));
          video.style.filter = 'brightness(' + ajustes.brillo + ')';
          flash('☀ Brillo ' + Math.round(ajustes.brillo * 100) + '%');
        } else {
          const nv = Math.max(0, Math.min(1, gestos.vol0 + f));
          if (video) video.volume = nv;
          flash('🔊 Volumen ' + Math.round(nv * 100) + '%');
        }
      }
    }, { passive: true });
    ov.addEventListener('touchend', () => { guardar(); });
  }
  function cierraAlDeslizarAbajo(ov) {
    let y0 = 0;
    ov.addEventListener('touchstart', (e) => { y0 = e.touches[0].clientY; }, { passive: true });
    ov.addEventListener('touchend', (e) => {
      const dy = e.changedTouches[0].clientY - y0;
      if (dy > window.innerHeight * 0.35) cierra();
    }, { passive: true });
  }

  function controles() {
    document.getElementById('vidPlay').onclick = () => {
      const b = document.getElementById('vidPlay');
      if (video && !video.paused) { video.pause(); b.textContent = '▶'; }
      else if (video) { video.play().catch(() => {}); b.textContent = '⏸'; }
      else if (modoDemo && viendo >= 0) { arrancaDemo(); b.textContent = '⏸'; }
    };
    document.getElementById('vidSeek').oninput = (e) => {
      const v = biblioteca[viendo];
      const dur = video && video.duration ? video.duration : v.duracion / 1000;
      const seg = e.target.value / 1000 * dur;
      if (video && video.duration) video.currentTime = seg;
    };
    document.getElementById('vidZoom').onclick = () => {
      zoom = !zoom;
      video.style.objectFit = zoom ? 'fill' : 'contain';
      flash(zoom ? 'Pantalla completa (estirado)' : 'Ajustado');
    };
    document.getElementById('vidVel').onclick = () => {
      const vel = [1, 1.25, 1.5, 2, 0.75];
      ajustes.velocidad = vel[(vel.indexOf(ajustes.velocidad) + 1) % vel.length];
      if (video) video.playbackRate = ajustes.velocidad;
      document.getElementById('vidVel').textContent = ajustes.velocidad + '×';
      guardar();
    };
    document.getElementById('vidLock').onclick = () => {
      bloqueado = !bloqueado;
      document.getElementById('vidLock').textContent = bloqueado ? '🔒' : '🔓';
      document.getElementById('vidCtl').style.display = bloqueado ? 'none' : '';
      flash(bloqueado ? '🔒 Bloqueado — vuelve a tocar 🔒' : 'Desbloqueado');
      const ov = document.getElementById('vidOverlay');
      const lk = document.createElement('button');
      if (bloqueado) {
        lk.id = 'vidUnlock';
        lk.style.cssText = 'position:absolute;top:8px;right:8px;z-index:5;background:rgba(0,0,0,.6);' +
          'color:#fff;border:none;border-radius:10px;padding:8px 12px;font-size:16px';
        lk.textContent = '🔒';
        lk.onclick = () => { bloqueado = false; document.getElementById('vidCtl').style.display = ''; lk.remove(); };
        ov.appendChild(lk);
      }
    };
    document.getElementById('vidCierra').onclick = cierra;
  }

  // ── UI del módulo ──
  function renderVideo() {
    const c = document.getElementById('vidCuerpo');
    if (!c) return;
    carga();
    let h = '';
    if (modoDemo) h += '<p class="dim" style="color:#ffb020">modo demostración (sin acceso a los vídeos del móvil en esta ventana)</p>';
    if (carpetaActual < 0) {
      h += '<div class="sect">CARPETAS CON VÍDEOS (' + carpetas.length + ')</div>' +
        '<div style="max-height:300px;overflow-y:auto">';
      for (let i = 0; i < carpetas.length; i++) {
        const k = carpetas[i];
        let suma = 0;
        k.videos.forEach(x => suma += biblioteca[x].tamano || 0);
        h += '<div style="display:flex;justify-content:space-between;padding:8px 10px;margin:6px 0;' +
          'background:rgba(255,255,255,.04);border-radius:10px;font-size:13px;cursor:pointer" data-vi-carpeta="' + i + '">' +
          '<span>📁 <b>' + esc(k.nombre) + '</b></span>' +
          '<span style="color:#6f86a8">' + k.videos.length + ' vídeos · ' + tamano(suma) + '</span></div>';
      }
      h += '</div>';
    } else {
      const k = carpetas[carpetaActual];
      h += '<button class="btn sm" data-vi-volver>← carpetas</button>' +
        '<div class="sect">📁 ' + esc(k.nombre) + ' (' + k.videos.length + ')</div>' +
        '<div style="max-height:300px;overflow-y:auto">';
      for (const ix of k.videos) {
        const v = biblioteca[ix];
        const quedó = posiciones[v.uri] || 0;
        h += '<div style="display:flex;justify-content:space-between;gap:8px;padding:8px 10px;margin:6px 0;' +
          'background:rgba(255,255,255,.04);border-radius:10px;font-size:13px;cursor:pointer" data-vi-abre="' + ix + '">' +
          '<span style="min-width:0;flex:1"><b>🎬 ' + esc(v.titulo) + '</b>' +
          (quedó > 5 ? '<br><small style="color:#ffb020">↩ quedaste en ' + mmss(quedó) + '</small>' : '') + '</span>' +
          '<span style="color:#6f86a8;white-space:nowrap">' + mmss(v.duracion / 1000) +
          (v.tamano ? ' · ' + tamano(v.tamano) : '') + '</span></div>';
      }
      h += '</div>';
    }
    c.innerHTML = h;
    document.querySelectorAll('[data-vi-carpeta]').forEach(b => {
      b.onclick = () => { carpetaActual = parseInt(b.dataset.viCarpeta, 10); renderVideo(); };
    });
    const vb = document.querySelector('[data-vi-volver]');
    if (vb) vb.onclick = () => { carpetaActual = -1; renderVideo(); };
    document.querySelectorAll('[data-vi-abre]').forEach(b => {
      b.onclick = () => { abre(parseInt(b.dataset.viAbre, 10)); controles(); };
    });
  }

  function abrePorNombre(nombre) {
    carga();
    const q = String(nombre || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
    if (!q) return '¿Qué vídeo pongo? Tengo ' + biblioteca.length + ' en ' + carpetas.length + ' carpetas.';
    const i = biblioteca.findIndex(v => (v.titulo + ' ' + v.carpeta).toLowerCase()
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '').includes(q));
    if (i < 0) return 'No tengo un vídeo llamado "' + nombre + '".';
    abre(i); controles();
    return '🎬 Pongo "' + biblioteca[i].titulo + '" (carpeta ' + biblioteca[i].carpeta + ').';
  }
  function estado() {
    carga();
    if (viendo >= 0) {
      const v = biblioteca[viendo];
      return '🎬 Reproduciendo "' + v.titulo + '" — ' + mmss(video && video.currentTime ? video.currentTime : 0) + ' / ' + mmss(v.duracion / 1000) + '.';
    }
    return 'Tengo ' + biblioteca.length + ' vídeos en ' + carpetas.length +
      ' carpetas: ' + carpetas.slice(0, 5).map(k => k.nombre + ' (' + k.videos.length + ')').join(', ') +
      (carpetas.length > 5 ? '…' : '') + '. Dime "pon el video [nombre]".';
  }

  function enganchar() {
    if (typeof window.abrirModal !== 'function') { setTimeout(enganchar, 300); return; }
    if (window.abrirModal.__video) return;
    const _am = window.abrirModal;
    window.abrirModal = function (id) {
      const r = _am.apply(window, arguments);
      if (id === 'video') { carpetaActual = -1; renderVideo(); }
      return r;
    };
    window.abrirModal.__video = true;
  }
  enganchar();

  window.ANIA_VIDEO = { carga, abre, abrePorNombre, estado, renderVideo, cierra };
})();
