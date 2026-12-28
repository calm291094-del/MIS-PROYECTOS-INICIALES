#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  CONSTRUYE ANIA GUARDIÁN v1.1 — cadena completa:
#  aapt2 → javac → d8 → zip (arsc sin comprimir + alineado a 4) → apksig
# ═══════════════════════════════════════════════════════════════════
import os, struct, subprocess, sys, zipfile, zlib

T = '/home/z/my-project/tools/android/'
SRC = '/home/z/my-project/scripts/guardian_v11/'
W = SRC + 'build/'
os.makedirs(W, exist_ok=True)

AAPT2 = T + 'bt34/aapt2'
ANDROID_JAR = T + 'bt34/android-14/android.jar'
D8 = T + 'dl/r8.jar'
APKSIG = T + 'dl/apksig.jar'
KEYSTORE = '/home/z/my-project/upload/ania.keystore'
SALIDA = '/home/z/my-project/download/Ania-Guardian-v1.6-APKLIS-APK-FINAL.apk'

MAN = SRC + 'app/src/main/'
RES = MAN + 'res/'
JAVAC = '/home/z/my-project/tools/jdk/bin/javac'

def sh(cmd, **kw):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print('✗ FALLO:', cmd)
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        sys.exit(1)
    return r.stdout

# ── 1 · aapt2: compilar recursos ──
sh(f'{AAPT2} compile --dir {RES} -o {W}res.zip')
print('✓ aapt2 compile (res)')

# ── 2 · aapt2: link (genera base.apk + R.java) ──
sh(f'{AAPT2} link -o {W}base.apk -I {ANDROID_JAR} --manifest {MAN}AndroidManifest.xml '
   f'--java {W}gen --min-sdk-version 24 --target-sdk-version 34 '
   f'--auto-add-overlay {W}res.zip')
print('✓ aapt2 link (base.apk + R.java)')

# ── 3 · javac ──
import shutil
for limpiar in ('classes', 'gen'):
    if os.path.isdir(W + limpiar):
        shutil.rmtree(W + limpiar)
os.makedirs(W + 'classes', exist_ok=True)
java_files = subprocess.run(['find', MAN + 'java', W + 'gen', '-name', '*.java'],
                            capture_output=True, text=True).stdout.split()
sh(JAVAC + ' --release 11 -d ' + W + 'classes -cp ' + ANDROID_JAR + ' ' + ' '.join(java_files))
print('✓ javac', len(java_files), 'fuentes')

# ── 4 · d8 → classes.dex (empaquetado en jar para evitar duplicados) ──
sh('/home/z/my-project/tools/jdk/bin/jar cf ' + W + 'classes.jar -C ' + W + 'classes .')
sh(f'java -cp {D8} com.android.tools.r8.D8 --release --min-api 24 '
   f'--lib {ANDROID_JAR} --output {W} {W}classes.jar')
print('✓ d8 → classes.dex', os.path.getsize(W + 'classes.dex'), 'bytes')

# ── 5 · reconstruir el zip: arsc SIN comprimir + alineado a 4 (obligatorio
#       desde targetSdk 30), manifiesto y res comprimidos, dex dentro ──
LFH = struct.Struct('<IHHHHHIIIHH')
CDH = struct.Struct('<IHHHHHHIIIHHHHHII')

def deflate(d, nivel=9):
    co = zlib.compressobj(nivel, zlib.DEFLATED, -15)
    return co.compress(d) + co.flush()

def crc32(d):
    return zlib.crc32(d) & 0xFFFFFFFF

base = zipfile.ZipFile(W + 'base.apk')
entries = []
for info in base.infolist():
    datos = base.read(info.filename)
    if info.filename == 'resources.arsc':
        entries.append([info.filename, datos, 0])          # sin comprimir
    else:
        entries.append([info.filename, datos, 8])
entries.append(['classes.dex', open(W + 'classes.dex', 'rb').read(), 8])
base.close()

out = bytearray()
central = []
for nombre, datos, metodo in entries:
    nb = nombre.encode('utf-8')
    comp = datos if metodo == 0 else deflate(datos)
    crc = crc32(datos)
    off = len(out)
    extra = b''
    if metodo == 0:                                        # alinear arsc a 4
        pos = (off + LFH.size + len(nb)) % 4
        if pos:
            extra = b'\x00' * (4 - pos)
    out += LFH.pack(0x04034b50, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nb), len(extra)) + nb + extra + comp
    central.append(CDH.pack(0x02014b50, 20, 20, 0, metodo, 0, 0, crc,
                    len(comp) if metodo == 8 else len(datos),
                    len(datos), len(nb), 0, 0, 0, 0, 0, off) + nb)

cd_off = len(out)
out += b''.join(central)
out += struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(central), len(central),
                   len(out) - cd_off, cd_off, 0)
sin_firma = W + 'sin-firma.apk'
open(sin_firma, 'wb').write(out)

# autocomprobación del zip
z = zipfile.ZipFile(sin_firma)
assert z.testzip() is None
for info in z.infolist():
    if info.filename == 'resources.arsc':
        assert info.compress_type == 0
        with open(sin_firma, 'rb') as fh:
            fh.seek(info.header_offset)
            nlen, elen = struct.unpack('<HH', fh.read(30)[26:30])
        assert (info.header_offset + 30 + nlen + elen) % 4 == 0, 'arsc mal alineado'
print('✓ zip íntegro · arsc sin comprimir y alineado a 4')

# ── 6 · firmar (v1+v2, keystore de Ania) ──
sh(JAVAC + ' -cp ' + APKSIG + ' -d ' + W + 'firmador ' + SRC + 'FirmaApk.java')
sh('java -cp ' + APKSIG + ':' + W + 'firmador FirmaApk ' + sin_firma + ' ' + SALIDA
   + ' ' + KEYSTORE + ' ania ania2026')
print('✓ firmada →', SALIDA, os.path.getsize(SALIDA), 'bytes')

# ── 7 · verificación con aapt2 ──
print(sh(f'{AAPT2} dump badging {SALIDA} | head -3'))
