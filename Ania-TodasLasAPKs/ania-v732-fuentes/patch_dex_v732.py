#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════
#  PATCH DEX v7.32 (base30 = baksmali del dex actual → classes_nuevo31.dex)
#  1 · AniaMediaBridge.java → ECJ → D8 → baksmali → base30/com/ania/app/
#  2 · MainActivity: puente "AniaMedia" tras el de AniaExporta
#  3 · smali assemble → classes_nuevo31.dex
# ═══════════════════════════════════════════════════════════════════
import subprocess, os, sys, shutil

BASE = '/home/z/my-project/scripts/ania_apk_nueva'
SMALI = BASE + '/tools_smali'
TREE = SMALI + '/base30'
MA = TREE + '/com/ania/app/MainActivity.smali'
F = 0

TOOLS = '/tmp/my-project/tools'
FRAME = TOOLS + '/android/framework/android-all-14.jar'
ECJ = TOOLS + '/jre_tools/ecj.jar'
JARS = TOOLS + '/android/jars/r8-9.6.3.jar'

def java(*args):
    return subprocess.run(['java'] + list(args), capture_output=True, text=True)

def cp_smali():
    j = [SMALI + '/' + f for f in ('smali-2.5.2.jar', 'util-2.5.2.jar', 'dexlib2-2.5.2.jar')]
    for g in ('guava-30.2.1-android.jar', 'guava-27.1-android.jar'):
        if os.path.exists(SMALI + '/' + g):
            j.append(SMALI + '/' + g)
            break
    j += [SMALI + '/' + f for f in ('jcommander-1.82.jar', 'antlr-runtime-3.5.2.jar',
                                    'baksmali-2.5.2.jar')]
    return ':'.join(j)

# ── 0 · árbol base30 presente (baksmali del dex v7.30) ──
if not os.path.isdir(TREE) or not os.path.exists(MA):
    print('⚠ árbol base30 ausente — baksmali del dex v7.30…')
    subprocess.run(['java', '-cp', cp_smali(), 'org.jf.baksmali.Main', 'd',
                    SMALI + '/classes_nuevo30.dex', '-o', TREE], check=False)

# ── 1 · compilar AniaMediaBridge con ECJ ──
OBJ = BASE + '/media_obj'
shutil.rmtree(OBJ, ignore_errors=True)
os.makedirs(OBJ + '/classes')
r = java('-jar', ECJ, '-source', '1.8', '-target', '1.8', '-nowarn',
         '-classpath', FRAME,
         '-d', OBJ + '/classes', BASE + '/media_java/AniaMediaBridge.java')
err = (r.stdout + r.stderr).strip()
if err:
    print(err[:2000])
if not os.path.exists(OBJ + '/classes/com/ania/app/AniaMediaBridge.class'):
    print('⚠ compilación ECJ falló'); sys.exit(1)
print('✓ AniaMediaBridge.class compilado')

# ── D8 → dex → baksmali → copiar al árbol ──
os.makedirs(OBJ + '/out', exist_ok=True)
r = java('-cp', JARS, 'com.android.tools.r8.D8', '--release',
         '--min-api', '24', '--output', OBJ + '/out',
         OBJ + '/classes/com/ania/app/AniaMediaBridge.class')
err = (r.stdout + r.stderr).strip()
if err:
    print(err[:1500])
if not os.path.exists(OBJ + '/out/classes.dex'):
    print('⚠ D8 falló'); sys.exit(1)
print('✓ dex del puente:', os.path.getsize(OBJ + '/out/classes.dex'), 'bytes')

BAK = OBJ + '/baksmali'
shutil.rmtree(BAK, ignore_errors=True)
r = java('-cp', cp_smali(), 'org.jf.baksmali.Main', 'd', OBJ + '/out/classes.dex', '-o', BAK)
origen = BAK + '/com/ania/app/'
if not os.path.isdir(origen):
    print('⚠ baksmali falló'); sys.exit(1)
destino = TREE + '/com/ania/app/'
n = 0
for f in os.listdir(origen):
    shutil.copy2(os.path.join(origen, f), destino)
    n += 1
print(f'✓ {n} smali del puente añadidos a base30')

# ── 2 · MainActivity: registrar AniaMedia tras AniaExporta ──
s = open(MA, encoding='utf-8').read()
VIEJO = """    const-string v3, "AniaExporta"

    invoke-virtual {v1, p1, v3}, Landroid/webkit/WebView;->addJavascriptInterface(Ljava/lang/Object;Ljava/lang/String;)V
"""
NUEVO = VIEJO + """
    new-instance p1, Lcom/ania/app/AniaMediaBridge;

    invoke-direct {p1, p0}, Lcom/ania/app/AniaMediaBridge;-><init>(Landroid/app/Activity;)V

    iget-object v1, p0, Lcom/ania/app/MainActivity;->wv:Landroid/webkit/WebView;

    const-string v3, "AniaMedia"

    invoke-virtual {v1, p1, v3}, Landroid/webkit/WebView;->addJavascriptInterface(Ljava/lang/Object;Ljava/lang/String;)V
"""
if 'AniaMediaBridge;-><init>' in s:
    print('· puente AniaMedia (ya inyectado)')
elif s.count(VIEJO) != 1:
    print('⚠ bloque AniaExporta no único:', s.count(VIEJO)); F += 1
else:
    open(MA, 'w', encoding='utf-8').write(s.replace(VIEJO, NUEVO))
    print('✓ puente AniaMedia inyectado en MainActivity')

# ── 3 · assemble → classes_nuevo31.dex ──
if F == 0:
    r = java('-cp', cp_smali(), 'org.jf.smali.Main', 'a', TREE, '-o', SMALI + '/classes_nuevo31.dex')
    err = (r.stdout + r.stderr).strip()
    if err:
        print(err[:3000])
    if r.returncode == 0 and os.path.exists(SMALI + '/classes_nuevo31.dex'):
        print('✓ classes_nuevo31.dex:', os.path.getsize(SMALI + '/classes_nuevo31.dex'), 'bytes')
    else:
        print('⚠ assemble falló, código', r.returncode); F += 1

# ── 4 · verificación: el puente está dentro ──
if F == 0:
    import struct
    d = open(SMALI + '/classes_nuevo31.dex', 'rb').read()
    ok = b'AniaMediaBridge' in d and b'aniaMusica' in d and b'aniaVideos' in d
    print('✓ puente presente en el dex' if ok else '⚠ el puente NO está en el dex')
    if not ok: F += 1

print('═══ patch dex v7.32:', 'TODO OK' if F == 0 else f'{F} fallos', '═══')
sys.exit(0 if F == 0 else 1)
