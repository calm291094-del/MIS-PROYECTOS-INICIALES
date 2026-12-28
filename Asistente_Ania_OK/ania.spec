# -*- coding: utf-8 -*-
"""
Asistente Ania - PyInstaller Specification File
Genera un único archivo EXE portable con todos los recursos

Uso: pyinstaller Asistente_Ania.spec --clean
"""

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

# ==================== CONFIGURACIÓN ====================
app_name = "Asistente_Ania"
app_version = "6.0"
app_author = "Carlos Andres Lorenzo Marro"
app_description = "Asistente virtual con personalidad Ania - Café, Anime y Zombies"

# ==================== RUTAS ====================
# Directorio base del proyecto
base_dir = os.path.dirname(os.path.abspath(__file__))

# Directorios a incluir
assets_dir = os.path.join(base_dir, "assets")
bases_dir = os.path.join(base_dir, "bases")
json_dir = os.path.join(base_dir, "json")
data_dir = os.path.join(base_dir, "data")
models_dir = os.path.join(base_dir, "modelo")
docs_dir = os.path.join(base_dir, "Documentos-Agente")

# ==================== ARCHIVOS ADICIONALES ====================
# Patrón: (ruta_origen, ruta_destino)
additional_files = []

# Assets (videos, imágenes, sonidos)
if os.path.exists(assets_dir):
    for root, dirs, files in os.walk(assets_dir):
        for file in files:
            src = os.path.join(root, file)
            # Mantener estructura de carpetas
            rel_path = os.path.relpath(src, base_dir)
            additional_files.append((src, rel_path))

# JSON (datos de chat, mensajes, etc.)
if os.path.exists(json_dir):
    for root, dirs, files in os.walk(json_dir):
        for file in files:
            if file.endswith('.json'):
                src = os.path.join(root, file)
                rel_path = os.path.relpath(src, base_dir)
                additional_files.append((src, rel_path))

# Modelos GGUF (si existen - opcional)
if os.path.exists(models_dir):
    for root, dirs, files in os.walk(models_dir):
        for file in files:
            if file.endswith('.gguf'):
                src = os.path.join(root, file)
                rel_path = os.path.relpath(src, base_dir)
                additional_files.append((src, rel_path))

# Documentos del agente (si existen)
if os.path.exists(docs_dir):
    for root, dirs, files in os.walk(docs_dir):
        for file in files:
            src = os.path.join(root, file)
            rel_path = os.path.relpath(src, base_dir)
            additional_files.append((src, rel_path))

# Archivos de datos existentes (para preservar configuración del usuario)
if os.path.exists(data_dir):
    # NO incluimos data/ - será creado en tiempo de ejecución
    # Esto permite preservar la configuración del usuario
    pass

# ==================== HIDDEN IMPORTS ====================
# Módulos que PyInstaller no detecta automáticamente
hidden_imports = [
    # Tkinter relacionados
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'tkinter.filedialog',
    'tkinter.scrolledtext',
    'tkinter.simpledialog',
    
    # PIL / Pillow
    'PIL',
    'PIL.Image',
    'PIL.ImageTk',
    'PIL.ImageDraw',
    'PIL.ImageFilter',
    
    # Multimedia
    'pygame',
    'pygame.mixer',
    'cv2',
    'cv2.data',
    
    # Audio/Voz
    'keyboard',
    'pyaudio',
    'speech_recognition',
    'vosk',
    
    # Procesamiento de documentos
    'openpyxl',
    'docx',
    'PyPDF2',
    'pandas',
    'numpy',
    
    # Utilidades
    'psutil',
    'thefuzz',
    'thefuzz.fuzz',
    'thefuzz.process',
    'winshell',
    'win32com',
    'win32com.client',
    
    # IA y modelos
    'llama_cpp',
    'llama_cpp.llama',
    
    # Nuestros módulos
    'bases',
    'bases.avatar_gui',
    'bases.task_manager',
    'bases.startup_manager',
    'bases.video_manager',
    'bases.level_system',
    'bases.diary_system',
    'bases.chat_system',
    'bases.chat_window',
    'bases.mission_system',
    'bases.agent_orchestrator',
    'bases.agents',
    'bases.emotional_intelligence',
    'bases.emotional_persistence',
    'bases.reinforcement_learning',
    'bases.nlp_processor',
    'bases.logger_config',
    'bases.app_context',
    'bases.event_bus',
    'bases.safe_tkinter',
    'bases.agent_visualizer',
    
    # Agente Charlie
    'bases.agent_charlie',
    'bases.agent_charlie.voice_assistant',
    'bases.agent_charlie.command_executor',
    'bases.agent_charlie.text_input',
    'bases.agent_charlie.audio_engine',
    'bases.agent_charlie.config',
]

