#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH WEB v7.33 (base = web de la APK v7.32)
#   · ania-lexico.js generado del léxico de frecuencia
#   · vendor/qrcode.js (MIT, Kazuhiko Arase)
#   · módulos: ortografia, sentimiento, conversor, matematica, util
#   · dock: botón Utilidades · modal #m-util
#   · transcribe: botón REVISAR + panel de revisión
#   · ania.js: gancho ANIA_UTIL (tras ANIA_MEDIA)
# ═══════════════════════════════════════════════════════════════════
import os, shutil, sys

BASE = '/home/z/my-project/scripts/ania_v733/'
WWW = BASE + 'trabajo/www/'
MODULOS = ['ania-ortografia.js', 'ania-sentimiento.js', 'ania-conversor.js',
           'ania-matematica.js', 'ania-util.js']

F = 0
def rep(path, viejo, nuevo, nombre):
    global F
    s = open(path, encoding='utf-8').read()
    if nuevo.strip() and nuevo.strip() in s:
        print('·', nombre, '(ya aplicado)')
        return
    n = s.count(viejo)
    if n != 1:
        print('⚠', nombre, ':', n, 'apariciones del ancla'); F += 1; return
    open(path, 'w', encoding='utf-8').write(s.replace(viejo, nuevo))
    print('✓', nombre)

# ── 1 · ania-lexico.js ──
palabras = open(BASE + 'ania-lexico-base.txt', encoding='utf-8').read()
open(WWW + 'static/js/ania-lexico.js', 'w', encoding='utf-8').write(
    '// Léxico base de ANIA-ORTOGRAFÍA (v7.33): ' + str(len(palabras.split())) + ' palabras.\n'
    '// Fuente: hermitdave/FrequencyWords es_50k (CC-BY-SA-4.0, OpenSubtitles2016)\n'
    '// + vocabulario cubano/tecnológico/personal de la suite.\n'
    'window.ANIA_LEXICO_BASE = "' + palabras.replace('\n', ' ') + '";\n')
print('✓ ania-lexico.js generado')

# ── 2 · vendor QR ──
os.makedirs(WWW + 'static/js/vendor', exist_ok=True)
shutil.copy2(BASE + 'qrcode.js', WWW + 'static/js/vendor/qrcode.js')
print('✓ vendor/qrcode.js (MIT)')

# ── 3 · módulos ──
for m in MODULOS:
    shutil.copy2(BASE + m, WWW + 'static/js/' + m)
print('✓ módulos copiados')

ix = WWW + 'index.html'

# ── 4 · botón del dock (tras Notas) ──
BTN = '</svg><span>Notas</span></button>'
BTN2 = BTN + '''
    <button class="dock-item" data-open="util"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M14 6a4 4 0 1 1-4 4L5 15l3 3 5-5a4 4 0 0 1 1-7z"/></svg><span>Utilidades</span></button>'''
rep(ix, BTN, BTN2, 'dock: Utilidades')

# ── 5 · modal Utilidades (antes de #m-musica) ──
MODAL = '''<div class="overlay" id="m-util"><div class="modal" style="max-width:640px">
  <div class="m-head"><div><h3>🧰 UTILIDADES</h3><small>ortografía · ánimo · unidades · cálculo · QR — 100% offline</small></div><button class="xbtn" data-close><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="m-body" id="utilCuerpo"><p class="dim">Cargando utilidades…</p></div>
</div></div>

<div class="overlay" id="m-musica">'''
rep(ix, '<div class="overlay" id="m-musica">', MODAL, 'modal Utilidades')

# ── 6 · transcribe: botón REVISAR + panel ──
rep(ix, '<button class="btn" id="btnTrCopiar">COPIAR</button>',
    '<button class="btn" id="btnTrCopiar">COPIAR</button>\n      <button class="btn accent" id="btnTrRevisar">✍ REVISAR</button>',
    'transcribe: botón REVISAR')
rep(ix, '<div id="trSalida" class="empty" style="padding:10px 8px"></div>',
    '<div id="trRevision" style="margin-top:10px"></div>\n    <div id="trSalida" class="empty" style="padding:10px 8px"></div>',
    'transcribe: panel de revisión')

# ── 7 · script tags ──
rep(ix, '<script src="static/js/ania-media.js"></script>',
    '<script src="static/js/ania-media.js"></script>\n' +
    '<script src="static/js/vendor/qrcode.js"></script>\n' +
    '<script src="static/js/ania-lexico.js"></script>\n' +
    '\n'.join('<script src="static/js/' + m + '"></script>' for m in MODULOS),
    'script tags v7.33')

# ── 8 · ania.js: gancho ANIA_UTIL ──
rep(WWW + 'static/js/ania.js',
'''  // anti-eco amable: el usuario repite el mismo mensaje''',
'''  // v7.33 · UTILIDADES: ortografía, ánimo, unidades, cálculo y QR
  // (por teclado o por VOZ — mismo conducto del chat)
  if (window.ANIA_UTIL && ANIA_UTIL.intento) {
    try {
      const ru = ANIA_UTIL.intento(info.t);
      if (ru) return responder(ru, 'util');
    } catch (e) { console.error('util:', e); }
  }
  // anti-eco amable: el usuario repite el mismo mensaje''',
'ania.js: gancho ANIA_UTIL')

# ── 9 · transcribe.js: revisión automática al dictar ──
tjs = WWW + 'static/js/ania-transcribe.js'
rep(tjs,
"this.estado('✓ añadido. Sigue hablando o toca PARAR.');",
"this.estado('✓ añadido. Sigue hablando o toca PARAR.');\n    try { if (window.ANIA_ORTO) ANIA_ORTO.revisaTextarea(); } catch (e) { }",
'transcribe.js: revisión tras dictar')
rep(tjs,
"    if (q('btnTrPDF')) q('btnTrPDF').onclick = () => TRANSCRIBE.exportar('pdf');",
"    if (q('btnTrRevisar')) q('btnTrRevisar').onclick = () => {\n" +
"      if (!q('trTexto').value.trim()) { TRANSCRIBE.estado('Dicta o escribe algo primero para revisarlo.'); return; }\n" +
"      if (window.ANIA_ORTO) ANIA_ORTO.revisaTextarea();\n" +
"    };\n" +
"    if (q('btnTrPDF')) q('btnTrPDF').onclick = () => TRANSCRIBE.exportar('pdf');",
'transcribe.js: botón REVISAR cableado')

# ── 10 · verificación ──
s = open(ix, encoding='utf-8').read()
for pieza in ('data-open="util"', 'id="m-util"', 'id="btnTrRevisar"', 'id="trRevision"',
              'vendor/qrcode.js', 'ania-ortografia.js', 'ania-sentimiento.js',
              'ania-conversor.js', 'ania-matematica.js', 'ania-util.js', 'ania-lexico.js'):
    if pieza not in s:
        print('⚠ falta en index.html:', pieza); F += 1
print('✓ index.html v7.33 completo' if F == 0 else f'⚠ {F} problemas')
sys.exit(1 if F else 0)
