#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH WEB v7.32 (sobre el árbol de trabajo de la v7.31)
#   · dock: botones Música · Video · Notas (después de Inventario)
#   · modales #m-musica #m-video #m-notas
#   · script tags de los 4 módulos nuevos
#   · ania.js: gancho ANIA_MEDIA al inicio del pipeline (tras ANIA_INV)
# ═══════════════════════════════════════════════════════════════════
import os, shutil, sys

BASE = '/home/z/my-project/scripts/ania_v732/'
WWW = '/home/z/my-project/scripts/ania_v731/trabajo/www/'
MODULOS = ['ania-musica.js', 'ania-video.js', 'ania-notas.js', 'ania-media.js']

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

ix = WWW + 'index.html'

# ── 1 · botones del dock (tras el de Inventario) ──
BTN = '</svg><span>Inventario</span></button>'
BTN3 = BTN + '''
    <button class="dock-item" data-open="musica"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="7" cy="18" r="2.4"/><circle cx="17" cy="16" r="2.4"/><path d="M9.4 18V6l10-2v12"/></svg><span>Música</span></button>
    <button class="dock-item" data-open="video"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="M16 10.5l5-2.5v8l-5-2.5"/></svg><span>Vídeos</span></button>
    <button class="dock-item" data-open="notas"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 11h7M9 15h7"/></svg><span>Notas</span></button>'''
rep(ix, BTN, BTN3, 'dock: Música/Vídeos/Notas añadidos')

# ── 2 · modales (antes de #m-memoria) ──
MODALES = '''<div class="overlay" id="m-musica"><div class="modal" style="max-width:640px">
  <div class="m-head"><div><h3>🎵 MÚSICA</h3><small>reproductor tipo AIMP · biblioteca del móvil</small></div><button class="xbtn" data-close><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="m-body" id="musCuerpo"><p class="dim">Cargando biblioteca…</p></div>
</div></div>

<div class="overlay" id="m-video"><div class="modal" style="max-width:640px">
  <div class="m-head"><div><h3>🎬 VÍDEOS</h3><small>reproductor tipo MX · todas las carpetas del móvil</small></div><button class="xbtn" data-close><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="m-body" id="vidCuerpo"><p class="dim">Buscando carpetas de vídeos…</p></div>
</div></div>

<div class="overlay" id="m-notas"><div class="modal" style="max-width:640px">
  <div class="m-head"><div><h3>📝 NOTAS</h3><small>muchas notas · colores y categorías · Ania las aprende</small></div><button class="xbtn" data-close><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
  <div class="m-body" id="notCuerpo"><p class="dim">Cargando notas…</p></div>
</div></div>

<div class="overlay" id="m-memoria">'''
rep(ix, '<div class="overlay" id="m-memoria">', MODALES, 'modales de Música/Vídeos/Notas')

# ── 3 · script tags ──
rep(ix, '<script src="static/js/ania-inventario.js"></script>',
    '<script src="static/js/ania-inventario.js"></script>\n' +
    '\n'.join('<script src="static/js/' + m + '"></script>' for m in MODULOS),
    'script tags de los 4 módulos')

# ── 4 · ania.js: gancho ANIA_MEDIA (tras el de ANIA_INV) ──
aj = WWW + 'static/js/ania.js'
rep(aj,
'''  // anti-eco amable: el usuario repite el mismo mensaje''',
'''  // v7.32 · MÚSICA · VIDEO · NOTAS: Ania controla sus módulos y responde
  // con sus datos (por teclado o por VOZ — el oído entra por aquí también)
  if (window.ANIA_MEDIA && ANIA_MEDIA.intento) {
    try {
      const rm = ANIA_MEDIA.intento(info.t);
      if (rm) return responder(rm, 'media');
    } catch (e) { console.error('media:', e); }
  }
  // anti-eco amable: el usuario repite el mismo mensaje''',
'ania.js: gancho ANIA_MEDIA al inicio del pipeline')

# ── 5 · copiar los módulos al árbol ──
for m in MODULOS:
    shutil.copy2(BASE + m, WWW + 'static/js/' + m)
    print('✓ módulo copiado:', m)

# ── 6 · verificación final ──
s = open(ix, encoding='utf-8').read()
for pieza in ('data-open="musica"', 'data-open="video"', 'data-open="notas"',
              'id="m-musica"', 'id="m-video"', 'id="m-notas"',
              'ania-musica.js', 'ania-video.js', 'ania-notas.js', 'ania-media.js'):
    if pieza not in s:
        print('⚠ falta en index.html:', pieza); F += 1
print('✓ index.html completo' if F == 0 else f'⚠ {F} problemas')
sys.exit(1 if F else 0)
