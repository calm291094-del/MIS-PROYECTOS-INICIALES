#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  REPACK ANIA v7.31 (versionCode 41)
#   · GGUF FUERA: modelo SmolLM2 (100.6 MB) + wllama + ania-gguf.js
#   · INVENTARIO: módulo kardex completo (compras/ventas/trazas + chat)
#   · index.html parcheado; ania.js con hook ANIA_INV al inicio
#   · AndroidManifest: versionCode 40→41, versionName 7.30→7.31
#   · DEX y lib/ intactos (los cambios son 100% web)
# ═══════════════════════════════════════════════════════════════════
import struct, zipfile, zlib, os, subprocess, sys

ORIGEN = '/home/z/my-project/download/Ania-v7.30-APKLIS-APK-FINAL.apk'
SALIDA = '/home/z/my-project/scripts/ania_v731/build/base-v731-sin-firma.apk'
FINAL = '/home/z/my-project/download/Ania-v7.31-APKLIS-APK-FINAL.apk'
INDEX = '/home/z/my-project/scripts/ania_v731/trabajo/www/index.html'
MODULO = '/home/z/my-project/scripts/ania_v731/trabajo/www/static/js/ania-inventario.js'
T = '/home/z/my-project/tools/android/'
KEYSTORE = '/home/z/my-project/upload/ania.keystore'

QUITAR = {
    'assets/www/static/js/ania-gguf.js',
    'assets/www/static/wllama/wllama-bundle.js',
    'assets/www/static/wllama/wllama-single.wasm',
    'assets/www/static/modelos/SmolLM2-135M-Instruct-Q4_K_M.gguf',
}
REEMPLAZOS = {
    'assets/www/index.html': INDEX,
    'assets/www/static/js/ania.js': '/home/z/my-project/scripts/ania_v731/trabajo/www/static/js/ania.js',
}
NUEVAS = [
    ('assets/www/static/js/ania-inventario.js', MODULO),
]

LFH = struct.Struct('<IHHHHHIIIHH')
CDH = struct.Struct('<IHHHHHHIIIHHHHHII')

def crc32(d):
    return zlib.crc32(d) & 0xFFFFFFFF

def deflate(d):
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    return co.compress(d) + co.flush()

# ── 1 · manifiesto: extraer del original y parchear a 41 / 7.31 ──
zf = zipfile.ZipFile(ORIGEN)
b = bytearray(zf.read('AndroidManifest.xml'))

tipo, hsize, tam = struct.unpack_from('<HHI', b, 0)
assert tipo == 0x0003, f'no es AXML (tipo {tipo:#x})'
off = hsize
sp = None
while off < tam:
    t2, hs2, s2 = struct.unpack_from('<HHI', b, off)
    if t2 == 0x0001:
        sp = (off, hs2, s2)
        break
    off += s2
assert sp, 'string pool no encontrada'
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

vn_hecho = False
for i in range(stringCount):
    p, l = rango(i)
    try:
        st = bytes(b[p:p + l]).decode('utf-8' if UTF8 else 'utf-16-le')
    except Exception:
        continue
    if st == '7.30':
        nuevo = '7.31'.encode('utf-8' if UTF8 else 'utf-16-le')
        assert len(nuevo) == l, 'longitud distinta'
        b[p:p + l] = nuevo
        vn_hecho = True
        print('✓ versionName → 7.31')
        break
assert vn_hecho, 'versionName 7.30 no encontrado'

off = hsize
vc_hecho = False
while off < tam and not vc_hecho:
    t2, hs2, s2 = struct.unpack_from('<HHI', b, off)
    if t2 == 0x0102:
        base = off + hs2
        ns, nm, astart, asize, acount = struct.unpack_from('<IIHHH', b, base)
        for k in range(acount):
            eo = base + astart + k * asize
            dt = b[eo + 15]
            dat = struct.unpack_from('<I', b, eo + 16)[0]
            if dt == 0x10 and dat == 40:
                struct.pack_into('<I', b, eo + 16, 41)
                print('✓ versionCode → 41')
                vc_hecho = True
                break
    off += s2
