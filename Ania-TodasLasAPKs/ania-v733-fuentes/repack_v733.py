#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  REPACK ANIA v7.33 (versionCode 43) — sin cambios de dex
#   · index.html + ania.js + ania-transcribe.js parcheados
#   · 5 módulos nuevos + ania-lexico.js + vendor/qrcode.js
#   · manifiesto: versionCode 42→43, versionName 7.32→7.33
# ═══════════════════════════════════════════════════════════════════
import struct, zipfile, zlib, os, subprocess

ORIGEN = '/home/z/my-project/download/Ania-v7.32-APKLIS-APK-FINAL.apk'
SALIDA = '/home/z/my-project/scripts/ania_v733/build/base-v733-sin-firma.apk'
FINAL = '/home/z/my-project/download/Ania-v7.33-APKLIS-APK-FINAL.apk'
WWW = '/home/z/my-project/scripts/ania_v733/trabajo/www/'
T = '/home/z/my-project/tools/android/'
KEYSTORE = '/home/z/my-project/upload/ania.keystore'

REEMPLAZOS = {
    'assets/www/index.html': WWW + 'index.html',
    'assets/www/static/js/ania.js': WWW + 'static/js/ania.js',
    'assets/www/static/js/ania-transcribe.js': WWW + 'static/js/ania-transcribe.js',
}
NUEVAS = [('assets/www/static/js/vendor/qrcode.js', WWW + 'static/js/vendor/qrcode.js'),
          ('assets/www/static/js/ania-lexico.js', WWW + 'static/js/ania-lexico.js')]
for m in ('ania-ortografia.js', 'ania-sentimiento.js', 'ania-conversor.js',
          'ania-matematica.js', 'ania-util.js'):
    NUEVAS.append(('assets/www/static/js/' + m, WWW + 'static/js/' + m))

LFH = struct.Struct('<IHHHHHIIIHH')
CDH = struct.Struct('<IHHHHHHIIIHHHHHII')

def crc32(d): return zlib.crc32(d) & 0xFFFFFFFF
def deflate(d):
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    return co.compress(d) + co.flush()

# ── manifiesto 43 / 7.33 ──
zf = zipfile.ZipFile(ORIGEN)
b = bytearray(zf.read('AndroidManifest.xml'))
tipo, hsize, tam = struct.unpack_from('<HHI', b, 0)
off = hsize; sp = None
while off < tam:
    t2, hs2, s2 = struct.unpack_from('<HHI', b, off)
    if t2 == 0x0001:
        sp = (off, hs2, s2); break
    off += s2
so, shs, ss = sp
stringCount, styleCount, flags, stringsStart, stylesStart = struct.unpack_from('<IIIII', b, so + 8)
UTF8 = bool(flags & 0x100)

def rango(i):
    p = so + stringsStart + struct.unpack_from('<I', b, so + 8 + 4 * i)[0]
    if UTF8:
        n16 = b[p]; q = p + 1
        if n16 & 0x80: n16 = ((n16 & 0x7f) << 8) | b[q]; q += 1
        n8 = b[q]; q += 1
        if n8 & 0x80: n8 = ((n8 & 0x7f) << 8) | b[q]; q += 1
        return q, n8
    n = struct.unpack_from('<H', b, p)[0]; q = p + 2
    if n & 0x8000: n = ((n & 0x7fff) << 16) | struct.unpack_from('<H', b, q)[0]; q += 2
    return q, n * 2

vn = False
for i in range(stringCount):
    p, l = rango(i)
    try: st = bytes(b[p:p + l]).decode('utf-8' if UTF8 else 'utf-16-le')
    except Exception: continue
    if st == '7.32':
        nuevo = '7.33'.encode('utf-8' if UTF8 else 'utf-16-le')
        assert len(nuevo) == l
        b[p:p + l] = nuevo
        vn = True; print('✓ versionName → 7.33'); break
assert vn, 'versionName 7.32 no encontrado'

off = hsize; vc = False
while off < tam and not vc:
    t2, hs2, s2 = struct.unpack_from('<HHI', b, off)
    if t2 == 0x0102:
        base = off + hs2
        ns, nm, astart, asize, acount = struct.unpack_from('<IIHHH', b, base)
        for k in range(acount):
            eo = base + astart + k * asize
            if b[eo + 15] == 0x10 and struct.unpack_from('<I', b, eo + 16)[0] == 42:
                struct.pack_into('<I', b, eo + 16, 43)
                print('✓ versionCode → 43'); vc = True; break
    off += s2
