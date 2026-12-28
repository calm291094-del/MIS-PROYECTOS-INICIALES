// ═══════════════════════════════════════════════════════════════════
//  ANIA TRANSCRIPTOR PRO (v2.0) · lógica principal
//  Hereda el dictado offline de la v1.4 (Vosk por el puente AniaTrans)
//  y añade: 8 plantillas, metadatos, generador de documentos, historial
//  local, bloqueo con PIN y exportación Word/PDF/TXT/Markdown.
//  Funciona TAMBIÉN sin puente (navegador/PC): exportación por descarga
//  e impresión; el dictado por voz es exclusivo de la app Android.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';
  var B = window.AniaTrans;          // puente Android (null en navegador)
  var ES_APP = !!B;
  var $ = function (id) { return document.getElementById(id); };

  var EDITOR = $('editor'), ESTADO = $('estado');
  var escuchando = false;
  var tamFuente = 16;

  // ═════════ estado de la Pro ═════════
  var plantilla = 'blanco';
  var meta = { titulo: '', fecha: '', participantes: '' };
  try {
    plantilla = localStorage.getItem('trans_plantilla') || 'blanco';
    meta = JSON.parse(localStorage.getItem('trans_meta') || '{}');
  } catch (e) { }

  function guardaEstado() {
    try {
      localStorage.setItem('trans_plantilla', plantilla);
      localStorage.setItem('trans_meta', JSON.stringify(meta));
    } catch (e) { }
  }

  function plantillaActual() { return window.ANIA_TPL ? ANIA_TPL.por(plantilla) : null; }

  function pintaChip() {
    var p = plantillaActual();
    $('plantChip').textContent = '🧩 Plantilla: ' + (p ? p.nombre : '—') + ' ▾';
  }

  // ═════════ HISTORIAL (localStorage, hasta 50 documentos) ═════════
  function hist() {
    try { return JSON.parse(localStorage.getItem('trans_historial') || '[]'); }
    catch (e) { return []; }
  }
  function histGuarda(lista) {
    try { localStorage.setItem('trans_historial', JSON.stringify(lista.slice(0, 50))); } catch (e) { }
  }
  function histAgrega(titulo, texto, plant) {
    var l = hist();
    l.unshift({ id: Date.now(), f: new Date().toLocaleString('es'),
      titulo: titulo || 'Documento sin título', plantilla: plant || plantilla, texto: texto });
    histGuarda(l);
  }
  window.modalHist = function () {
    var c = $('listaHist');
    c.innerHTML = '';
    var l = hist();
    if (!l.length) c.innerHTML = '<p class="dim">Todavía no hay documentos en el historial.</p>';
    l.forEach(function (x) {
      var b = document.createElement('button');
      b.className = 'item';
      b.innerHTML = '<b>' + esc(x.titulo) + '</b> <small>· ' + esc(x.f) + ' · ' +
        esc(x.plantilla) + ' · ' + Math.round(x.texto.length / 10.24) / 100 + ' KB</small>';
      b.onclick = function () {
        EDITOR.value = x.texto;
        $('título').value = x.titulo;
        plantilla = x.plantilla || 'blanco';
        guardaEstado(); pintaChip(); actualizaStats();
        cierra('mHist');
        di('📂 Documento abierto del historial.');
      };
      c.appendChild(b);
      var del = document.createElement('button');
      del.className = 'btn mini';
      del.textContent = '🗑 borrar "' + x.titulo + '"';
      del.style.cssText = 'width:100%;margin:-3px 0 10px';
      del.onclick = function () {
        histGuarda(hist().filter(function (y) { return y.id !== x.id; }));
        window.modalHist();
      };
      c.appendChild(del);
    });
    $('mHist').classList.add('open');
  };
  window.vaciarHist = function () {
    if (!hist().length || confirm('¿Vaciar TODO el historial de documentos?')) histGuarda([]);
    window.modalHist();
  };

  // ═════════ PIN (hash local, nunca sale del móvil) ═════════
  function hashPin(p) {
    // FNV-1a con sal fija: candado de privacidad local, no banca
    var h = 2166136261, s = 'ania-pro·' + p + '·2026';
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = (h * 16777619) >>> 0;
    }
    return String(h);
  }
  function pinGuardado() {
    try { return localStorage.getItem('trans_pin') || ''; } catch (e) { return ''; }
  }
  function armaTeclado() {
    var t = $('teclado');
    t.innerHTML = '';
    ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'borrar', '0', 'ok'].forEach(function (k) {
      var b = document.createElement('div');
      b.className = 'tecla';
      b.textContent = k === 'borrar' ? '⌫' : k === 'ok' ? '✔' : k;
      b.onclick = function () { tecla(k); };
      t.appendChild(b);
    });
  }
  var pinTecleado = '';
  function tecla(k) {
    if (k === 'borrar') pinTecleado = pinTecleado.slice(0, -1);
    else if (k === 'ok') {
      if (hashPin(pinTecleado) === pinGuardado()) {
        $('pin').classList.remove('open');
        pinTecleado = '';
        $('pinPuntos').textContent = '';
      } else {
        $('pinPuntos').textContent = '✗ intenta otra vez';
        pinTecleado = '';
        setTimeout(function () { $('pinPuntos').textContent = ''; }, 900);
      }
      return;
    } else if (pinTecleado.length < 6) pinTecleado += k;
    $('pinPuntos').textContent = '••••••'.slice(0, pinTecleado.length).replace(/•/g, '●');
    if (pinTecleado.length >= 4 && hashPin(pinTecleado) === pinGuardado()) {
      // PIN de la longitud exacta: entra solo con ✔ para permitir 4 o 6 dígitos
    }
  }
  function candado() {
    if (!pinGuardado()) return;
    armaTeclado();
    $('pin').classList.add('open');
  }

  // ═════════ BOOT + ARRANQUE ═════════
  (function () {
    var boot = $('boot');
    if (!boot) return;
    var despierta = function () {
      if (boot.classList.contains('ida')) return;
      boot.classList.add('ida');
      setTimeout(function () { if (boot.parentNode) boot.parentNode.removeChild(boot); }, 720);
      candado();               // el PIN se pide al entrar, tras el reactor
    };
    boot.addEventListener('click', despierta);
    boot.addEventListener('touchend', despierta);
    boot.addEventListener('pointerup', despierta);
  })();

  var borrador = null;
  try { borrador = localStorage.getItem('trans_borrador'); } catch (e) { }
  if (borrador) EDITOR.value = borrador;
  if (meta.titulo) $('título').value = meta.titulo;
  actualizaStats();
  pintaChip();
  if (ES_APP && B.preparar) B.preparar();

  setInterval(function () {
    try { localStorage.setItem('trans_borrador', EDITOR.value); } catch (e) { }
  }, 4000);

  function actualizaStats() {
    var t = EDITOR.value;
    var p = t.trim() ? t.trim().split(/\s+/).length : 0;
    $('stats').textContent = p + ' palabras · ' + t.length + ' caracteres';
  }
  EDITOR.addEventListener('input', actualizaStats);

  function di(msg) { ESTADO.innerHTML = msg; }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // ═════════ DICTADO (Vosk offline; solo en la app) ═════════
  window.__microListo = function () { if (window.__reintenta) window.__reintenta(); };

  window.dictar = function () {
    if (!ES_APP) {
      di('🎤 El dictado por voz vive en la app de Android (modelo offline dentro de la APK). Aquí escribe o pega el texto y usa las plantillas igual.');
      return;
    }
    if (escuchando) {
      B.parar();
      if (window.__pollModelo) { clearInterval(window.__pollModelo); window.__pollModelo = null; }
      escuchando = false;
      $('bDictar').textContent = '🎙 DICTAR';
      $('bDictar').classList.remove('activo');
      di('Detenido. Todo lo dictado ya está en el texto, listo para corregir.');
      return;
    }
    window.__reintenta = function () { window.__reintenta = null; window.dictar(); };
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
    di('🎤 Escuchando… habla con naturalidad. Comandos: "nueva línea", "nuevo párrafo", "coma", "borra todo", "genera el documento", "guarda el trabajo".');
  };

  window.__parcial = function (t) {
    di('🎤 <span class="parcial">' + esc(t) + '</span>');
  };
  window.__final = function (t) {
    procesaComando(t.toLowerCase());
    actualizaStats();
    try { if (window.ANIA_ORTO) ANIA_ORTO.revisaEditor(); } catch (e) { }
  };
  window.__vozError = function (e) {
    escuchando = false;
    $('bDictar').textContent = '🎙 DICTAR';
    $('bDictar').classList.remove('activo');
    di('⚠ Problema con el micrófono: ' + esc(e));
  };

  function procesaComando(t) {
    // ortografía por voz (port de Ania v7.33)
    if (/revisa el texto|revisar el texto|revisa todo|checa el texto/.test(t)) { revisaAhora(); return; }
    if (/corrige el texto|corregir el texto|corrige todo|arregla el texto/.test(t)) { corrigeAhora(); return; }
    var mAp = t.match(/aprende la palabra ([a-zñáéíóúü]{2,24})/);
    if (mAp && window.ANIA_ORTO) { di(ANIA_ORTO.aprende(mAp[1])); return; }
    // Pro: generar documento por voz
    if (/genera el documento|generar documento|arma el documento|haz el documento/.test(t)) {
      generarDoc(); return;
    }
    if (/borra todo|borrar todo/.test(t)) { EDITOR.value = ''; di('🧹 Texto borrado.'); return; }
    if (/guarda el trabajo|guardar trabajo/.test(t)) { guardarAhora(); return; }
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
    var necesitaEspacio = v.length && !/[\s\n]$/.test(v) && !/[,]$/.test(v);
    var nuevo = v + (necesitaEspacio ? ' ' : '') + t;
    nuevo = nuevo.replace(/(^|[.!?]\s+)([a-záéíóúñü])/g, function (m, a, b) { return a + b.toUpperCase(); });
    return nuevo;
  }

  // ═════════ ORTOGRAFÍA (v1.4) ═════════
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

  // ═════════ PLANTILLAS · selector ═════════
  window.modalPlantillas = function () {
    if (!window.ANIA_TPL) { di('⚠ Las plantillas no están cargadas.'); return; }
    var c = $('listaPlant');
    c.innerHTML = '';
    ANIA_TPL.listar().forEach(function (p) {
      var b = document.createElement('button');
      b.className = 'tpl' + (p.clave === plantilla ? ' sel' : '');
      b.innerHTML = '<span class="icono">' + p.icono + '</span> <b>' + esc(p.nombre) + '</b>' +
        (p.clave === plantilla ? ' ✔' : '') + '<p>' + esc(p.desc) + '</p>';
      b.onclick = function () {
        plantilla = p.clave;
        guardaEstado();
        pintaChip();
        cierra('mPlant');
        di('🧩 Plantilla "' + p.nombre + '" lista. Rellena 📋 METADATOS y toca ✨ GENERAR.');
        modalMeta();
      };
      c.appendChild(b);
    });
    $('mPlant').classList.add('open');
  };

  // ═════════ METADATOS · formulario dinámico ═════════
  window.modalMeta = function () {
    var p = plantillaActual();
    if (!p) return;
    var c = $('camposMeta');
    c.innerHTML = '';
    p.campos.forEach(function (cam) {
      var l = document.createElement('label');
      l.textContent = cam.label;
      c.appendChild(l);
      var i = document.createElement('input');
      i.id = 'meta_' + cam.id;
      i.placeholder = cam.placeholder || '';
      if (cam.id === 'fecha' && !meta.fecha) { i.value = ANIA_TPL.hoy(); }
      else i.value = meta[cam.id] || '';
      c.appendChild(i);
    });
    $('mMeta').classList.add('open');
  };
  window.guardaMeta = function () {
    var p = plantillaActual();
    if (!p) return;
    p.campos.forEach(function (cam) {
      var i = $('meta_' + cam.id);
      if (i) meta[cam.id] = i.value.trim();
    });
    if (meta.titulo) $('título').value = meta.titulo;
    guardaEstado();
    cierra('mMeta');
    di('📋 Datos guardados. Ahora dicta/pega la transcripción y toca ✨ GENERAR DOCUMENTO.');
  };

  // ═════════ GENERAR DOCUMENTO (plantilla + metadatos + texto) ═════════
  function metaCompleta() {
    var p = plantillaActual();
    if (!p) return false;
    return !!(meta.titulo && meta.fecha);
  }

  window.generarDoc = function () {
    if (!window.ANIA_TPL) { di('⚠ Las plantillas no están cargadas.'); return; }
    if (!EDITOR.value.trim()) { di('Dicta o pega primero la transcripción; luego GENERO el documento.'); return; }
    if (!metaCompleta()) { di('📋 Faltan los datos del documento (título y fecha) — rellénalos:'); modalMeta(); return; }
    meta.titulo = $('título').value.trim() || meta.titulo;
    var e = ANIA_TPL.estructura(plantilla, meta, EDITOR.value);
    var txt = ANIA_TPL.texto(e);
    EDITOR.value = txt;
    actualizaStats();
    histAgrega(e.datos[0].replace(/^Título: /, ''), txt, plantilla);
    di('✨ Documento generado con la plantilla "' + e.plantilla + '" — corrigelo aquí mismo si quieres y expórtalo (Word · PDF · TXT · Markdown). Guardado en el historial.');
  };

  // ═════════ EXPORTAR ═════════
  function nombreActual() {
    var t = $('título').value.trim();
    return t || 'Documento sin título';
  }

  function despuesDeExportar(bien, archivo) {
    if (!bien) return;
    var limpiar = false;
    try { limpiar = $('cfgBorrarVoz').checked; } catch (e) { }
    if (limpiar) {
      try { localStorage.removeItem('trans_borrador'); } catch (e) { }
    }
    if (ES_APP && archivo) {
      var compartir = confirm(archivo + ' creado con éxito.\n\n¿Abrir el menú para ENVIARLO por WhatsApp, correo o cable?');
      if (compartir) B.compartir(archivo);
    }
  }

  // ── exportación en navegador/PC (sin puente): descargas e impresión ──
  function descarga(nombre, contenido, mime) {
    var blob = new Blob([contenido], { type: mime || 'text/plain;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = nombre;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  }
  function docWordHtml(e) {
    // Word abre HTML con extensión .doc (formato clásico, sin dependencias)
    var l = ['<html><head><meta charset="utf-8"><title>' + esc(nombreActual()) + '</title></head><body>'];
    l.push('<h2>' + esc(e.encabezado.replace('■ ', '')) + '</h2>');
    e.datos.forEach(function (d) { l.push('<p><b>' + esc(d) + '</b></p>'); });
    e.secciones.forEach(function (s) {
      l.push('<h3>' + esc(s.titulo) + '</h3>');
      s.lineas.forEach(function (li) { l.push('<p>' + esc(li) + '</p>'); });
    });
    l.push('<p><i>' + esc(e.creador) + '</i></p></body></html>');
    return l.join('\n');
  }
  function imprimirPdf(e) {
    var w = window.open('', '_blank');
    if (!w) { di('⚠ El navegador bloqueó la ventana de impresión — usa TXT o Markdown.'); return; }
    w.document.write('<html><head><meta charset="utf-8"><title>' + esc(nombreActual()) +
      '</title><style>body{font-family:Georgia,serif;margin:48px;line-height:1.5}' +
      'h2{border-bottom:2px solid #333;padding-bottom:6px}h3{margin:18px 0 6px}</style></head><body>' +
      docWordHtml(e).replace(/^<html>.*?<body>/, '').replace(/<\/body><\/html>$/, '') +
      '</body></html>');
    w.document.close();
    w.focus();
    w.print();
  }

  window.exportar = function (tipo) {
    if (!EDITOR.value.trim()) { di('No hay nada que exportar: dicta, escribe o GENERA el documento primero.'); return; }
    // ── en la app Android: puente nativo (Word docx, PDF, TXT) ──
    if (ES_APP) {
      var texto = EDITOR.value, nombre = nombreActual();
      var r;
      if (tipo === 'md') {
        // Markdown se guarda como .md por el mismo canal TXT
        var e0 = ANIA_TPL.estructura(plantilla, meta, texto);
        r = B.exportarTxt(nombre + '.md', ANIA_TPL.markdown(e0));
      } else if (tipo === 'word') r = B.exportarWord(nombre, texto);
      else if (tipo === 'pdf') r = B.exportarPdf(nombre, texto);
      else r = B.exportarTxt(nombre, texto);
      if (String(r).indexOf('ok:') === 0) {
        var archivo = String(r).slice(3);
        di('✅ ' + esc(archivo) + ' creado. ¿Lo envías?');
        despuesDeExportar(true, archivo);
      } else di('⚠ No pude crear el archivo: ' + esc(r));
      return;
    }
    // ── en navegador/PC: generación local ──
    if (!window.ANIA_TPL) { di('⚠ Falta el módulo de plantillas.'); return; }
    try {
      var e = ANIA_TPL.estructura(plantilla, meta, EDITOR.value);
      var n = nombreActual().replace(/[^\w\- áéíóúñü().]/gi, '_');
      if (tipo === 'txt') { descarga(n + '.txt', EDITOR.value); di('📝 .txt descargado.'); }
      else if (tipo === 'md') { descarga(n + '.md', ANIA_TPL.markdown(e)); di('🔻 .md descargado.'); }
      else if (tipo === 'word') { descarga(n + '.doc', docWordHtml(e), 'application/msword'); di('📄 .doc descargado (ábrelo en Word).'); }
      else { imprimirPdf(e); di('📕 Elige "Guardar como PDF" en la ventana de impresión.'); }
      despuesDeExportar(true, null);
    } catch (err) {
      di('⚠ No pude exportar aquí: ' + esc(err && err.message || err));
    }
  };

  // ═════════ GUARDAR / TRABAJOS (puente) + historial local ═════════
  window.guardarAhora = function () {
    histAgrega(nombreActual(), EDITOR.value, plantilla);
    if (ES_APP && B.guardar) {
      var r = B.guardar(nombreActual(), EDITOR.value);
      di(r === 'ok' ? '💾 "' + esc(nombreActual()) + '" guardado en tu móvil y en el historial.' : '⚠ ' + esc(r));
    } else {
      di('💾 Guardado en el historial de este dispositivo.');
    }
  };

  // ═════════ DICCIONARIO (puente) ═════════
  window.modalDicc = function () {
    $('dicc').value = ES_APP ? (B.diccionario() || '') : '';
    if (!ES_APP) $('dicc').disabled = true;
    $('mDicc').classList.add('open');
  };
  window.guardaDicc = function () {
    if (!ES_APP) { di('📖 El diccionario del reconocimiento funciona dentro de la app Android.'); cierra('mDicc'); return; }
    var r = B.setDiccionario($('dicc').value);
    cierra('mDicc');
    if (escuchando) { B.parar(); escuchando = false; $('bDictar').textContent = '🎙 DICTAR'; $('bDictar').classList.remove('activo'); }
    di(r === 'ok' ? '📖 Diccionario guardado: la próxima vez que dictes lo uso con precisión total. Pulsa DICTAR de nuevo.' : '⚠ ' + esc(r));
  };
  window.vaciarDicc = function () {
    if (!ES_APP) return;
    $('dicc').value = '';
    B.setDiccionario('');
    cierra('mDicc');
    di('📖 Español completo activado (reconozco todas las palabras).');
  };

  // ═════════ AJUSTES · PIN y borrado al exportar ═════════
  window.modalAjustes = function () {
    $('pinNuevo').value = '';
    try { $('cfgBorrarVoz').checked = localStorage.getItem('trans_borrarvoz') === '1'; } catch (e) { }
    $('mAjustes').classList.add('open');
  };
  window.guardaAjustes = function () {
    var pin = $('pinNuevo').value.trim();
    if (pin && (pin.length < 4 || !/^\d+$/.test(pin))) { di('⚠ El PIN debe ser de 4 a 6 dígitos numéricos.'); return; }
    try {
      if (pin) localStorage.setItem('trans_pin', hashPin(pin));
      localStorage.setItem('trans_borrarvoz', $('cfgBorrarVoz').checked ? '1' : '0');
    } catch (e) { }
    cierra('mAjustes');
    di(pin ? '🔒 PIN activado: la próxima vez que entres lo pedirá.' : '⚙ Ajustes guardados.');
  };
  window.quitaPin = function () {
    try { localStorage.removeItem('trans_pin'); } catch (e) { }
    di('🔓 PIN quitado. La app entra sin bloqueo.');
  };

  // ═════════ VARIOS ═════════
  window.cierra = function (id) { $(id).classList.remove('open'); };
  window.limpiar = function () {
    if (!EDITOR.value || confirm('¿Borrar TODO el texto del editor?')) {
      EDITOR.value = '';
      try { localStorage.removeItem('trans_borrador'); } catch (e) { }
    }
    actualizaStats();
  };
  window.cambiarFuente = function () {
    tamFuente = tamFuente >= 22 ? 14 : tamFuente + 2;
    document.documentElement.style.setProperty('--fs', tamFuente + 'px');
    di('Tamaño de letra: ' + tamFuente + 'px.');
  };
})();
