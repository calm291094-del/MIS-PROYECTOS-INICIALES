#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH WEB v7.31
#   · index.html: fuera la sección GGUF y su script; dentro el módulo
#     Inventario (dock + modal + script)
#   · ania.js: hook ANIA_INV.intento al inicio del pipeline de chat
#   · copia el módulo ania-inventario.js al árbol web de trabajo
# ═══════════════════════════════════════════════════════════════════
import os, shutil, sys

BASE = '/home/z/my-project/scripts/ania_v731/'
WWW0 = BASE + 'apk30/assets/www/'
WWW = BASE + 'trabajo/www/'
MODULO = BASE + 'ania-inventario.js'

F = 0
def rep(path, viejo, nuevo, nombre, exacto=True):
    global F
    s = open(path, encoding='utf-8').read()
    if nuevo in s and exacto is False:
        print('·', nombre, '(ya aplicado)')
        return
    n = s.count(viejo)
    if n != 1:
        print('⚠', nombre, ':', n, 'apariciones del ancla'); F += 1; return
    open(path, 'w', encoding='utf-8').write(s.replace(viejo, nuevo))
    print('✓', nombre)

# ── 0 · árbol de trabajo limpio ──
if os.path.exists(BASE + 'trabajo'): shutil.rmtree(BASE + 'trabajo')
shutil.copytree(WWW0, WWW)

# ── 1 · index.html ──
ix = WWW + 'index.html'

rep(ix,
'''    <div class="sect">🧠 CEREBRO LOCAL GGUF (IA neuronal 100% offline)</div>
    <div id="ggufPanel"><p class="dim">Cargando módulo GGUF…</p></div>
''', '', 'GGUF: sección fuera del panel')

rep(ix, '<script src="static/js/ania-gguf.js"></script>\n', '', 'GGUF: script fuera')

rep(ix,
'<script src="static/js/ania-agenda.js"></script>',
'<script src="static/js/ania-agenda.js"></script>\n<script src="static/js/ania-inventario.js"></script>',
'Inventario: script añadido')

BTN_AGENDA = '<button class="dock-item" data-open="agenda">'
BTN_INV = ('<button class="dock-item" data-open="inventario">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
    '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>'
    '</svg><span>Inventario</span></button>\n    ')
rep(ix, BTN_AGENDA, BTN_INV + BTN_AGENDA, 'Inventario: botón en el dock')

MODAL_AGENDA_FIN = '<div class="overlay" id="m-memoria">'
MODAL_INV = '''<div class="overlay" id="m-inventario"><div class="modal" style="max-width:640px">
  <div class="m-head"><div><h3>📦 INVENTARIO</h3><small id="invSub">kardex: compras, ventas, trazas y dinero</small></div><button class="xbtn" data-close><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="m-body" id="invCuerpo"><p class="dim">Cargando inventario…</p></div>
</div></div>

'''
rep(ix, MODAL_AGENDA_FIN, MODAL_INV + MODAL_AGENDA_FIN, 'Inventario: modal añadido')

# ── 2 · ania.js: hook de inventario al INICIO del pipeline (antes del
#        anti-eco: vender dos veces seguidas es un comando legítimo) ──
aj = WWW + 'static/js/ania.js'
rep(aj,
'''  // anti-eco amable: el usuario repite el mismo mensaje''',
'''  // v7.31 · INVENTARIO: Ania conoce el kardex (stock, compras, ventas,
  // trazas y dinero) y registra compras/ventas dichas en el chat.
  // Va antes del anti-eco: repetir "vendí 1 de X" es legítimo aquí.
  if (window.ANIA_INV && ANIA_INV.intento) {
    try {
      const ri = ANIA_INV.intento(info.t);
      if (ri) return responder(ri, 'inventario');
    } catch (e) { console.error('inventario:', e); }
  }
  // anti-eco amable: el usuario repite el mismo mensaje''',
'Inventario: hook al inicio del pipeline')

# ── 3 · módulo nuevo ──
shutil.copy2(MODULO, WWW + 'static/js/ania-inventario.js')
print('✓ módulo copiado a static/js/ania-inventario.js')

# ── 4 · quitar los archivos GGUF del árbol de trabajo ──
for rel in ['static/js/ania-gguf.js', 'static/wllama/wllama-bundle.js',
            'static/wllama/wllama-single.wasm',
            'static/modelos/SmolLM2-135M-Instruct-Q4_K_M.gguf']:
    p = WWW + rel
    if os.path.exists(p):
        os.remove(p); print('✓ fuera del árbol:', rel)
    else:
        print('· no estaba:', rel)

# ── 5 · comprobación: nada de GGUF queda en el árbol web ──
for dp, _, fs in os.walk(WWW):
    for f in fs:
        if f.endswith(('.js', '.html', '.css')):
            p = os.path.join(dp, f)
            s = open(p, encoding='utf-8', errors='ignore').read().lower()
            if ('wllama' in s or 'ania-gguf' in s or 'ggufpanel' in s or
                'smollm2' in s) and 'mespeak' not in p:
                print('⚠ referencia GGUF residual:', p); F += 1
print('✓ sin referencias GGUF residuales' if F == 0 else f'⚠ {F} problemas')
sys.exit(1 if F else 0)
