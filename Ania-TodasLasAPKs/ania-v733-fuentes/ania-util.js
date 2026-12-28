// ═══════════════════════════════════════════════════════════════════
//  ANIA UTIL v1.0 (v7.33) — CONECTOR DE CHAT/VOZ DE LAS NUEVAS
//  HABILIDADES + MODAL UTILIDADES
//  Gancho al inicio del pipeline (igual que media/notas): ortografía,
//  sentimiento, conversor, calculadora y QR responden por voz también.
//  Referencias de la investigación: repos libres citados en cada módulo.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
  }
  function abre(id) {
    if (typeof window.abrirModal === 'function') window.abrirModal(id);
  }
  let pestana = 'orto';

  function renderUtil() {
    const p = document.getElementById('utilCuerpo');
    if (!p) return;
    const tabs = [
      ['orto', '✍ ORTOGRAFÍA'], ['sentir', '💭 ÁNIMO'],
      ['conv', '📐 UNIDADES'], ['mate', '🧮 CÁLCULO'],
      ['qr', '🔳 QR']
    ];
    let h = '<div class="row" style="gap:6px;flex-wrap:wrap;margin-bottom:10px">' +
      tabs.map(t => '<button class="btn sm ' + (pestana === t[0] ? 'accent' : '') +
        '" data-util-tab="' + t[0] + '">' + t[1] + '</button>').join('') + '</div>';
    h += '<div id="utilPanel"></div>';
    p.innerHTML = h;
    const panel = document.getElementById('utilPanel');
    document.querySelectorAll('[data-util-tab]').forEach(b => {
      b.onclick = () => { pestana = b.dataset.utilTab; renderUtil(); };
    });
    if (pestana === 'orto') {
      panel.innerHTML = '<textarea id="utilOrtoIn" class="field" rows="4" placeholder="Pega o escribe el texto a revisar…"></textarea>' +
        '<div class="row" style="gap:6px;margin-top:8px">' +
        '<button class="btn accent sm" id="utilOrtoGo">REVISAR</button>' +
        '<button class="btn sm" id="utilOrtoTodo">corregir lo automático</button>' +
        '<button class="btn sm" id="utilOrtoAprende">aprender palabra</button></div>' +
        '<div id="utilOrtoRes" style="margin-top:10px;font-size:13px"></div>' +
        '<p class="dim" style="margin-top:8px;font-size:11.5px">Léxico: ' +
        (window.ANIA_ORTO ? ANIA_ORTO.vocabulario() : 0) +
        ' palabras + las que me enseñes. Señalo ortografía, repeticiones, espacios, confusas y puntuación.</p>';
      const go = () => {
        const txt = document.getElementById('utilOrtoIn').value;
        document.getElementById('utilOrtoRes').innerHTML =
          ANIA_ORTO.revisa(txt).length
            ? '<pre style="white-space:pre-wrap;font-family:inherit">' + ANIA_ORTO.informe(txt) + '</pre>'
            : '<span style="color:#38f8c8">✍ ' + ANIA_ORTO.informe(txt) + '</span>';
      };
      document.getElementById('utilOrtoGo').onclick = go;
      document.getElementById('utilOrtoTodo').onclick = () => {
        document.getElementById('utilOrtoIn').value = ANIA_ORTO.aplicaTodo(document.getElementById('utilOrtoIn').value);
        go();
      };
      document.getElementById('utilOrtoAprende').onclick = () => {
        const w = prompt('Palabra que debo aprender:');
        if (w) toast(ANIA_ORTO.aprende(w));
      };
    } else if (pestana === 'sentir') {
      ANIA_SENTIR.render(panel);
    } else if (pestana === 'conv') {
      ANIA_CONV.render(panel);
    } else if (pestana === 'mate') {
      ANIA_MATE.render(panel);
    } else if (pestana === 'qr') {
      panel.innerHTML = '<input id="utilQrIn" class="field" placeholder="Texto, enlace o nombre de nota…">' +
        '<div class="row" style="gap:6px;margin-top:8px">' +
        '<button class="btn accent sm" id="utilQrGo">GENERAR QR</button>' +
        '<button class="btn sm" id="utilQrNota">desde una nota</button></div>' +
        '<div id="utilQrRes" style="margin-top:12px;text-align:center"></div>' +
        '<p class="dim" style="margin-top:8px;font-size:11.5px">Motor: qrcode-generator de Kazuhiko Arase (MIT), 100% offline.</p>';
      const dibuja = (texto) => {
        try {
          const qr = window.qrcode ? qrcode(0, 'M') : null;
          if (!qr) { document.getElementById('utilQrRes').textContent = 'Motor QR no disponible.'; return; }
          qr.addData(texto);
          qr.make();
          const modulos = qr.getModuleCount(), px = 5;
          const c = document.createElement('canvas');
          const margen = 16;
          c.width = c.height = modulos * px + margen * 2;
          const ctx = c.getContext('2d');
          ctx.fillStyle = '#f5f8fc';
          ctx.fillRect(0, 0, c.width, c.height);
          ctx.fillStyle = '#0a1628';
          for (let r = 0; r < modulos; r++) {
            for (let cc = 0; cc < modulos; cc++) {
              if (qr.isDark(r, cc)) ctx.fillRect(margen + cc * px, margen + r * px, px, px);
            }
          }
          document.getElementById('utilQrRes').innerHTML = '';
          document.getElementById('utilQrRes').appendChild(c);
          const dl = document.createElement('button');
          dl.className = 'btn sm';
          dl.style.marginTop = '8px';
          dl.textContent = 'descargar PNG';
          dl.onclick = () => {
            const a = document.createElement('a');
            a.href = c.toDataURL('image/png');
            a.download = 'qr-ania.png';
            a.click();
          };
          document.getElementById('utilQrRes').appendChild(dl);
        } catch (e) {
          document.getElementById('utilQrRes').textContent = 'Texto demasiado largo para un QR.';
        }
      };
      document.getElementById('utilQrGo').onclick = () => {
        const t = document.getElementById('utilQrIn').value.trim();
        if (!t) { toast('Escribe primero el contenido del QR.'); return; }
        dibuja(t);
      };
      document.getElementById('utilQrNota').onclick = () => {
        if (window.ANIA_NOTAS && ANIA_NOTAS.busca) {
          const w = prompt('Nombre de la nota para el QR:');
          const res = w ? ANIA_NOTAS.busca(w) : [];
          if (res.length) dibuja(res[0].titulo + '\n' + (res[0].cuerpo || ''));
          else toast('No encontré esa nota.');
        }
      };
    }
  }

  function enganchar() {
    if (typeof window.abrirModal !== 'function') { setTimeout(enganchar, 300); return; }
    if (window.abrirModal.__util) return;
    const _am = window.abrirModal;
    window.abrirModal = function (id) {
      const r = _am.apply(window, arguments);
      if (id === 'util') renderUtil();
      return r;
    };
    window.abrirModal.__util = true;
  }
  enganchar();

  function intento(texto) {
    try {
      const t = norm(texto);
      if (!t) return null;
      let m;
      // ── ortografía ──
      m = t.match(/^(?:revisa|revision|revisión|checa|checkea)[:\s]+([\s\S]{3,600})$/);
      if (m) return ANIA_ORTO.informe(m[1]);
      if (/^(?:revisa|chequea)\s+(?:el\s+texto|esto|la\s+transcripcion|transcripción)$/.test(t)) {
        const ta = document.getElementById('trTexto');
        if (ta && ta.value.trim()) {
          abre('transcribir');
          setTimeout(() => ANIA_ORTO.revisaTextarea(), 200);
          return ANIA_ORTO.informe(ta.value);
        }
        return 'El documento de transcripción está vacío — dicta algo primero.';
      }
      m = t.match(/^(?:corrige|corregir|arregla)[:\s]+([\s\S]{3,600})$/);
      if (m) {
        const corregido = ANIA_ORTO.aplicaTodo(m[1]);
        return '✍ Corregido lo automático:\n' + corregido;
      }
      m = t.match(/^(?:aprende|aprendete|apréndete)\s+(?:la\s+)?(?:palabra\s+)?([a-zñáéíóúü]{2,24})$/);
      if (m) return ANIA_ORTO.aprende(m[1]);
      if (/vocabulario|cuantas palabras|cuántas palabras/.test(t) && /leccion|ortograf|vocabular/.test(t)) {
        return '🔤 Mi vocabulario ortográfico tiene ' + ANIA_ORTO.vocabulario() +
          ' palabras (' + ANIA_ORTO.mias().length + ' aprendidas de ti).';
      }
      // ── sentimiento ──
      m = t.match(/^(?:como me siento|cómo me siento|mi animo|mi ánimo|como estoy|cómo estoy|analiza mi animo|analiza mi ánimo|como me ves|cómo me ves)$/);
      if (m) return ANIA_SENTIR.resumen();
      m = t.match(/^(?:me siento|estoy|me veo)\s+(.{2,60})$/);
      if (m) {
        const r = ANIA_SENTIR.respuesta(texto);
        if (r) return r;
        return 'Te escucho — cuéntame más y lo leo con calma.';
      }
      // ── conversor ──
      const rc = ANIA_CONV.intento(t);
      if (rc && (rc.startsWith('📐') || rc.startsWith('No puedo pasar'))) return rc;
      // ── calculadora (incondicional: ANIA_MATE filtra por dentro) ──
      const rm = ANIA_MATE.intento(t);
      if (rm) return rm;
      // ── QR ──
      m = t.match(/^(?:genera|generar|hazme|haz)\s+(?:un\s+)?qr(?:\s+(?:de|del|con|para)\s+)?([\s\S]{2,120})$/);
      if (m) {
        abre('util');
        pestana = 'qr';
        setTimeout(() => { renderUtil(); const i = document.getElementById('utilQrIn'); if (i) { i.value = m[1]; const b = document.getElementById('utilQrGo'); if (b) b.click(); } }, 250);
        return '🔳 Generando el QR de: "' + m[1] + '" — lo tienes en el panel para descargar.';
      }
      if (/^(?:qr|codigo qr|código qr)$/.test(t)) {
        abre('util');
        pestana = 'qr';
        setTimeout(renderUtil, 200);
        return '🔳 Generador de QR listo — escribe el contenido y descarga el PNG.';
      }
      if (/^(?:utilidades|herramientas)$/.test(t)) {
        abre('util');
        return '🧰 Mis utilidades: ortografía, ánimo, unidades, cálculo y QR. ¿Cuál abrimos?';
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  window.ANIA_UTIL = { intento, renderUtil };
})();
