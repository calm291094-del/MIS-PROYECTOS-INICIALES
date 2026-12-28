#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  Genera el léxico base de ANIA-ORTOGRAFÍA desde la lista de
#  frecuencia es_50k.txt (hermitdave/FrequencyWords, CC-BY-SA-4.0,
#  fuente OpenSubtitles2016) → ania-lexico-base.txt (1 palabra por
#  línea, top por frecuencia, filtrado).
# ═══════════════════════════════════════════════════════════════════
import re, os

SRC = '/home/z/my-project/scripts/ania_v733/es_50k.txt'
DST = '/home/z/my-project/scripts/ania_v733/ania-lexico-base.txt'
TOP = 1400

def valida(p):
    if not (2 <= len(p) <= 16):
        return False
    if not re.fullmatch(r'[a-záéíóúüñ]+', p):
        return False
    # descartar vulgaridades duras de OpenSubtitles (lista corta)
    if p in ('mierda', 'pendejo', 'coño', 'joder', 'puta', 'cabron', 'carajo',
             'gilipollas', 'maricon', 'chingar', 'verga'):
        return False
    return True

salidas, vista = [], set()
with open(SRC, encoding='utf-8') as f:
    for linea in f:
        partes = linea.strip().split()
        if len(partes) != 2:
            continue
        p, n = partes[0], partes[1]
        if not p.isalpha() or not valida(p.lower()):
            continue
        p = p.lower()
        if p in vista:
            continue
        vista.add(p)
        salidas.append(p)
        if len(salidas) >= TOP:
            break

# vocabulario cubano/tecnología/personal que OpenSubtitles no cubre bien
EXTRA = ['asere', 'bolá', 'bola', 'yuma', 'fula', 'guagua', 'jeva', 'fiñe',
         'frutabomba', 'machepa', 'jinetero', 'empingado', 'jabao', 'jamar',
         'pincha', 'pulpo', 'camello', 'cubano', 'cubana', 'holguin',
         'holguín', 'carlos', 'ania', 'kalm', 'wifi', 'bluetooth', 'kardex',
         'inventario', 'apk', 'apklis', 'vosk', 'android', 'whatsapp',
         'telegram', 'youtube', 'google', 'facebook', 'instagram', 'laptop',
         'movil', 'móvil', 'celular', 'batería', 'bateria', 'internet',
         'marca', 'ecualizador', 'temporizador', 'reproductor', 'playlist',
         'boton', 'botón', 'camara', 'cámara', 'fotos', 'videos', 'vídeos',
         'audios', 'notas', 'agenda', 'alarmas', 'guardián', 'guardian']

final = sorted(set(salidas) | set(EXTRA), key=str.lower)
with open(DST, 'w', encoding='utf-8') as f:
    f.write('\n'.join(final))
print('✓ léxico base:', len(final), 'palabras →', DST,
      os.path.getsize(DST), 'bytes')
