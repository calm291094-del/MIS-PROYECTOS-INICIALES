// ═══════════════════════════════════════════════════════════════════
//  ANIA INVENTARIO v1.0 (v7.31) — GESTOR DE INVENTARIO CON KARDEX
//  100% offline, sin dependencias. Basado en la investigación de
//  gestores de inventario (kardex / trazabilidad / costeo):
//   · KARDEX: cada compra y cada venta es un MOVIMIENTO con fecha,
//     cantidad, unidad, importe, precio por unidad y STOCK RESULTANTE.
//   · UNIDAD BASE por producto: unidades, libra, kilogramo o litro.
//     Todos los movimientos del producto usan su unidad.
//   · COSTEO POR PROMEDIO PONDERADO: precio unitario = importe/cantidad
//     en cada compra; costo promedio = Σ importes / Σ cantidades.
//   · TRAZAS INMUTABLES: no se borra historia — anular un movimiento
//     agrega uno compensatorio (auditoría completa).
//   · ALERTAS: stock mínimo por producto con aviso en el resumen.
//   · CHAT: Ania responde preguntas del inventario y registra compras
//     y ventas desde la conversación (window.ANIA_INV.intento).
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const CLAVE = 'ania_inventario_v1';
  const UNIDADES = {
    unidad:    { label: 'unidades',   uno: 'unidad' },
    libra:     { label: 'libras',     uno: 'libra' },
    kilogramo: { label: 'kilogramos', uno: 'kilogramo' },
    litro:     { label: 'litros',     uno: 'litro' }
  };

  let datos = { productos: {}, movimientos: [] };
  try {
    const g = JSON.parse(localStorage.getItem(CLAVE) || 'null');
    if (g && typeof g === 'object' && g.productos && g.movimientos) datos = g;
  } catch (e) {}

  function guardar() {
    try { localStorage.setItem(CLAVE, JSON.stringify(datos)); } catch (e) {}
  }
  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function num(x) {
    const n = parseFloat(String(x == null ? '' : x).replace(/\s/g, '').replace(',', '.'));
    return isFinite(n) ? Math.round(n * 10000) / 10000 : NaN;
  }
  function dinero(n) {
    return '$' + (Math.round(n * 100) / 100).toLocaleString('es');
  }
  function cant(n) {
    const r = Math.round(n * 1000) / 1000;
    return String(r).replace('.', ',');
  }
  function fechaLegible(ms) {
    const d = new Date(ms);
    const h = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
    return d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear() + ' ' + h;
  }
  function norm(s) {
    return String(s || '').toLowerCase().normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim();
  }
  function unidadValida(u) {
    const t = norm(u);
    if (/^(u|unid|unidad|unidades|pcs|pieza)s?$/.test(t)) return 'unidad';
    if (/^(lb|libra|libras)$/.test(t)) return 'libra';
    if (/^(kg|kgs|kilo|kilos|kilogramo|kilogramos)$/.test(t)) return 'kilogramo';
    if (/^(l|lt|litro|litros)$/.test(t)) return 'litro';
    return null;
  }
  function uniTxt(nombre) {
    const p = datos.productos[nombre];
    return p ? (p.unidad === 'unidad' ? 'unidades' : UNIDADES[p.unidad].label) : 'unidades';
  }

  // ═══════════ kardex ═══════════
  function stock(nombre) {
    let s = 0;
    for (const m of datos.movimientos) {
      if (m.nombre !== nombre || m.anulado) continue;
      s += m.tipo === 'entrada' ? m.cantidad : -m.cantidad;
    }
    return Math.round(s * 10000) / 10000;
  }
  function costo(nombre) {
    let imp = 0, can = 0;
    for (const m of datos.movimientos) {
      if (m.nombre !== nombre || m.tipo !== 'entrada' || m.anulado) continue;
      if (m.ref) continue;   // compensación de anulación: no contamina el promedio
      imp += m.importe; can += m.cantidad;
    }
    return can > 0 ? imp / can : 0;
  }
  /** Costo de lo vendido: ventas reales − unidades devueltas por anulación. */
  function costoVentas(nombre) {
    const c = costo(nombre);
    let cv = 0;
    for (const m of datos.movimientos) {
      if (m.nombre !== nombre || m.anulado) continue;
      if (m.tipo === 'salida') cv += c * m.cantidad;
      else if (m.ref) cv -= c * m.cantidad;   // devolución por anulación
    }
    return cv;
  }
  function totales(nombre) {
    let invertido = 0, cobrado = 0;
    for (const m of datos.movimientos) {
      if (m.nombre !== nombre || m.anulado) continue;
      if (m.tipo === 'entrada' && !m.ref) invertido += m.importe;
      else if (m.tipo === 'salida') cobrado += m.importe;
    }
    const cv = costoVentas(nombre);
    return { invertido, cobrado, ganancia: cobrado - cv };
  }
  function entrada(nombre, unidad, cantidad, importe, nota) {
    nombre = String(nombre || '').trim().replace(/\s+/g, ' ');
    const u = unidadValida(unidad);
    const c = num(cantidad);
    const imp = num(importe) || 0;
    if (!nombre || nombre.length > 40) return { error: 'Dime el nombre del producto.' };
    if (!u) return { error: 'Unidad no válida: usa unidades, libra, kilogramo o litro.' };
    if (!(c > 0)) return { error: 'La cantidad debe ser mayor que cero.' };
    if (imp < 0) return { error: 'El importe no puede ser negativo.' };
    const ya = datos.productos[nombre];
    if (ya && ya.unidad !== u) {
      return { error: '"' + nombre + '" ya está en ' + UNIDADES[ya.unidad].label +
        '. No puedo mezclar unidades en un mismo producto.' };
    }
    if (!ya) datos.productos[nombre] = { unidad: u, minimo: 0, creado: Date.now() };
    const mov = {
      id: Date.now() + '_' + Math.floor(Math.random() * 9999),
      tipo: 'entrada', nombre, cantidad: c, unidad: u,
      importe: imp, precioU: imp / c,
      fecha: Date.now(), nota: String(nota || '').slice(0, 80)
    };
    datos.movimientos.push(mov);
    guardar();
    const s = stock(nombre);
    return { ok: true, mov, stock: s, precioU: mov.precioU,
      mensaje: '📦 Compra registrada: ' + cant(c) + ' ' + uniTxt(nombre) + ' de "' +
        nombre + '"' + (imp > 0 ? ' por ' + dinero(imp) : '') +
        ' → ' + (imp > 0 ? dinero(mov.precioU) + ' por ' + UNIDADES[u].uno + '. ' : '') +
        'Quedan ' + cant(s) + ' ' + uniTxt(nombre) + '.' };
  }
  function salida(nombre, cantidad, importe, nota) {
    nombre = String(nombre || '').trim().replace(/\s+/g, ' ');
    const c = num(cantidad);
    const imp = num(importe) || 0;
    if (!datos.productos[nombre]) return { error: 'No tengo registrado "' + nombre + '". Regístralo primero con una compra.' };
    if (!(c > 0)) return { error: 'La cantidad vendida debe ser mayor que cero.' };
    const s = stock(nombre);
    if (c > s) return { error: 'Solo quedan ' + cant(s) + ' ' + uniTxt(nombre) +
      ' de "' + nombre + '". No puedo rebajar más de lo que hay.' };
    if (imp < 0) return { error: 'El importe no puede ser negativo.' };
    const mov = {
      id: Date.now() + '_' + Math.floor(Math.random() * 9999),
      tipo: 'salida', nombre, cantidad: c,
      unidad: datos.productos[nombre].unidad,
      importe: imp, precioU: imp > 0 ? imp / c : 0,
      fecha: Date.now(), nota: String(nota || '').slice(0, 80)
    };
    datos.movimientos.push(mov);
    guardar();
    const ns = stock(nombre);
    return { ok: true, mov, stock: ns,
      mensaje: '🛒 Venta registrada: ' + cant(c) + ' ' + uniTxt(nombre) + ' de "' +
        nombre + '" rebajadas del kardex' + (imp > 0 ? ' por ' + dinero(imp) : '') +
        '. Quedan ' + cant(ns) + ' ' + uniTxt(nombre) + '.' };
  }
  function anular(idMotivo) {
    const m = datos.movimientos.find(x => x.id === idMotivo);
    if (!m) return { error: 'No encontré ese movimiento.' };
    if (m.anulado) return { error: 'Ese movimiento ya está anulado.' };
    const comp = {
      id: Date.now() + '_' + Math.floor(Math.random() * 9999),
      tipo: m.tipo === 'entrada' ? 'salida' : 'entrada',
      nombre: m.nombre, cantidad: m.cantidad, unidad: m.unidad,
      importe: 0, precioU: 0, fecha: Date.now(),
      nota: 'ANULACIÓN de ' + m.id, ref: m.id
    };
    m.anulado = true;
    datos.movimientos.push(comp);
    guardar();
    return { ok: true, mensaje: 'Movimiento anulado (quedó en las trazas como anulado, ' +
      'con su reversión). Stock de "' + m.nombre + '": ' + cant(stock(m.nombre)) + ' ' + uniTxt(m.nombre) + '.' };
  }

  // ═══════════ resúmenes ═══════════
  function listaProductos() {
    return Object.keys(datos.productos).sort();
  }
  function valorInventario() {
    let v = 0;
    for (const n of listaProductos()) v += stock(n) * costo(n);
    return v;
  }
  function totalesGlobales() {
    let invertido = 0, cobrado = 0;
    for (const m of datos.movimientos) {
      if (m.anulado) continue;
      if (m.tipo === 'entrada' && !m.ref) invertido += m.importe;
      else if (m.tipo === 'salida') cobrado += m.importe;
    }
    let costoVentasT = 0;
    for (const n of listaProductos()) costoVentasT += costoVentas(n);
    return { invertido, cobrado, ganancia: cobrado - costoVentasT };
  }
  function alertas() {
    const al = [];
    for (const n of listaProductos()) {
      const p = datos.productos[n];
      const s = stock(n);
      if (p.minimo > 0 && s <= p.minimo) al.push(n + ' (' + cant(s) + ' ' + uniTxt(n) + ', mínimo ' + cant(p.minimo) + ')');
      else if (s <= 0) al.push(n + ' (sin stock)');
    }
    return al;
  }
  function resumenTexto() {
    const noms = listaProductos();
    if (!noms.length) return '📦 Todavía no tengo nada en el inventario. Registra una compra en el módulo Inventario o dime "compré 5 unidades de medias por 300".';
    const t = totalesGlobales();
    let s = '📦 Inventario: ' + noms.length + ' producto' + (noms.length > 1 ? 's' : '') +
      ' · valor ' + dinero(valorInventario()) +
      ' · invertido ' + dinero(t.invertido) +
      ' · cobrado ' + dinero(t.cobrado) +
      ' · ganancia ' + dinero(t.ganancia) + '.';
    for (const n of noms) {
      const st = stock(n);
      s += '\n· ' + n + ': ' + cant(st) + ' ' + uniTxt(n) +
        (costo(n) > 0 ? ' (costo ' + dinero(costo(n)) + ' por ' + UNIDADES[datos.productos[n].unidad].uno + ')' : '');
    }
    const al = alertas();
    if (al.length) s += '\n⚠ Atención: stock bajo en ' + al.join(', ') + '.';
    return s;
  }
  function tarjeta(nombre) {
    if (!datos.productos[nombre]) return null;
    const p = datos.productos[nombre];
    const st = stock(nombre);
    const t = totales(nombre);
    const recientes = datos.movimientos.filter(m => m.nombre === nombre && !m.anulado).slice(-3);
    let s = '📦 "' + nombre + '": quedan ' + cant(st) + ' ' + uniTxt(nombre) +
      (costo(nombre) > 0 ? ' · costo promedio ' + dinero(costo(nombre)) + ' por ' +
        UNIDADES[p.unidad].uno : '') +
      ' · valor ' + dinero(st * costo(nombre)) +
      ' · invertido ' + dinero(t.invertido) + ' · cobrado ' + dinero(t.cobrado) + '.';
    if (recientes.length) {
      s += '\nÚltimos movimientos:';
      for (const m of recientes.slice().reverse()) {
        s += '\n· ' + (m.tipo === 'entrada' ? 'compra' : 'venta') + ' de ' + cant(m.cantidad) +
          ' ' + uniTxt(nombre) + ' (' + fechaLegible(m.fecha) + ')';
      }
    }
    if (p.minimo > 0 && st <= p.minimo) s += '\n⚠ ¡Está en el nivel mínimo!';
    return s;
  }

  // ═══════════ chat: ANIA_INV.intento(texto) ═══════════
  function limpiarProducto(s) {
    let p = norm(s).replace(/^(de|del|el|la|los|las|un|una|unos|unas|mi|para)\s+/, '')
      .replace(/\s+(en stock|disponible|disponibles|quedan|hay|tengo)$/, '')
      .replace(/[?¡!.,;:]/g, '').trim();
    return p.length >= 2 ? p.slice(0, 40) : '';
  }
  function buscaProductoEnTexto(t) {
    const palabras = t.split(/[^a-zñáéíóú0-9]+/).filter(w => w.length >= 3);
    for (const n of listaProductos()) {
      const np = norm(n);
      if (t.includes(' ' + np + ' ') || t === np || t.startsWith(np + ' ') ||
          t.endsWith(' ' + np) || t.includes(' ' + np + '?')) return n;
      for (const w of palabras) {
        if (np === w || (np.length >= 4 && (np.startsWith(w) || w.startsWith(np)) &&
            Math.abs(np.length - w.length) <= 2)) return n;
      }
    }
    return null;
  }
  function intento(texto) {
    try {
      const t = norm(texto);
      if (!t) return null;
      const money = '(?:por|a|en)\\s*\\$?\\s*([\\d.,]+)';

      // ── ventas dichas en el chat: "vendí 5 unidades de medias por 200" ──
      let m = t.match(/(?:vendi|vendo|se vendio|salieron|despache|despaché)\s+([\d.,]+)\s*(unidades?|u|libras?|lb|kgs?|kilos?|kilogramos?|litros?|l)?\s*(?:de\s+)?([a-zñ0-9 ]{2,40}?)(?:\s+(?:por|a|en)\s*\$?\s*([\d.,]+))?$/);
      if (m) {
        const prod = limpiarProducto(m[3]);
        const p = prod && datos.productos[prod] ? prod : buscaProductoEnTexto(m[3]);
        if (p) {
          const r = salida(p, m[1], m[4], 'dicho en el chat');
          return r.error ? r.error + ' (no registré nada.)' : r.mensaje;
        }
        if (prod && !datos.productos[prod]) {
          return 'No tengo "' + prod + '" en el inventario. Regístralo primero: "compré X ' +
            (m[2] || 'unidades') + ' de ' + prod + ' por [importe]".';
        }
      }

      // ── compras dichas en el chat: "compré 3 kg de arroz por 450" ──
      m = t.match(/(?:compre|compro|llegaron|me llegaron|compre y llego|adquiri)\s+([\d.,]+)\s*(unidades?|u|libras?|lb|kgs?|kilos?|kilogramos?|litros?|l)?\s*(?:de\s+)?([a-zñ0-9 ]{2,40}?)(?:\s+(?:por|a|en)\s*\$?\s*([\d.,]+))?$/);
      if (m) {
        const prod = limpiarProducto(m[3]);
        if (prod) {
          const u = m[2] || (datos.productos[prod] ? datos.productos[prod].unidad : 'unidad');
          const r = entrada(prod, u, m[1], m[4], 'dicho en el chat');
          return r.error ? r.error : r.mensaje;
        }
      }

      // ── consultas de stock ──
      m = t.match(/(?:cuant[oa]s?|cuanto)\s+(?:me\s+)?(?:quedan?|hay|tengo)(?:\s+de)?\s+([a-zñ0-9 ]{2,40})/);
      if (!m) m = t.match(/(?:stock|existencias?)\s+(?:de\s+)?([a-zñ0-9 ]{2,40})/);
      if (!m) m = t.match(/quedan?\s+(?:de\s+)?([a-zñ0-9 ]{2,40})/);
      if (m) {
        const prod = buscaProductoEnTexto(m[1]) || limpiarProducto(m[1]);
        if (prod && datos.productos[prod]) return tarjeta(prod);
        if (prod) return 'No tengo "' + prod + '" en el inventario todavía.';
      }

      // ── resumen del inventario / dinero ──
      if (/(inventario|kardex|trazas|que tengo guardado|resumen del negocio)/.test(t) ||
          /(?:cuanto|cuanto)\s+(he\s+)?(gastado|gaste|cobrado|ganado|vendido)/.test(t) ||
          /(?:ganancia|ganancias|beneficio)/.test(t)) {
        return resumenTexto();
      }
      if (/que vendi|ventas de hoy|ventas recientes|mis ventas/.test(t)) {
        const vs = datos.movimientos.filter(x => x.tipo === 'salida' && !x.anulado).slice(-5);
        if (!vs.length) return 'Todavía no registré ninguna venta.';
        let s = '🛒 Últimas ventas registradas:';
        for (const v of vs.slice().reverse()) {
          s += '\n· ' + cant(v.cantidad) + ' ' + uniTxt(v.nombre) + ' de "' + v.nombre + '"' +
            (v.importe > 0 ? ' por ' + dinero(v.importe) : '') + ' (' + fechaLegible(v.fecha) + ')';
        }
        return s;
      }

      // ── menciones generales de un producto registrado (conoce la base) ──
      const prod = buscaProductoEnTexto(t);
      if (prod && t.length <= 60 && /(que|como|cuant|donde|tiene|hay|sabes|dime|info|precio|costo)/.test(t)) {
        return tarjeta(prod);
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  // ═══════════ UI del módulo (modal #m-inventario) ═══════════
  let pestana = 'resumen';
  let msgVentas = '';   // mensaje de la última venta, visible tras re-render
  function filasResumen() {
    const noms = listaProductos();
    if (!noms.length) return '<p class="dim">Sin productos aún. Empieza por la pestaña COMPRAS: ' +
      'pon el nombre, la unidad (unidades, libra, kilogramo o litro), la cantidad y el importe total ' +
      'pagado — calculo el precio por unidad automáticamente.</p>';
    const t = totalesGlobales();
    let h = '<div class="row" style="gap:8px;flex-wrap:wrap">' +
      '<span class="chip">Valor: ' + dinero(valorInventario()) + '</span>' +
      '<span class="chip">Invertido: ' + dinero(t.invertido) + '</span>' +
      '<span class="chip">Cobrado: ' + dinero(t.cobrado) + '</span>' +
      '<span class="chip">Ganancia: ' + dinero(t.ganancia) + '</span></div>';
    const al = alertas();
    if (al.length) h += '<p style="color:#ffb020">⚠ Stock bajo: ' + escapeHtml(al.join(' · ')) + '</p>';
    h += '<div style="max-height:300px;overflow-y:auto">';
    for (const n of noms) {
      const p = datos.productos[n];
      const st = stock(n);
      const bajo = p.minimo > 0 && st <= p.minimo;
      h += '<div style="display:flex;justify-content:space-between;gap:8px;padding:7px 10px;margin:6px 0;' +
        'background:rgba(28,200,255,.07);border-radius:10px;font-size:13px">' +
        '<span><b>' + escapeHtml(n) + '</b>' +
        (bajo ? ' <span style="color:#ffb020">⚠</span>' : '') +
        '<br><small style="color:#6f86a8">costo ' + dinero(costo(n)) + ' / ' +
        UNIDADES[p.unidad].uno + ' · invertido ' + dinero(totales(n).invertido) + '</small></span>' +
        '<span style="text-align:right;white-space:nowrap"><b style="color:' +
        (st <= 0 ? '#ff5c6e' : bajo ? '#ffb020' : '#38f8c8') + '">' + cant(st) + ' ' +
        uniTxt(n) + '</b><br><small style="color:#6f86a8">' +
        '<button class="btn sm" data-inv-min="' + escapeHtml(n) + '" style="padding:2px 8px">mínimo</button>' +
        '</small></span></div>';
    }
    h += '</div>';
    return h;
  }
  function filaCompra() {
    const ops = listaProductos().map(n => '<option value="' + escapeHtml(n) + '">' + escapeHtml(n) + '</option>').join('');
    return '<div class="sect">REGISTRAR COMPRA (entrada al kardex)</div>' +
      '<input id="invCNombre" class="field" placeholder="Producto (ej: medias, arroz, aceite)" list="invListaProd">' +
      '<datalist id="invListaProd">' + ops + '</datalist>' +
      '<div class="row" style="margin-top:6px">' +
      '<select id="invCUnidad" class="field" style="flex:0 0 150px">' +
      '<option value="unidad">unidades</option><option value="libra">libras</option>' +
      '<option value="kilogramo">kilogramos</option><option value="litro">litros</option></select>' +
      '<input id="invCCantidad" class="field" type="number" inputmode="decimal" min="0" step="0.001" placeholder="cantidad" style="flex:1"></div>' +
      '<div class="row" style="margin-top:6px">' +
      '<input id="invCImporte" class="field" type="number" inputmode="decimal" min="0" step="0.01" placeholder="importe total pagado ($)" style="flex:1"></div>' +
      '<p class="dim" id="invCResultado" style="min-height:18px;margin:6px 0">Precio por unidad: —</p>' +
      '<button class="btn accent" id="invCRegistrar">REGISTRAR COMPRA</button>' +
      '<p class="dim" style="margin-top:8px">El precio por unidad se calcula: importe ÷ cantidad. ' +
      'Si el producto ya existía con otra unidad, te aviso (no se mezclan libras con unidades).</p>';
  }
  function filaVenta() {
    const noms = listaProductos();
    if (!noms.length) return '<p class="dim">No hay productos registrados todavía. Registra una compra primero.</p>';
    const ops = noms.map(n => '<option value="' + escapeHtml(n) + '">' + escapeHtml(n) +
      ' — quedan ' + cant(stock(n)) + ' ' + uniTxt(n) + '</option>').join('');
    return '<div class="sect">REGISTRAR VENTA (rebajo automático del kardex)</div>' +
      '<select id="invVProducto" class="field">' + ops + '</select>' +
      '<div class="row" style="margin-top:6px">' +
      '<input id="invVCantidad" class="field" type="number" inputmode="decimal" min="0" step="0.001" placeholder="cantidad vendida" style="flex:1"></div>' +
      '<div class="row" style="margin-top:6px">' +
      '<input id="invVImporte" class="field" type="number" inputmode="decimal" min="0" step="0.01" placeholder="importe cobrado ($, opcional)" style="flex:1"></div>' +
      '<p class="dim" id="invVResultado" style="min-height:18px;margin:6px 0;color:#38f8c8">' +
      escapeHtml(msgVentas || '') + '</p>' +
      '<button class="btn accent" id="invVRegistrar">REGISTRAR VENTA</button>' +
      '<p class="dim" style="margin-top:8px">La cantidad se rebaja automáticamente del stock y la ' +
      'venta queda en las trazas con su fecha, importe y stock resultante.</p>';
  }
  function filasTrazas() {
    const movs = datos.movimientos.slice(-200).reverse();
    if (!movs.length) return '<p class="dim">Sin movimientos todavía.</p>';
    const ops = listaProductos().map(n => '<option value="' + escapeHtml(n) + '">' + escapeHtml(n) + '</option>').join('');
    let h = '<div class="row"><select id="invTFiltro" class="field" style="flex:1">' +
      '<option value="">todos los productos</option>' + ops + '</select></div>' +
      '<div id="invTLista" style="max-height:340px;overflow-y:auto;margin-top:8px">';
    h += trazasHTML('');
    h += '</div>';
    return h;
  }
  function trazasHTML(filtro) {
    const movs = datos.movimientos.slice(-200).reverse().filter(m => !filtro || m.nombre === filtro);
    if (!movs.length) return '<p class="dim">Sin movimientos.</p>';
    let h = '';
    for (const m of movs) {
      const ent = m.tipo === 'entrada';
      const anul = !!m.anulado;
      h += '<div style="padding:7px 10px;margin:6px 0;border-radius:10px;font-size:12.5px;' +
        'background:rgba(' + (ent ? '56,248,200' : '255,176,32') + ',.08);' +
        (anul ? 'opacity:.45;' : '') + '">' +
        '<span style="color:' + (ent ? '#38f8c8' : '#ffb020') + ';font-weight:700">' +
        (anul ? '⟲ ANULADO · ' : '') + (ent ? 'COMPRA' : 'VENTA') + '</span> ' +
        '<b>' + cant(m.cantidad) + ' ' + uniTxt(m.nombre) + '</b> de <b>' + escapeHtml(m.nombre) + '</b>' +
        (m.importe > 0 ? ' · ' + dinero(m.importe) : '') +
        (m.precioU > 0 ? ' (' + dinero(m.precioU) + '/' + UNIDADES[m.unidad].uno + ')' : '') +
        '<br><small style="color:#6f86a8">' + fechaLegible(m.fecha) +
        ' · stock tras el movimiento: ' + cant(stockHasta(m.id, m.nombre)) + ' ' + uniTxt(m.nombre) +
        (m.nota ? ' · ' + escapeHtml(m.nota) : '') + '</small>' +
        (anul ? '' : ' <button class="btn sm" data-inv-anular="' + m.id + '" style="padding:2px 8px;margin-left:6px">anular</button>') +
        '</div>';
    }
    return h;
  }
  function stockHasta(idMov, nombre) {
    let s = 0;
    for (const m of datos.movimientos) {
      if (m.nombre !== nombre || m.anulado) continue;
      s += m.tipo === 'entrada' ? m.cantidad : -m.cantidad;
      if (m.id === idMov) break;
    }
    return Math.round(s * 10000) / 10000;
  }
  function renderInventario() {
    const c = document.getElementById('invCuerpo');
    if (!c) return;
    const pestanas = ['resumen', 'compras', 'ventas', 'trazas'];
    const titulos = { resumen: '📦 RESUMEN', compras: '🛍 COMPRAS', ventas: '🛒 VENTAS', trazas: '📜 TRAZAS (kardex)' };
    let h = '<div class="row" style="gap:6px;flex-wrap:wrap;margin-bottom:10px">';
    for (const p of pestanas) {
      h += '<button class="btn sm ' + (p === pestana ? 'accent' : '') + '" data-inv-pestana="' + p + '">' +
        titulos[p] + '</button>';
    }
    h += '</div><div id="invContenido">';
    h += pestana === 'resumen' ? filasResumen() : pestana === 'compras' ? filaCompra() :
         pestana === 'ventas' ? filaVenta() : filasTrazas();
    h += '</div>';
    c.innerHTML = h;
    cablear();
  }
  function cablear() {
    document.querySelectorAll('[data-inv-pestana]').forEach(b => {
      b.onclick = () => { pestana = b.dataset.invPestana; renderInventario(); };
    });
    const cN = document.getElementById('invCNombre'), cU = document.getElementById('invCUnidad'),
      cC = document.getElementById('invCCantidad'), cI = document.getElementById('invCImporte'),
      cR = document.getElementById('invCResultado'), cB = document.getElementById('invCRegistrar');
    if (cB) {
      const calcula = () => {
        const q = num(cC.value), i = num(cI.value);
        cR.textContent = (q > 0 && i >= 0 && cI.value !== '')
          ? 'Precio por unidad: ' + dinero(i / q) + ' por ' +
            UNIDADES[cU.value].uno + (q > 0 && i === 0 ? ' (compra sin importe)' : '')
          : 'Precio por unidad: —';
      };
      cC.oninput = calcula; cI.oninput = calcula;
      cB.onclick = () => {
        const r = entrada(cN.value, cU.value, cC.value, cI.value, '');
        if (typeof mostrarToast === 'function') mostrarToast(r.error || '✔ Compra registrada');
        if (r.error) { cR.textContent = r.error; return; }
        cN.value = ''; cC.value = ''; cI.value = ''; calcula();
        renderInventario();
      };
    }
    const vP = document.getElementById('invVProducto'), vC = document.getElementById('invVCantidad'),
      vI = document.getElementById('invVImporte'), vR = document.getElementById('invVResultado'),
      vB = document.getElementById('invVRegistrar');
    if (vB) {
      vB.onclick = () => {
        const r = salida(vP.value, vC.value, vI.value, '');
        if (typeof mostrarToast === 'function') mostrarToast(r.error || '✔ Venta registrada');
        msgVentas = r.error ? r.error : r.mensaje;
        renderInventario();
      };
    }
    const tF = document.getElementById('invTFiltro');
    if (tF) tF.onchange = () => { document.getElementById('invTLista').innerHTML = trazasHTML(tF.value); cablear(); };
    document.querySelectorAll('[data-inv-anular]').forEach(b => {
      b.onclick = () => {
        const r = anular(b.dataset.invAnular);
        if (typeof mostrarToast === 'function') mostrarToast(r.error || '⟲ Movimiento anulado');
        renderInventario();
      };
    });
    document.querySelectorAll('[data-inv-min]').forEach(b => {
      b.onclick = () => {
        const n = b.dataset.invMin;
        const v = prompt('Stock mínimo de "' + n + '" (0 = sin alerta):', datos.productos[n].minimo || 0);
        const m = num(v);
        if (isFinite(m) && m >= 0) {
          datos.productos[n].minimo = m; guardar();
          renderInventario();
        }
      };
    });
  }

  // enganchar al sistema de modales de Ania (mismo patrón que la agenda)
  function enganchar() {
    if (typeof window.abrirModal !== 'function') { setTimeout(enganchar, 300); return; }
    if (window.abrirModal.__inventario) { return; }
    const _am = window.abrirModal;
    window.abrirModal = function (id) {
      const r = _am.apply(window, arguments);
      if (id === 'inventario') { pestana = 'resumen'; renderInventario(); }
      return r;
    };
    window.abrirModal.__inventario = true;
  }
  enganchar();

  // API pública
  window.ANIA_INV = {
    intento, entrada, salida, anular, stock, costo, totales,
    listaProductos, resumenTexto, tarjeta, valorInventario, alertas,
    renderInventario, totalesGlobales, costoVentas,
    resumen: () => resumenTexto()
  };
})();
