// ═══════════════════════════════════════════════════════════════════
//  ANIA SENTIMIENTO v1.0 (v7.33) — LEE TU ÁNIMO Y TE ACOMPAÑA
//  Investigación aplicada: análisis de sentimiento tipo AFINN
//  (Finn Årup Nielsen, ODbL) como el módulo SentimentAnalyzer de
//  axa-group/nlp.js (MIT, soporta español con negaciones): palabras
//  con valor −5…+5, negaciones que invierten, intensificadores.
//  100% offline · guarda historial de tu ánimo en el teléfono.
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_sentir_v1';
  // léxico AFINN-ES curado (adaptación propia con atribución)
  const AFINN = {
    // positivos
    'feliz': 4, 'alegre': 4, 'contento': 3, 'alegría': 4, 'alegria': 4,
    'amor': 4, 'amo': 3, 'genial': 4, 'excelente': 4, 'perfecto': 4,
    'bueno': 2, 'buena': 2, 'bien': 2, 'maravilloso': 4, 'increíble': 4,
    'increible': 4, 'gracias': 2, 'gracias': 2, 'encanta': 3, 'encanto': 3,
    'risa': 3, 'reír': 3, 'reir': 3, 'sonrisa': 3, 'juego': 2, 'jugar': 2,
    'éxito': 3, 'exito': 3, 'logro': 3, 'orgullo': 3, 'orgullosa': 3,
    'esperanza': 3, 'mejor': 2, 'lindo': 3, 'hermosa': 3, 'hermoso': 3,
    'tranquilo': 2, 'calma': 2, 'paz': 3, 'salud': 3, 'ganas': 2,
    'sí': 1, 'apuesto': 2, 'divertido': 3, 'guapo': 3, 'adelante': 2,
    'vamos': 1, 'logré': 3, 'logre': 3, 'conseguí': 3, 'superé': 3,
    // negativos
    'triste': -4, 'tristeza': -4, 'mal': -2, 'mala': -2, 'horrible': -4,
    'terrible': -4, 'fatal': -4, 'odio': -4, 'molesto': -3, 'molestia': -3,
    'enojado': -4, 'ira': -4, 'rabia': -4, 'furioso': -4, 'cansado': -2,
    'agotado': -3, 'estres': -3, 'estrés': -3, 'ansiedad': -4, 'ansioso': -4,
    'miedo': -4, 'terror': -4, 'panico': -4, 'pánico': -4, 'llorar': -3,
    'llorando': -3, 'solo': -2, 'sola': -2, 'soledad': -4, 'vacío': -3,
    'vacio': -3, 'perder': -2, 'perdí': -3, 'perdida': -3, 'fallo': -2,
    'error': -2, 'problema': -2, 'problemas': -3, 'difícil': -2,
    'dificil': -2, 'imposible': -2, 'deuda': -3, 'deudas': -4, 'pobre': -3,
    'hambre': -3, 'enfermo': -3, 'enferma': -3, 'dolor': -4, 'duele': -3,
    'no': 0, 'nunca': -2, 'nadie': -3, 'nada': -2, 'culpa': -3,
    'fastidio': -2, 'aburrido': -2, 'preocupa': -3, 'preocupado': -3
  };
  const NEGACIONES = ['no', 'nunca', 'jamás', 'jamas', 'tampoco', 'ni'];
  const INTENSIFICADORES = { 'muy': 1.5, 'mucho': 1.5, 'bastante': 1.3,
    'súper': 1.8, 'super': 1.8, 'demasiado': 1.6, 'tan': 1.2 };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function evalua(texto) {
    const palabras = norm(texto).split(/\s+/).filter(Boolean);
    let score = 0, hits = 0, negado = false, mult = 1;
    for (const p of palabras) {
      const limpia = p.replace(/[.,;:¡!¿?"']/g, '');
      if (NEGACIONES.includes(limpia)) { negado = true; continue; }
      if (INTENSIFICADORES[limpia]) { mult *= INTENSIFICADORES[limpia]; continue; }
      const v = AFINN[limpia];
      if (v !== undefined && v !== 0) {
        let val = v * mult;
        if (negado) val = -val * 0.8;
        score += val;
        hits++;
        mult = 1; negado = false;
      }
    }
    return { score: Math.round(score * 10) / 10, hits, palabras: palabras.length };
  }
  function etiqueta(r) {
    if (!r.hits) return null;
    if (r.score >= 2) return { nombre: 'positivo', cara: '😊' };
    if (r.score > 0.4) return { nombre: 'positivo', cara: '🙂' };
    if (r.score <= -2) return { nombre: 'difícil', cara: '💔' };
    if (r.score < -0.4) return { nombre: 'algo bajo', cara: '🙁' };
    return { nombre: 'neutro', cara: '😐' };
  }
  function guarda(entrada, r) {
    try {
      const hist = JSON.parse(localStorage.getItem(CLAVE) || '[]');
      hist.push({ t: Date.now(), texto: String(entrada).slice(0, 120),
        score: r.score, hits: r.hits });
      localStorage.setItem(CLAVE, JSON.stringify(hist.slice(-60)));
    } catch (e) {}
  }
  function respuesta(texto) {
    const r = evalua(texto);
    const e = etiqueta(r);
    guarda(texto, r);
    if (!e) return null;
    if (e.nombre === 'positivo') {
      return '🙂 Me alegra leer eso — suena a ' + e.nombre + ' (puntuación ' + r.score +
        '). Me lo apunto en tu historial de ánimo. ¿Qué bien lo celebramos: música o una partida?';
    }
    if (e.nombre === 'difícil' || e.nombre === 'algo bajo') {
      return e.cara + ' Detecto que te sientes ' + e.nombre + ' (puntuación ' + r.score +
        '). Estoy aquí contigo, sin apuros. Si quieres, te leo tus notas bonitas, pongo tu música o ' +
        'anotamos juntos lo que te pesa para dejarlo más liviano.';
    }
    return '😐 Tu mensaje suena neutro. Si algo me quieres decir, aquí estoy.';
  }
  function resumen() {
    let hist = [];
    try { hist = JSON.parse(localStorage.getItem(CLAVE) || '[]'); } catch (e) {}
    if (!hist.length) return 'Aún no he detectado ánimos en nuestra conversación. Habla conmigo y lo iré leyendo.';
    const media = hist.reduce((a, x) => a + x.score, 0) / hist.length;
    const ult = hist.slice(-10);
    const media10 = ult.reduce((a, x) => a + x.score, 0) / ult.length;
    const tendencia = media10 > media + 0.3 ? 'subiendo 📈' : media10 < media - 0.3 ? 'bajando 📉' : 'estable ➖';
    let s = '💭 Tu historial de ánimo (' + hist.length + ' registros guardados):\n' +
      '· media total: ' + media.toFixed(2) + ' · últimos 10: ' + media10.toFixed(2) + ' · tendencia: ' + tendencia;
    for (const x of ult.slice(-4).reverse()) {
      const d = new Date(x.t);
      s += '\n· ' + d.getDate() + '/' + (d.getMonth() + 1) + ' ' +
        String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') +
        ' → ' + (x.score > 0.4 ? '🙂 +' : x.score < -0.4 ? '🙁 ' : '😐 ') + x.score +
        ' («' + (x.texto || '').slice(0, 40) + '…»)';
    }
    return s;
  }

  // ── pestaña en Utilidades ──
  function render(panel) {
    let hist = [];
    try { hist = JSON.parse(localStorage.getItem(CLAVE) || '[]'); } catch (e) {}
    const r = evalua(document.getElementById('utilSentInput') ? document.getElementById('utilSentInput').value : '');
    const e = etiqueta(r);
    let h = '<input id="utilSentInput" class="field" placeholder="Escribe cómo te sientes hoy…">' +
      '<div class="row" style="gap:6px;margin-top:8px">' +
      '<button class="btn accent sm" id="utilSentEval">¿cómo lo leo?</button>' +
      '<button class="btn sm" id="utilSentHist">historial</button></div>' +
      '<div id="utilSentRes" style="margin-top:10px;font-size:13px"></div>';
    if (e) h += '<div style="margin-top:10px;background:rgba(28,200,255,.07);border-radius:10px;padding:10px">' +
      e.cara + ' <b>lectura actual: ' + e.nombre + '</b> · puntuación ' + r.score +
      ' (' + r.hits + ' palabras con carga emocional de ' + r.palabras + ')</div>';
    h += '<div class="sect">ÚLTIMOS REGISTROS</div>';
    if (!hist.length) h += '<p class="dim">Todavía no hay registros.</p>';
    for (const x of hist.slice(-8).reverse()) {
      const d = new Date(x.t);
      h += '<div style="display:flex;justify-content:space-between;font-size:12.5px;padding:6px 8px;margin:4px 0;background:rgba(255,255,255,.04);border-radius:8px">' +
        '<span>' + d.getDate() + '/' + (d.getMonth() + 1) + ' · «' + esc((x.texto || '').slice(0, 46)) + '»</span>' +
        '<b style="color:' + (x.score > 0.4 ? '#38f8c8' : x.score < -0.4 ? '#ff5c6e' : '#9fb') + '">' +
        (x.score > 0 ? '+' : '') + x.score + '</b></div>';
    }
    panel.innerHTML = h;
    const ev = document.getElementById('utilSentEval');
    if (ev) ev.onclick = () => {
      const rr = evalua(document.getElementById('utilSentInput').value);
      const ee = etiqueta(rr);
      guarda(document.getElementById('utilSentInput').value, rr);
      document.getElementById('utilSentRes').innerHTML = ee
        ? '<b>' + ee.cara + ' ' + ee.nombre + '</b> · puntuación ' + rr.score + ' (' + rr.hits + ' señales) — guardado en tu historial.'
        : 'No detecto carga emocional clara en ese texto.';
    };
    const hs = document.getElementById('utilSentHist');
    if (hs) hs.onclick = () => { toast(resumen()); };
  }

  window.ANIA_SENTIR = { evalua, etiqueta, respuesta, resumen, render };
})();