assert vc, 'versionCode 42 no encontrado'
MANIFIESTO = bytes(b)

# ── entradas ──
entries = []
cop, ree = 0, 0
for info in zf.infolist():
    nombre = info.filename
    if nombre.startswith('META-INF/'): continue
    if nombre == 'AndroidManifest.xml':
        entries.append([nombre, MANIFIESTO, 8, None])
    elif nombre == 'resources.arsc':
        entries.append([nombre, zf.read(nombre), 0, None])
    elif nombre in REEMPLAZOS:
        entries.append([nombre, open(REEMPLAZOS[nombre], 'rb').read(), 8, None]); ree += 1
    else:
        entries.append([nombre, zf.read(nombre), 8, None]); cop += 1
zf.close()
for nombre, ruta in NUEVAS:
    entries.append([nombre, open(ruta, 'rb').read(), 8, None]); ree += 1
print(f'✓ {cop} copiadas · {ree} reemplazadas/nuevas · 43/7.33')
for e in entries:
    if e[3] is None and e[2] == 8: e[3] = deflate(e[1])

out = bytearray(); central = []
for e in entries:
    nombre = e[0].encode('utf-8'); datos = e[1]; metodo = e[2]
    comp = datos if metodo == 0 else e[3]
    crc = crc32(datos); off = len(out); extra = b''
    if metodo == 0:
        pos = (off + LFH.size + len(nombre)) % 4
        if pos: extra = b'\x00' * (4 - pos)
    out += LFH.pack(0x04034b50, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nombre), len(extra)) + nombre + extra + comp
    central.append(CDH.pack(0x02014b50, 20, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nombre), 0, 0, 0, 0, 0, off) + nombre)
cd_off = len(out)
out += b''.join(central)
out += struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(central), len(central),
                   len(out) - cd_off, cd_off, 0)
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
open(SALIDA, 'wb').write(out)

# ── autocomprobación ──
z = zipfile.ZipFile(SALIDA)
assert z.testzip() is None
nombres = set(z.namelist())
for n, _ in NUEVAS:
    assert n in nombres, 'falta ' + n
ix = z.read('assets/www/index.html').decode('utf-8')
assert ix.count('ania-ortografia.js') == 1 and ix.count('vendor/qrcode.js') == 1
assert 'id="m-util"' in ix and 'id="btnTrRevisar"' in ix and 'id="trRevision"' in ix
aj = z.read('assets/www/static/js/ania.js').decode('utf-8')
assert 'ANIA_UTIL.intento' in aj and 'ANIA_MEDIA.intento' in aj
tr = z.read('assets/www/static/js/ania-transcribe.js').decode('utf-8')
assert 'ANIA_ORTO.revisaTextarea' in tr
lex = z.read('assets/www/static/js/ania-lexico.js').decode('utf-8')
assert len(lex) > 8000
qr = z.read('assets/www/static/js/vendor/qrcode.js').decode('utf-8')
assert 'Kazuhiko Arase' in qr
for info in z.infolist():
    if info.filename == 'resources.arsc':
        with open(SALIDA, 'rb') as fh:
            fh.seek(info.header_offset); head = fh.read(30)
            nlen, elen = struct.unpack('<HH', head[26:30])
        assert info.compress_type == 0 and (info.header_offset + 30 + nlen + elen) % 4 == 0
print('✓ módulos, léxico, QR, revisión de transcripciones dentro · arsc alineado · zip íntegro')

# ── firma ──
W = '/home/z/my-project/scripts/ania_v733/build/'
subprocess.run([T + 'jdk/bin/javac', '-cp', T + 'dl/apksig.jar', '-d', W + 'firmador',
                '/home/z/my-project/scripts/guardian_v11/FirmaApk.java'], check=True)
subprocess.run(['java', '-cp', T + 'dl/apksig.jar:' + W + 'firmador', 'FirmaApk',
                SALIDA, FINAL, KEYSTORE, 'ania', 'ania2026'], check=True)
print('✓ firmada →', FINAL, f'{os.path.getsize(FINAL) / 1048576:.1f} MB')