# ==================== EXCLUDE MODULES ====================
# Módulos que NO queremos incluir (reducen tamaño)
exclude_modules = [
    'matplotlib',
    'scipy',
    'tensorflow',
    'torch',
    'jupyter',
    'notebook',
    'IPython',
    'pytest',
    'unittest',
    'test',
    'tests',
    'distutils',
    'setuptools',
    'pip',
    'ensurepip',
]

# ==================== CONFIGURACIÓN DE PYINSTALLER ====================
a = Analysis(
    ['main.py'],  # Script principal
    
    # Patrones de búsqueda
    pathex=[base_dir],
    
    # Binarios adicionales (DLLs, etc.)
    binaries=[],
    
    # Datas (archivos adicionales)
    datas=additional_files,
    
    # Módulos ocultos
    hiddenimports=hidden_imports,
    
    # Módulos a excluir
    excludes=exclude_modules,
    
    # Hookspath
    hookspath=[],
    
    # Runtime hooks
    runtime_hooks=['runtime_hook.py'] if os.path.exists('runtime_hook.py') else [],
    
    # No usar PKG de módulos excluidos
    noarchive=False,
    
    # Módulos de PyInstaller
    module_collection_mode='py',
)

# ==================== PYZ (Python Zipped) ====================
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# ==================== EXE ====================
exe = EXE(
    pyz,
    
    # Scripts
    a.scripts,
    
    # Binarios
    a.binaries,
    
    # Datas ZIP
    a.zipfiles,
    
    # Datas no ZIP
    a.datas,
    
    # Nombre del ejecutable
    name=app_name,
    
    # Solo Windows
    console=False,  # False = aplicación sin consola (solo ventana)
    
    # Icono (opcional - crear si existe)
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
    
    # Certificado (opcional)
    cert=None,
    key=None,
    
    # No preguntar si ya existe
    strip=False,
    upx=True,  # Compresión UPX (si está instalado)
    
    # Debug
    debug=False,
    
    # Información de versión
    version=None,
    
    # Ejecutar con privilegios de administrador (opcional)
    uac_admin=False,
    
    # Argumentos de línea de comandos
    argv_emulation=False,
    
    # Soporte para ventanas (Windows)
    target_arch='x86_64',
    codesign_identity=None,
    
    # Bootloader ignore sig
    bootloader_ignore_signals=False,
)

# ==================== COLLECT (Solo para modo onedir) ====================
# Nota: Para un solo archivo EXE, no necesitamos COLLECT
# Pero lo dejamos comentado por si quieres cambiar a onedir después

# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name=app_name,
# )

# ==================== CONFIGURACIÓN ADICIONAL ====================
print("=" * 60)
print("📦 CONFIGURACIÓN DE PYINSTALLER")
print("=" * 60)
print(f"📁 Directorio base: {base_dir}")
print(f"📁 Archivos adicionales: {len(additional_files)}")
print(f"🔧 Hidden imports: {len(hidden_imports)}")
print(f"🚫 Excluding modules: {len(exclude_modules)}")
print("=" * 60)

# Verificar archivos importantes
required_files = ['main.py']
for rf in required_files:
    if not os.path.exists(os.path.join(base_dir, rf)):
        print(f"⚠️ ADVERTENCIA: {rf} no encontrado en {base_dir}")

if os.path.exists(assets_dir):
    print(f"✅ Assets encontrados: {assets_dir}")
else:
    print(f"⚠️ ADVERTENCIA: Assets no encontrado: {assets_dir}")

print("=" * 60)
print("🎯 Para generar el EXE ejecuta:")
print("   pyinstaller Asistente_Ania.spec --clean")
print("=" * 60)