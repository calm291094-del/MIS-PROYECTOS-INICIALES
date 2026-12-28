// ═══════════════════════════════════════════════════════════════════
//  ANIA MEDIA v1.0 (v7.32) — CONEXIÓN DE LOS MÓDULOS CON EL CHAT/VOZ
//  Un solo gancho al inicio del pipeline de conversación (igual que el
//  inventario): Ania entiende órdenes de música, vídeo y notas, sea por
//  teclado o por VOZ (el oído manda al chat el mismo texto).
//  Orden: notas → música → vídeo. Si nada coincide, devuelve null y el
//  resto del cerebro sigue normal.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
  }
  function abre(id) {
    if (typeof window.abrirModal === 'function') window.abrirModal(id);
  }

  function intento(texto) {
    try {
      const t = norm(texto);
      if (!t) return null;

      // ── notas (crear/listar/buscar/citar) ──
      if (window.ANIA_NOTAS && ANIA_NOTAS.intento) {
        const rn = ANIA_NOTAS.intento(texto);
        if (rn) return rn;
      }

      // ── música (si la orden no es de vídeo) ──
      const esVideo = /video|v[íi]deo|pelicula|pel[íi]cula|capitulo|cap[íi]tulo/.test(t) &&
        !/(musica|m[úu]sica|cancion|canción)/.test(t);
      if (window.ANIA_MUSICA && !esVideo) {
        const M = ANIA_MUSICA;
        let m;
        m = t.match(/^(?:pon|reproduce|escucha|quiero escuchar|quiero oir|quiero oír|dale)\s+(?:la\s+|el\s+|un\s+|una\s+)?(?:musica|música|cancion|canción|tema|pista|rolon|rolón)?\s*(?:de\s+|del\s+)?([a-zñ0-9 ]{0,40})$/);
        if (m) {
          abre('musica');
          const q = (m[1] || '').trim();
          return q ? M.tocar(q) : M.tocar('');
        }
        if (/^(?:pausa|pausar|para|parar|detener|stop)\s*(?:la\s+)?(?:musica|música)?$/.test(t)) {
          return M.pausa();
        }
        if (/^(?:sigue|continua|continúa|reanuda|dale al play|play)\s*(?:la\s+)?(?:musica|música)?$/.test(t)) {
          return M.sigue();
        }
        if (/^(?:siguiente|otra|pasame|pásame)\s*(?:cancion|canción|tema|pista)?$/.test(t)) {
          return M.siguiente();
        }
        if (/^(?:anterior|la anterior|atras|atrás|retrocede)\s*(?:cancion|canción|tema|pista)?$/.test(t)) {
          return M.anterior();
        }
        m = t.match(/(?:sube|baja)\s+(?:el\s+)?volumen(?:\s+(?:de\s+la\s+musica|música|a\s+([\d.,]+)\s*%?))?/);
        if (m) {
          if (m[1]) return M.volumen(m[1]);
          const sube = t.startsWith('sube');
          const v = sube ? Math.min(1, (ajusteVol() + 0.2)) : Math.max(0, (ajusteVol() - 0.2));
          return M.volumen(v);
        }
        m = t.match(/(?:temporizador|apag[óo]n|duerme)\s+(?:de\s+)?(?:musica|música\s+)?(?:en\s+)?([\d]+)\s*min/);
        if (m) return M.temporizador(m[1]);
        m = t.match(/(?:ecualizador|eq)\s+(plano|bajo|vocal|rock|treble)/);
        if (m) {
          M.ajustes && (M.ajustes().eq = m[1]);
          return '🎚 Ecualizador en ' + m[1] + '.';
        }
        if (/^(?:que|qué)\s+(estas|estás)\s+(escuchando|reproduciendo|sonando)/.test(t) ||
            /^que suena/.test(t)) {
          return M.estado();
        }
        if (/^(?:musica|música)$/.test(t)) {
          abre('musica');
          return M.estado();
        }
        if (/cuanta musica|cuánta música|cuantas canciones|cuántas canciones/.test(t)) {
          M.carga();
          const lib = M.biblioteca();
          return 'Tengo ' + lib.length + ' pistas en tu música. Dime "pon [nombre]" y arranco.';
        }
      }

      // ── vídeo ──
      if (window.ANIA_VIDEO) {
        const V = ANIA_VIDEO;
        let m;
        m = t.match(/^(?:pon|reproduce|mirar|quiero ver|dale)\s+(?:el\s+|la\s+|un\s+)?(?:video|vídeo|pelicula|película|capitulo|capítulo)\s*(?:de\s+)?([a-zñ0-9 ]{2,50})$/);
        if (m) {
          const r = V.abrePorNombre(m[1].trim());
          if (!r.startsWith('No tengo')) abre('video');
          return r;
        }
        if (/^(?:videos|vídeos)$/.test(t) || /^(?:que|qué)\s+videos|vídeos/.test(t)) {
          abre('video');
          return V.estado();
        }
        if (/^(?:para|pausa|pausar)\s*(?:el\s+)?(?:video|vídeo)$/.test(t)) {
          V.cierra();
          return 'Vídeo cerrado.';
        }
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  let ultimoVol = 0.8;
  function ajusteVol() { return ultimoVol; }

  // hook del volumen para subir/bajar relativo
  const _origVolumen = window.ANIA_MUSICA ? null : null;
  if (window.ANIA_MUSICA) {
    const _vol = ANIA_MUSICA.volumen;
    ANIA_MUSICA.volumen = function (x) {
      const r = _vol(x);
      try { ultimoVol = parseFloat(r.match(/(\d+)%/)[1]) / 100 || ultimoVol; } catch (e) {}
      return r;
    };
  }

  window.ANIA_MEDIA = { intento };
})();
