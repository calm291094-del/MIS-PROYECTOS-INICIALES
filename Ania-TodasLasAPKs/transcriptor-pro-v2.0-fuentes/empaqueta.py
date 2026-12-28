#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  Empaqueta la web Pro en UN archivo HTML standalone (todo inline) y
#  arma el paquete portable para Windows (HTML + INICIAR.bat + LEEME).
# ═══════════════════════════════════════════════════════════════════
import os, re, zipfile, shutil

WWW = '/home/z/my-project/scripts/transcriptor_pro/apk/assets/www'
OUT_HTML = '/home/z/my-project/download/Ania-Transcriptor-Pro.html'
DIR_WIN = '/home/z/my-project/download/Ania-Transcriptor-Pro-Windows'

html = open(WWW + '/index.html', encoding='utf-8').read()

def inline(m):
    ruta = os.path.join(WWW, m.group(1))
    codigo = open(ruta, encoding='utf-8').read()
    return '<script>\n' + codigo + '\n</script>'

# inline de los 5 <script src=...> (CSS ya está inline en el head)
standalone = re.sub(r'<script src="([^"]+)"></script>', inline, html)
assert '<script src=' not in standalone, 'quedaron scripts sin inline'
assert standalone.count('<script>') >= 5

open(OUT_HTML, 'w', encoding='utf-8').write(standalone)
print('✓ standalone:', OUT_HTML, f'{os.path.getsize(OUT_HTML)/1024:.0f} KB')

# ── paquete Windows ──
shutil.rmtree(DIR_WIN, ignore_errors=True)
os.makedirs(DIR_WIN)
shutil.copy(OUT_HTML, os.path.join(DIR_WIN, 'Ania-Transcriptor-Pro.html'))

bat = '''@echo off
rem ══════════════════════════════════════════════════════════════
rem  ANIA TRANSCRIPTOR PRO - arranque portable para Windows
rem  Abre la app en ventana propia (modo aplicacion) con Edge o
rem  Chrome. Sin instalar nada, sin internet. Cierra la ventana
rem  y listo. Creada por Carlos Andres Lorenzo Marro.
rem ══════════════════════════════════════════════════════════════
setlocal
set RUTA=%~dp0Ania-Transcriptor-Pro.html
set RUTAURL=file:///%RUTA:\\=/%

where msedge >nul 2>nul && (start msedge --app="%RUTAURL%" & goto fin)
if exist "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" (
  start "" "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" --app="%RUTAURL%" & goto fin)
if exist "%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe" (
  start "" "%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe" --app="%RUTAURL%" & goto fin)
where chrome >nul 2>nul && (start chrome --app="%RUTAURL%" & goto fin)
if exist "%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe" (
  start "" "%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe" --app="%RUTAURL%" & goto fin)
rem Ultima alternativa: el navegador por defecto del sistema
start "" "%RUTAURL%"

:fin
endlocal
'''
open(os.path.join(DIR_WIN, 'INICIAR.bat'), 'w', encoding='utf-8', newline='\r\n').write(bat)

leeme = '''ANIA TRANSCRIPTOR PRO — paquete portable para Windows
======================================================

QUÉ ES
  La misma app Pro (8 plantillas, metadatos, generador de documentos,
  historial y PIN) funcionando en tu PC sin instalar nada y sin internet.

  Diferencia honesta con la APK de Android: en la APK el dictado por voz
  es offline con Vosk; aquí el dictado por voz depende del navegador y
  NO está incluido — escribe o pega el texto y usa TODO el resto igual
  (plantillas, metadatos, generación, historial, PIN y exportación).

CÓMO SE USA
  1) Doble clic en INICIAR.bat (abre la app en ventana propia con Edge
     o Chrome; si no los tienes, abre Ania-Transcriptor-Pro.html con
     tu navegador normal).
  2) Elige 🧩 Plantilla → 📋 Metadatos → pega tu texto → ✨ GENERAR.
  3) Exporta con los botones: Word (.doc), TXT, Markdown o PDF
     (el PDF usa "Guardar como PDF" del cuadro de impresión).

TUS DATOS
  El historial y el PIN se guardan en el almacenamiento local del
  navegador de este archivo. Nada sale de tu computadora.

Ania Transcriptor Pro v2.0 · solo creada por Carlos Andres Lorenzo Marro
'''
open(os.path.join(DIR_WIN, 'LEEME.txt'), 'w', encoding='utf-8').write(leeme)

zpath = '/home/z/my-project/download/Ania-Transcriptor-Pro-Windows.zip'
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(os.listdir(DIR_WIN)):
        z.write(os.path.join(DIR_WIN, f), 'Ania-Transcriptor-Pro-Windows/' + f)
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    print('✓ zip Windows:', zpath, f'{os.path.getsize(zpath)/1024:.0f} KB ·', len(z.namelist()), 'archivos')
