// ═══════════════════════════════════════════════════════════════════
//  ANIA CONVERSOR v1.0 (v7.33) — UNIDADES 100% OFFLINE
//  Masa, longitud, temperatura, volumen, datos y tiempo. Entiende
//  frases naturales: "convierte 3 kilos a libras", "10 c a f".
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  // factor → a la unidad base de cada magnitud
  const TABLAS = {
    masa: { base: 'kg', unidades: { kg: 1, kilo: 1, kilos: 1, kilogramo: 1, kilogramos: 1, g: 0.001, gramo: 0.001, gramos: 0.001, lb: 0.453592, libra: 0.453592, libras: 0.453592, oz: 0.0283495, onza: 0.0283495, onzas: 0.0283495, tonelada: 1000, toneladas: 1000, arroba: 11.5 } },
    longitud: { base: 'm', unidades: { m: 1, metro: 1, metros: 1, km: 1000, kilometro: 1000, kilometros: 1000, cm: 0.01, centimetro: 0.01, centimetros: 0.01, mm: 0.001, pulgada: 0.0254, pulgadas: 0.0254, pie: 0.3048, pies: 0.3048, milla: 1609.34, millas: 1609.34, yarda: 0.9144, yardas: 0.9144 } },
    volumen: { base: 'l', unidades: { l: 1, litro: 1, litros: 1, ml: 0.001, mililitro: 0.001, mililitros: 0.001, galon: 3.78541, galón: 3.78541, galones: 3.78541, taza: 0.236588, tazas: 0.236588, cucharada: 0.0147868, cucharadas: 0.0147868 } },
    datos: { base: 'GB', unidades: { kb: 0.000001, mb: 0.001, gb: 1, tb: 1000, byte: 0.000000001, bytes: 0.000000001, kilobyte: 0.000001, megabyte: 0.001, gigabyte: 1, terabyte: 1000 } },
    tiempo: { base: 'min', unidades: { seg: 1 / 60, segundo: 1 / 60, segundos: 1 / 60, min: 1, minuto: 1, minutos: 1, hora: 60, horas: 60, dia: 1440, día: 1440, dias: 1440, días: 1440, semana: 10080, semanas: 10080 } }
  };
  const TEMPERATURA = { c: 'c', celcius: 'c', celsius: 'c', centigrados: 'c', 'centígrados': 'c', f: 'f', fahrenheit: 'f', k: 'k', kelvin: 'k' };

  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }
  function bonito(n) {
    if (!isFinite(n)) return '—';
    if (Math.abs(n) >= 1000) return n.toLocaleString('es', { maximumFractionDigits: 2 });
    return Math.round(n * 10000) / 10000 + '';
  }
  function nombreTabla(alias) {
    for (const t of Object.keys(TABLAS)) {
      const u = TABLAS[t].unidades;
      if (u[alias] !== undefined) return t;
    }
    return null;
  }
  function nombreHumano(t, alias) {
    const nombres = { kg: 'kilogramos', g: 'gramos', lb: 'libras', oz: 'onzas', tonelada: 'toneladas', arroba: 'arrobas',
      m: 'metros', km: 'kilómetros', cm: 'centímetros', mm: 'milímetros', pulgada: 'pulgadas', pie: 'pies', milla: 'millas', yarda: 'yardas',
      l: 'litros', ml: 'mililitros', galón: 'galones', taza: 'tazas', cucharada: 'cucharadas',
      kb: 'KB', mb: 'MB', gb: 'GB', tb: 'TB', byte: 'bytes',
      seg: 'segundos', min: 'minutos', hora: 'horas', día: 'días', semana: 'semanas' };
    return nombres[alias] || alias;
  }
  function convierte(cantidad, de, a) {
    const nde = norm(de), na = norm(a);
    if (TEMPERATURA[nde] && TEMPERATURA[na]) {
      const u = TEMPERATURA[nde], v = TEMPERATURA[na];
      let res = null;
      if (u === v) res = cantidad;
      else if (u === 'c' && v === 'f') res = cantidad * 9 / 5 + 32;
      else if (u === 'f' && v === 'c') res = (cantidad - 32) * 5 / 9;
      else if (u === 'c' && v === 'k') res = cantidad + 273.15;
      else if (u === 'k' && v === 'c') res = cantidad - 273.15;
      else if (u === 'f' && v === 'k') res = (cantidad - 32) * 5 / 9 + 273.15;
      else if (u === 'k' && v === 'f') res = (cantidad - 273.15) * 9 / 5 + 32;
      return { ok: !!res, texto: bonito(res) + ' °' + v.toUpperCase() };
    }
    const tde = nombreTabla(nde), ta = nombreTabla(na);
    if (!tde || !ta) return { ok: false, texto: 'No reconozco la unidad "' + (tde ? na : nde) + '".' };
    if (tde !== ta) return { ok: false, texto: 'No puedo pasar de ' + tde + ' a ' + ta + ' — son magnitudes distintas.' };
    const base = cantidad * TABLAS[tde].unidades[nde];
    const res = base / TABLAS[ta].unidades[na];
    return { ok: true, texto: bonito(res) + ' ' + nombreHumano(ta, na),
      detalle: bonito(cantidad) + ' ' + nombreHumano(tde, nde) };
  }
  function intento(t) {
    const x = norm(t);
    let m = x.match(/(?:convierte|convertir|cuanto son|cuánto son|pasame|pásame)?\s*([\d.,]+)\s*(?:de\s+)?([a-zñ.]+)\s+(?:a|en|to)\s+([a-zñ.]+)/);
    if (!m || m[1] === undefined) return null;
    const cant = parseFloat(String(m[1]).replace(',', '.'));
    if (!isFinite(cant)) return null;
    const r = convierte(cant, m[2], m[3]);
    if (!r.ok) return r.texto.startsWith('No puedo pasar') ? r.texto : null;
    return '📐 ' + (r.detalle ? r.detalle + ' son ' : 'Son ') + r.texto + '.';
  }

  // ── pestaña ──
  const LISTA = ['kg', 'g', 'lb', 'oz', 'tonelada', 'arroba', 'm', 'km', 'cm',
    'pulgada', 'pie', 'milla', 'l', 'ml', 'galón', 'taza', 'c', 'f', 'k',
    'kb', 'mb', 'gb', 'tb', 'seg', 'min', 'hora', 'día', 'semana'];
  function render(panel) {
    let h = '<div class="row" style="gap:6px;align-items:center">' +
      '<input id="utilConvN" class="field" value="3" style="max-width:90px;margin-bottom:0">' +
      '<select id="utilConvDe" class="field" style="max-width:130px;margin-bottom:0">' +
      LISTA.map(u => '<option' + (u === 'kg' ? ' selected' : '') + '>' + u + '</option>').join('') +
      '</select><span>→</span>' +
      '<select id="utilConvA" class="field" style="max-width:130px;margin-bottom:0">' +
      LISTA.map(u => '<option' + (u === 'lb' ? ' selected' : '') + '>' + u + '</option>').join('') +
      '</select></div>' +
      '<button class="btn accent sm" id="utilConvGo" style="margin-top:8px">CONVERTIR</button>' +
      '<div id="utilConvRes" style="margin-top:10px;font-size:14px"></div>' +
      '<div class="sect">EJEMPLOS POR VOZ</div>' +
      '<p class="dim" style="font-size:12.5px">«convierte 3 kilos a libras» · «cuánto son 10 millas en km» · «100 f a c» · «2 tb en gb» · «90 minutos a horas»</p>';
    panel.innerHTML = h;
    const go = () => {
      const r = convierte(parseFloat(document.getElementById('utilConvN').value.replace(',', '.')),
        document.getElementById('utilConvDe').value,
        document.getElementById('utilConvA').value);
      document.getElementById('utilConvRes').innerHTML = r.ok
        ? '<b style="color:#1cc8ff">' + (r.detalle ? r.detalle + ' = ' : '') + r.texto + '</b>'
        : '<span style="color:#ff5c6e">' + r.texto + '</span>';
    };
    document.getElementById('utilConvGo').onclick = go;
  }

  window.ANIA_CONV = { convierte, intento, render };
})();