assert vc_hecho, 'versionCode 40 no encontrado'
MANIFIESTO = bytes(b)

# ── 2 · lista de entradas (GGUF fuera) ──
entries = []
n_copi, n_quit = 0, 0
bytes_gguf = 0
for info in zf.infolist():
    nombre = info.filename
    if nombre.startswith('META-INF/'):
        continue
    if nombre in QUITAR:
        bytes_gguf += info.file_size
        n_quit += 1
        continue
    if nombre == 'AndroidManifest.xml':
        entries.append([nombre, MANIFIESTO, 8, None])
    elif nombre == 'resources.arsc':
        entries.append([nombre, zf.read(nombre), 0, None])   # SIEMPRE sin comprimir
    elif nombre in REEMPLAZOS:
        entries.append([nombre, open(REEMPLAZOS[nombre], 'rb').read(), 8, None])
    else:
        entries.append([nombre, zf.read(nombre), 8, None])
        n_copi += 1
zf.close()
for nombre, ruta in NUEVAS:
    entries.append([nombre, open(ruta, 'rb').read(), 8, None])
print(f'✓ entradas: {n_copi} copiadas · {n_quit} GGUF fuera '
      f'({bytes_gguf / 1048576:.1f} MB) · manifiesto 41/7.31')

for e in entries:
    if e[3] is None and e[2] == 8:
        e[3] = deflate(e[1])

# ── 3 · escritor zip con arsc alineado ──
out = bytearray()
central = []
for e in entries:
    nombre = e[0].encode('utf-8')
    datos = e[1]
    metodo = e[2]
    comp = datos if metodo == 0 else e[3]
    crc = crc32(datos)
    off = len(out)
    extra = b''
    if metodo == 0:
        pos = (off + LFH.size + len(nombre)) % 4
        if pos:
            extra = b'\x00' * (4 - pos)
    head = LFH.pack(0x04034b50, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nombre), len(extra)) + nombre + extra
    out += head + comp
    central.append(CDH.pack(0x02014b50, 20, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nombre), 0, 0, 0, 0, 0, off) + nombre)

cd_off = len(out)
out += b''.join(central)
out += struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(central), len(central),
                   len(out) - cd_off, cd_off, 0)

os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, 'wb') as f:
    f.write(out)

# ── 4 · autocomprobación ──
z = zipfile.ZipFile(SALIDA)
assert z.testzip() is None, 'zip corrupto'
nombres = set(z.namelist())
for q in QUITAR:
    assert q not in nombres, 'AÚN ESTÁ: ' + q
assert 'assets/www/static/js/ania-inventario.js' in nombres
for info in z.infolist():
    if info.filename == 'resources.arsc':
        with open(SALIDA, 'rb') as fh:
            fh.seek(info.header_offset)
            head = fh.read(30)
            nlen, elen = struct.unpack('<HH', head[26:30])
        assert info.compress_type == 0 and (info.header_offset + 30 + nlen + elen) % 4 == 0
print('✓ GGUF ausente · inventario presente · arsc alineado · zip íntegro')
print('✓ base sin firma →', SALIDA, f'{os.path.getsize(SALIDA) / 1048576:.1f} MB')

# ── 5 · firma v1+v2 con el certificado de la suite ──
W = '/home/z/my-project/scripts/ania_v731/build/'
subprocess.run([T + 'jdk/bin/javac', '-cp', T + 'dl/apksig.jar', '-d', W + 'firmador',
                '/home/z/my-project/scripts/guardian_v11/FirmaApk.java'], check=True)
subprocess.run(['java', '-cp', T + 'dl/apksig.jar:' + W + 'firmador', 'FirmaApk',
                SALIDA, FINAL, KEYSTORE, 'ania', 'ania2026'], check=True)
print('✓ firmada →', FINAL, f'{os.path.getsize(FINAL) / 1048576:.1f} MB')
