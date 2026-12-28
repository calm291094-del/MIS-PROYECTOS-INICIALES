#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH TRANSCRIPTOR v1.4 — ortografía integrada (port de Ania v7.33)
#   · index.html: botón ✍ REVISAR + panel + script tags (lexico + orto)
#   · transcriptor.js: revisión tras cada dictado + comandos de voz
#     "revisa el texto", "corrige el texto", "aprende la palabra X"
# ═══════════════════════════════════════════════════════════════════
import sys

P = '/home/z/my-project/scripts/transcriptor_apk/assets/www/'
F = 0

def rep(ruta, viejo, nuevo, nombre):
    global F
    s = open(P + ruta, encoding='utf-8').read()
    if nuevo.strip() and nuevo.strip() in s:
        print('·', nombre, '(ya aplicado)')
        return
    n = s.count(viejo)
    if n != 1:
        print('⚠', nombre, ':', n, 'apariciones'); F += 1; return
    open(P + ruta, 'w', encoding='utf-8').write(s.replace(viejo, nuevo))
    print('✓', nombre)

# ── index.html ──
rep('index.html',
    '<button class="btn mini" onclick="modalDicc()">📖 Diccionario</button>',
    '<button class="btn mini accent" onclick="revisaAhora()">✍ Revisar</button>\n'
    '    <button class="btn mini" onclick="modalDicc()">📖 Diccionario</button>',
    'botón REVISAR')
rep('index.html',
    '<div class="stats" id="stats">0 palabras · 0 caracteres</div>',
    '<div class="stats" id="stats">0 palabras · 0 caracteres</div>\n'
    '  <div id="panelRevision" style="margin-top:8px"></div>',
    'panel de revisión')
rep('index.html',
    '<script src="static/js/boot-reactor.js"></script>',
    '<script src="static/js/ania-lexico.js"></script>\n'
    '<script src="static/js/ortografia.js"></script>\n'
    '<script src="static/js/boot-reactor.js"></script>',
    'script tags v1.4')

# ── transcriptor.js ──
# 1 · revisión automática tras cada dictado
rep('static/js/transcriptor.js',
"""  window.__final = function (t) {
    procesaComando(t.toLowerCase());
    actualizaStats();
  };""",
"""  window.__final = function (t) {
    procesaComando(t.toLowerCase());
    actualizaStats();
    // v1.4 · ortografía: revisión automática tras cada frase dictada
    try { if (window.ANIA_ORTO) ANIA_ORTO.revisaEditor(); } catch (e) { }
  };""",
'revisión automática tras dictar')

# 2 · comandos de voz de ortografía (antes del resto)
rep('static/js/transcriptor.js',
"""  function procesaComando(t) {
    if (/borra todo|borrar todo/.test(t)) { EDITOR.value = ''; di('🧹 Texto borrado.'); return; }""",
"""  function procesaComando(t) {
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
    if (/borra todo|borrar todo/.test(t)) { EDITOR.value = ''; di('🧹 Texto borrado.'); return; }""",
'comandos de voz ortografía')

# 3 · funciones revisaAhora / corrigeAhora (junto a exportar)
rep('static/js/transcriptor.js',
"""  // ── exportar ──""",
"""  // ── v1.4 · ortografía: revisar y corregir (botón y voz) ──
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

  // ── exportar ──""",
'funciones revisaAhora/corrigeAhora')

# ── verificación ──
ix = open(P + 'index.html', encoding='utf-8').read()
tj = open(P + 'static/js/transcriptor.js', encoding='utf-8').read()
for pieza, donde in [('btn mini accent', ix), ('panelRevision', ix),
                     ('ania-lexico.js', ix), ('ortografia.js', ix),
                     ('ANIA_ORTO.revisaEditor()', tj), ('revisa el texto', tj),
                     ('corrigeAhora', tj), ('aprende la palabra', tj)]:
    if pieza not in donde:
        print('⚠ falta:', pieza); F += 1
print('✓ parche v1.4 completo' if F == 0 else f'⚠ {F} problemas')
sys.exit(1 if F else 0)
