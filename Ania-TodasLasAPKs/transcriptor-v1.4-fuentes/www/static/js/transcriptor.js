// ═══════════════════════════════════════════════════════════════════
//  ANIA TRANSCRIPTOR v1.0 — lógica del dictado (voz→texto offline)
//  · Comandos de voz: "nueva línea", "nuevo párrafo", "punto y aparte",
//    "punto y seguido", "coma", "borra todo", "guarda el trabajo"
//  · Mayúsculas y puntuación automáticas (editables a mano)
//  · Borradores con autosave y trabajos con nombre en el móvil
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';
  var B = window.AniaTrans;
  var $ = function (id) { return document.getElementById(id); };

  // ── DESPERTAR (v1.1): un toque en el reactor de runas arranca la app.
  //    En Ania esto lo hace su núcleo; aquí es independiente.
  (function () {
    var boot = $('boot');
    if (!boot) return;
    var despierta = function () {
      if (boot.classList.contains('ida')) return;
      boot.classList.add('ida');
      setTimeout(function () {
        if (boot.parentNode) boot.parentNode.removeChild(boot);
      }, 720);
    };
    boot.addEventListener('click', despierta);
    boot.addEventListener('touchend', despierta);
    boot.addEventListener('pointerup', despierta);
  })();

  var EDITOR = $('editor'), ESTADO = $('estado');
  var escuchando = false;
  var tamFuente = 16;

  // ── arranque ──
  var borrador = null;
  try { borrador = localStorage.getItem('trans_borrador'); } catch (e) { }
  if (borrador) { EDITOR.value = borrador; }
  actualizaStats();
  B.preparar();

  // ── guardado del borrador ──
  setInterval(function () {
    try { localStorage.setItem('trans_borrador', EDITOR.value); } catch (e) { }
  }, 4000);

  function nombreActual() {
    var t = $('título').value.trim();
    return t || 'Trabajo sin título';
  }

  function actualizaStats() {
    var t = EDITOR.value;
    var p = t.trim() ? t.trim().split(/\s+/).length : 0;
    $('stats').textContent = p + ' palabras · ' + t.length + ' caracteres';
  }
  EDITOR.addEventListener('input', actualizaStats);

  function di(msg) { ESTADO.innerHTML = msg; }

  // ── micrófono concedido → reintentar ──
  window.__microListo = function () { if (window.__reintenta) window.__reintenta(); };

  // ── DICTAR ──
  window.dictar = function () {
    if (escuchando) {
      B.parar();
      if (window.__pollModelo) { clearInterval(window.__pollModelo); window.__pollModelo = null; }
      escuchando = false;
      $('bDictar').textContent = '🎙 DICTAR';
      $('bDictar').classList.remove('activo');
      di('Detenido. Todo lo dictado ya está en el texto, listo para corregir.');
      return;
    }
    window.__reintenta = function () {
      window.__reintenta = null;
      window.dictar();
    };
    var r = B.escuchar();
    if (r === 'permiso') { di('Pido el permiso del micrófono…'); return; }
    if (r === 'preparando') {
      di('⏳ Preparando el modelo de voz — <b>solo la primera vez</b> (20-40 s). Espera…');
      if (window.__pollModelo) clearInterval(window.__pollModelo);
      window.__pollModelo = setInterval(function () {
        var e = B.vozLista();
        if (e === 'ok') {
          clearInterval(window.__pollModelo); window.__pollModelo = null;
          di('✅ Modelo listo. Iniciando dictado…');
          setTimeout(function () { if (!escuchando) window.dictar(); }, 300);
        } else if (String(e).indexOf('error:') === 0) {
          clearInterval(window.__pollModelo); window.__pollModelo = null;
          di('⚠ El modelo no pudo prepararse: ' + String(e).slice(6) + ' — vuelve a intentarlo; si persiste, reinstala la app.');
        }
      }, 2500);
      return;
    }
    if (String(r).indexOf('error:') === 0) { di('⚠ ' + String(r).slice(6)); return; }
    escuchando = true;
    $('bDictar').textContent = '⏹ PARAR';
    $('bDictar').classList.add('activo');
    di('🎤 Escuchando… habla con naturalidad. Comandos: "nueva línea", "nuevo párrafo", "punto y aparte", "coma", "borra todo", "guarda el trabajo".');
  };

  // ── resultados de Vosk (los manda el puente Java) ──
  window.__parcial = function (t) {
    di('🎤 <span class="parcial">' + t.replace(/</g, '&lt;') + '</span>');
  };
  window.__final = function (t) {
    procesaComando(t.toLowerCase());
    actualizaStats();
    // v1.4 · ortografía: revisión automática tras cada frase dictada
    try { if (window.ANIA_ORTO) ANIA_ORTO.revisaEditor(); } catch (e) { }
  };
  window.__vozError = function (e) {
    escuchando = false;
    $('bDictar').textContent = '🎙 DICTAR';
    $('bDictar').classList.remove('activo');
    di('⚠ Problema con el micrófono: ' + String(e).replace(/</g, '&lt;'));
  };

  function procesaComando(t) {
    // ── v1.4 · ortografía por voz (port de Ania v7.33) ──
    if (/revisa el texto|revisar el texto|revisa todo|checa el texto/.test(t)) {
      revisaAhora();
      return;
    }
    if (/corrige el texto|corregir el texto|corrige todo|arregla el texto/.test(t)) {
      corrigeAhora();
      return;
    }
    var mAp = t.match(/aprende la palabra ([a-zñáéíóúü]{2,24})/);
    if (mAp && window.ANIA_ORTO) {
      di(ANIA_ORTO.aprende(mAp[1]));
      return;
    }
    if (/borra todo|borrar todo/.test(t)) { EDITOR.value = ''; di('🧹 Texto borrado.'); return; }
    if (/guarda el trabajo|guarda el trabajo ahora|guardar trabajo/.test(t)) {
      guardarAhora();
      return;
    }
    if (/nueva línea|nuevo renglón/.test(t)) {
      EDITOR.value += EDITOR.value && !EDITOR.value.endsWith('\n') ? '\n' : '';
      return;
    }
    if (/nuevo párrafo|punto y aparte/.test(t)) {
      EDITOR.value = EDITOR.value.replace(/\s*$/, '') + '\n\n';
      return;
    }
    if (/punto y seguido|punto\.$/.test(t)) { EDITOR.value = agrega('. ' + t.replace(/punto y seguido|punto\.$/g, '')); return; }
    if (/^punto$| punto$/.test(t)) { EDITOR.value = agrega('.'); return; }
    if (/^coma$| coma$/.test(t)) { EDITOR.value = EDITOR.value.replace(/\s+$/, '') + ', '; return; }
    EDITOR.value = agrega(t);
  }

  function agrega(t) {
    if (!t) return EDITOR.value;
    var v = EDITOR.value;
    // v1.4: tras punto/signo sí va espacio (antes pegaba "muchoasere")
    var necesitaEspacio = v.length && !/[\s\n]$/.test(v) && !/[,]$/.test(v);
    var nuevo = v + (necesitaEspacio ? ' ' : '') + t;
    // mayúscula tras punto y al principio
    nuevo = nuevo.replace(/(^|[.!?]\s+)([a-záéíóúñü])/g, function (m, a, b) { return a + b.toUpperCase(); });
    return nuevo;
  }

  // ── v1.4 · ortografía: revisar y corregir (botón y voz) ──
  window.revisaAhora = function () {
    if (!window.ANIA_ORTO) { di('⚠ La ortografía no está cargada.'); return; }
    if (!EDITOR.value.trim()) { di('Dicta o escribe algo primero para revisarlo.'); return; }
    ANIA_ORTO.revisaEditor();
    var hs = ANIA_ORTO.revisa(EDITOR.value);
    di(hs.length
      ? '✍ ' + hs.length + ' detalle(s) señalado(s) en el panel de abajo — corrige con un toque o di "corrige el texto".'
      : '✍ Revisión limpia: sin errores (' + ANIA_ORTO.vocabulario() + ' palabras de vocabulario).');
  };
  window.corrigeAhora = function () {
    if (!window.ANIA_ORTO) { di('⚠ La ortografía no está cargada.'); return; }
    if (!EDITOR.value.trim()) { di('No hay texto que corregir.'); return; }
    EDITOR.value = ANIA_ORTO.aplicaTodo(EDITOR.value);
    actualizaStats();
    ANIA_ORTO.revisaEditor();
    di('✍ Corregido lo automático. Las confusas (haber/a ver…) las decides tú en el panel.');
  };

  // ── exportar ──
  window.exportar = function (tipo) {
    var r = (tipo === 'word' ? B.exportarWord(nombreActual(), EDITOR.value)
          : tipo === 'pdf' ? B.exportarPdf(nombreActual(), EDITOR.value)
          : B.exportarTxt(nombreActual(), EDITOR.value));
    if (String(r).indexOf('ok:') === 0) {
      var archivo = r.slice(3);
      di('✅ ' + archivo + ' creado. ¿Lo envías?');
      var compartir = confirm(archivo + ' creado con éxito.\n\n¿Abrir el menú para ENVIARLO por WhatsApp, correo o cable?');
      if (compartir) B.compartir(archivo);
    } else di('⚠ No pude crear el archivo: ' + r);
  };

  // ── guardar / trabajos ──
  window.guardarAhora = function () {
    var r = B.guardar(nombreActual(), EDITOR.value);
    di(r === 'ok' ? '💾 "' + nombreActual() + '" guardado en tu móvil.' : '⚠ ' + r);
  };

  window.modalTrabajos = function () {
    var lista = [];
    try { lista = JSON.parse(B.trabajos() || '[]'); } catch (e) { }
    var c = $('listaTrab');
    c.innerHTML = '';
    if (!lista.length) c.innerHTML = '<p class="dim">Todavía no hay trabajos guardados.</p>';
    lista.forEach(function (x) {
      var b = document.createElement('button');
      b.className = 'item';
      b.innerHTML = '<b>' + x.n.replace(/</g, '&lt;') + '</b> <small>· ' + x.f + ' · ' +
        Math.round(x.t / 102.4) / 10 + ' KB</small>';
      b.onclick = function () {
        var r = B.cargar(x.n);
        if (r.indexOf('texto:') === 0) {
          EDITOR.value = r.slice(6);
          $('título').value = x.n;
          actualizaStats();
          cierra('mTrab');
          di('📂 "' + x.n + '" abierto.');
        }
      };
      b.oncontextmenu = b.onlongpress = null;
      c.appendChild(b);
      var del = document.createElement('button');
      del.className = 'btn mini';
      del.textContent = '🗑 borrar "' + x.n + '"';
      del.style.cssText = 'width:100%;margin:-3px 0 10px';
      del.onclick = function () {
        if (confirm('¿Borrar "' + x.n + '"?')) { B.borrar(x.n); window.modalTrabajos(); }
      };
      c.appendChild(del);
    });
    $('mTrab').classList.add('open');
  };

  // ── diccionario ──
  window.modalDicc = function () {
    $('dicc').value = B.diccionario() || '';
    $('mDicc').classList.add('open');
  };
  window.guardaDicc = function () {
    var r = B.setDiccionario($('dicc').value);
    cierra('mDicc');
    if (escuchando) { B.parar(); escuchando = false; $('bDictar').textContent = '🎙 DICTAR'; $('bDictar').classList.remove('activo'); }
    di(r === 'ok' ? '📖 Diccionario guardado: la próxima vez que dictes lo uso con precisión total. Pulsa DICTAR de nuevo.' : '⚠ ' + r);
  };
  window.vaciarDicc = function () {
    $('dicc').value = '';
    B.setDiccionario('');
    cierra('mDicc');
    di('📖 Español completo activado (reconozco todas las palabras).');
  };

  // ── varios ──
  window.cierra = function (id) { $(id).classList.remove('open'); };
  window.limpiar = function () {
    if (!EDITOR.value || confirm('¿Borrar TODO el texto del editor?')) EDITOR.value = '';
    actualizaStats();
  };
  window.cambiarFuente = function () {
    tamFuente = tamFuente >= 22 ? 14 : tamFuente + 2;
    document.documentElement.style.setProperty('--fs', tamFuente + 'px');
    di('Tamaño de letra: ' + tamFuente + 'px.');
  };
})();
