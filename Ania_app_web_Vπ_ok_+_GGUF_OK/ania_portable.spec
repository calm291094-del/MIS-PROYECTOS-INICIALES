# -*- mode: python ; coding: utf-8 -*-
"""
Ania π+ GGUF - Spec para ejecutable portable con persistencia
"""

import sys
import os
from pathlib import Path

# ===== CONFIGURACIÓN BÁSICA =====
app_name = "AniaGGUF"

# Ruta base
base_dir = os.path.abspath('.')
print(f"Directorio base: {base_dir}")

# ===== ARCHIVOS DE DATOS A INCLUIR =====
datas = []

# 1. Templates (HTML)
templates_dir = os.path.join(base_dir, 'templates')
if os.path.exists(templates_dir):
    for root, dirs, files in os.walk(templates_dir):
        for file in files:
            src_path = os.path.join(root, file)
            rel_path = os.path.relpath(root, base_dir)
            datas.append((src_path, rel_path))
    print(f"✅ Templates incluidos")

# 2. Static (CSS, JS, imágenes)
static_dir = os.path.join(base_dir, 'static')
if os.path.exists(static_dir):
    for root, dirs, files in os.walk(static_dir):
        for file in files:
            src_path = os.path.join(root, file)
            rel_path = os.path.relpath(root, base_dir)
            datas.append((src_path, rel_path))
    print(f"✅ Archivos static incluidos")

# 3. Knowledge Base (JSON)
kb_dir = os.path.join(base_dir, 'knowledge_base')
if os.path.exists(kb_dir):
    for file in os.listdir(kb_dir):
        if file.endswith(('.json', '.txt')):
            src_path = os.path.join(kb_dir, file)
            datas.append((src_path, 'knowledge_base'))
    print(f"✅ Knowledge Base incluida")

# 4. Archivos de configuración de ejemplo
config_examples = [
    ('tasks.json', 'Tareas de ejemplo'),
    ('command_aliases.json', 'Alias de comandos'),
    ('user_preferences.json', 'Preferencias')
]

for config_file, desc in config_examples:
    if os.path.exists(config_file):
        datas.append((config_file, '.'))
        print(f"✅ {desc} incluido")

# 5. Archivos Python necesarios
if os.path.exists('enhanced_ania.py'):
    datas.append(('enhanced_ania.py', '.'))

# ===== DEPENDENCIAS OCULTAS =====
hiddenimports = [
    'flask',
    'flask_cors', 
    'jinja2',
    'werkzeug',
    'itsdangerous',
    'click',
    'markupsafe',
    'datetime',
    'json',
    're',
    'os',
    'sys',
    'time',
    'uuid',
    'socket',
    'netifaces',
    'glob',
    'random',
    'pathlib'
]

# Si usas llama-cpp-python
try:
    import llama_cpp
    hiddenimports.append('llama_cpp')
    print("✅ llama_cpp detectado")
except ImportError:
    print("⚠️  llama_cpp no encontrado")

# ===== EXCLUSIONES =====
excludes = [
    'tkinter',
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'PyQt5',
    'PySide2',
    'wx',
    'test',
    'unittest',
    'pydoc'
]

# ===== CONFIGURACIÓN PYINSTALLER =====
a = Analysis(
    ['Ania_app_web.py'],
    pathex=[base_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False
)

# ===== EJECUTABLE =====
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Mantener consola para ver errores
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None
)

# ===== RECOLECCIÓN FINAL =====
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=app_name
)