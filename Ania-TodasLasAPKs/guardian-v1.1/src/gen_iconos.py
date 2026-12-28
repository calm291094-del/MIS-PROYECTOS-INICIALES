#!/usr/bin/env python3
"""Iconos de Ania Guardián: escudo cian sobre fondo oscuro (estilo Ania)."""
from PIL import Image, ImageDraw
import os

BASE = '/home/z/my-project/scripts/guardian_v11/app/src/main/res/'
SIZES = {'mipmap-mdpi': 48, 'mipmap-hdpi': 72, 'mipmap-xhdpi': 96,
         'mipmap-xxhdpi': 144, 'mipmap-xxxhdpi': 192}

def escudo(s):
    im = Image.new('RGBA', (s, s), (10, 14, 20, 255))
    d = ImageDraw.Draw(im)
    m = s * 0.08
    r = int(s * 0.18)
    # marco redondeado
    d.rounded_rectangle([m, m, s - m, s - m], radius=r, fill=(16, 21, 32, 255),
                        outline=(56, 120, 190, 255), width=max(1, s // 48))
    cx, cy = s / 2, s / 2
    w = s * 0.42            # ancho escudo
    top = s * 0.18
    bot = s * 0.82
    # forma del escudo
    pts = [
        (cx - w / 2, top),
        (cx + w / 2, top),
        (cx + w / 2, top + (bot - top) * 0.55),
        (cx, bot),
        (cx - w / 2, top + (bot - top) * 0.55),
    ]
    d.polygon(pts, fill=(28, 200, 255, 255), outline=(180, 240, 255, 255),
              width=max(1, s // 64))
    # candado dentro del escudo
    lw = max(2, s // 24)
    bx, by = cx - w * 0.17, top + (bot - top) * 0.30
    bw, bh = w * 0.34, w * 0.26
    # arco del candado
    d.arc([cx - w * 0.17, by - w * 0.22, cx + w * 0.17, by + w * 0.10],
          180, 360, fill=(8, 24, 34, 255), width=lw)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=max(1, s // 64),
                        fill=(8, 24, 34, 255))
    return im

for sub, sz in SIZES.items():
    d = BASE + sub + '/'
    os.makedirs(d, exist_ok=True)
    escudo(sz).save(d + 'ic_launcher.png')
    print('✓', sub, sz)
print('iconos listos')
