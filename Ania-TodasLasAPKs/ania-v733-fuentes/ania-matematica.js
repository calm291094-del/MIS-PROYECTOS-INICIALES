// ═══════════════════════════════════════════════════════════════════
//  ANIA MATEMÁTICA v1.0 (v7.33) — CALCULADORA DE EXPRESIONES
//  Parser de expresiones (shunting-yard, algoritmo clásico de Dijkstra)
//  + funciones y constantes. Entiende: "calcula (3+4)*2", "raíz de 81",
//  "el 15% de 340", "2^10", "sin(pi/2)".
// ═══════════════════════════════════════════════════════════════════
(function () {
  'use strict';

  const FUNC = {
    sqrt: Math.sqrt, raiz: Math.sqrt, sin: Math.sin, sen: Math.sin,
    cos: Math.cos, tan: Math.tan, log: Math.log10, ln: Math.log,
    abs: Math.abs, round: Math.round, redondear: Math.round,
    floor: Math.floor, ceil: Math.ceil, exp: Math.exp
  };
  const CONST = { pi: Math.PI, e: Math.E };

  function tokeniza(s) {
    const norm = String(s).toLowerCase()
      .replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-')
      .replace(/raiz de|raíz de/g, 'raiz').replace(/el\s+(\d+[,.\d]*)\s*%\s*de\s*([\d.,]+)/g, '$1/100*$2')
      .replace(/(\d+)\s*%\s*de\s*([\d.,]+)/g, '$1/100*$2')
      .replace(/,(\d)/g, '.$1');
    const out = [];
    const re = /(\d+\.?\d*|pi|e\b|sqrt|raiz|sin|sen|cos|tan|log|ln|abs|round|redondear|floor|ceil|exp|\+|-|\*|\/|\^|\(|\)|%)/g;
    let m;
    while ((m = re.exec(norm)) !== null) out.push(m[1]);
    return out;
  }
  function evalua(exp) {
    const tk = tokeniza(exp);
    if (!tk.length) return NaN;
    const salida = [], ops = [];
    const PREC = { '+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '^': 3 };
    const FUNCIONES = new Set(Object.keys(FUNC));
    let prevTipo = null;
    for (let i = 0; i < tk.length; i++) {
      const t = tk[i];
      if (/^\d/.test(t)) { salida.push(parseFloat(t)); prevTipo = 'num'; }
      else if (t === 'pi' || (t === 'e' && prevTipo !== 'num')) { salida.push(CONST[t]); prevTipo = 'num'; }
      else if (FUNCIONES.has(t)) { ops.push(t); prevTipo = 'func'; }
      else if (t === '(') { ops.push(t); prevTipo = 'par'; }
      else if (t === ')') {
        while (ops.length && ops[ops.length - 1] !== '(') salida.push(ops.pop());
        if (!ops.length) return NaN;
        ops.pop();
        if (ops.length && FUNCIONES.has(ops[ops.length - 1])) salida.push(ops.pop());
        prevTipo = 'num';
      } else if (PREC[t]) {
        // menos unario
        if (t === '-' && (prevTipo === null || prevTipo === 'op' || prevTipo === 'par' || prevTipo === 'func')) {
          salida.push(0);
        }
        while (ops.length && PREC[ops[ops.length - 1]] >= PREC[t] &&
               ops[ops.length - 1] !== '(') salida.push(ops.pop());
        ops.push(t);
        prevTipo = 'op';
      }
    }
    while (ops.length) {
      const o = ops.pop();
      if (o === '(') return NaN;
      salida.push(o);
    }
    const pila = [];
    for (const x of salida) {
      if (typeof x === 'number') { pila.push(x); continue; }
      if (FUNCIONES.has(x)) {
        const a = pila.pop();
        if (a === undefined) return NaN;
        pila.push(FUNC[x](a));
        continue;
      }
      const b = pila.pop(), a = pila.pop();
      if (a === undefined || b === undefined) return NaN;
      pila.push(x === '+' ? a + b : x === '-' ? a - b : x === '*' ? a * b
        : x === '/' ? a / b : x === '%' ? a % b : Math.pow(a, b));
    }
    const r = pila.pop();
    return pila.length || r === undefined ? NaN : r;
  }
  function bonito(n) {
    if (!isFinite(n)) return null;
    if (Math.abs(n) >= 1e12 || (Math.abs(n) < 1e-6 && n !== 0)) return n.toExponential(6);
    return Math.round(n * 1e8) / 1e8 + '';
  }
  function intento(t) {
    const x = String(t).toLowerCase().trim();
    let m = x.match(/^(?:calcula|calcular|cuanto es|cuánto es|resultado de|evalua|evalúa)\s+(?:la\s+)?(?:expresion|expresión)?\s*(.{2,80})$/);
    if (!m) m = x.match(/^ra(?:í|i)?z\s+(?:cuadrada\s+)?de\s+([\d.,]+)$/);
    if (!m) m = x.match(/^(?:el\s+)?([\d.,]+)\s*(?:%|por\s*ciento)\s+de\s+([\d.,]+)$/);
    if (!m) return null;
    let exp = m[1];
    if (m[2] !== undefined) exp = m[1] + '/100*' + m[2];
    else if (/^ra/.test(x)) exp = 'raiz(' + m[1] + ')';
    const r = evalua(exp);
    const b = bonito(r);
    if (b === null) return 'No pude resolver "' + exp + '" — revisa la expresión.';
    return '🧮 ' + exp.replace(/\*/g, '×').replace(/\//g, '÷') + ' = ' + b;
  }

  // ── pestaña ──
  function render(panel) {
    panel.innerHTML = '<input id="utilMateIn" class="field" placeholder="(3+4)×2 · raiz de 81 · 15% de 340 · sin(pi/2)">' +
      '<div class="row" style="gap:6px;margin-top:8px;flex-wrap:wrap">' +
      ['7*6', 'raiz(144)', '2^10', '15/100*340', 'sin(pi/2)', 'log(1000)']
        .map(x => '<button class="btn sm" data-mate-ej="' + x + '">' + x + '</button>').join('') +
      '</div>' +
      '<div id="utilMateRes" style="margin-top:10px;font-size:16px;color:#1cc8ff"></div>';
    const ev = () => {
      const r = evalua(document.getElementById('utilMateIn').value);
      const b = bonito(r);
      document.getElementById('utilMateRes').textContent = b === null ? 'expresión no válida' : '= ' + b;
    };
    document.getElementById('utilMateIn').addEventListener('keydown', e => { if (e.key === 'Enter') ev(); });
    document.querySelectorAll('[data-mate-ej]').forEach(b => {
      b.onclick = () => { document.getElementById('utilMateIn').value = b.dataset.mateEj; ev(); };
    });
  }

  window.ANIA_MATE = { evalua, intento, render };
})();
