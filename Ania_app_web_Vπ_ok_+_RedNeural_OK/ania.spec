# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Archivos y directorios adicionales a incluir
datas = [
    ('templates', 'templates'),
    ('static', 'static'),
    ('knowledge_base', 'knowledge_base'),
    ('model_h5', 'model_h5'),
    ('tasks.json', '.'),
    ('command_aliases.json', '.'),
    ('user_preferences.json', '.'),
    ('static/images', 'static/images')
]

# Archivos ocultos a excluir
excludes = [
    'tkinter',
    'test',
    'unittest',
    'pydoc',
    'pdb',
    'pyreadline',
    'pygments',
    'sphinx',
    'IPython',
    'jupyter',
    'notebook',
    'matplotlib',
    'scipy',
    'pandas',
    'sympy',
    'numpy',
    'PIL',
    'PyQt5',
    'PySide2',
    'wx',
    'curses',
    'setuptools',
    'pip',
    'distutils',
    'wheel',
    'pkg_resources',
    'debugpy',
    'debugger',
    'prompt_toolkit',
    'colorama'
]

# Opciones de PyInstaller
a = Analysis(
    ['Ania_app_web.py'],  # Archivo principal
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'flask',
        'flask_cors',
        'tensorflow',
        'tensorflow.keras',
        'numpy',
        'nltk',
        'netifaces',
        'uuid',
        'json',
        'pickle',
        'datetime',
        're',
        'glob',
        'os',
        'sys',
        'time',
        'random',
        'socket',
        'webbrowser'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    cipher=block_cipher
)

# Configuración para un solo EXE
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Configuración del EXE
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Ania_Chatbot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Comprimir con UPX (reduce tamaño)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Cambiar a True para ver consola de depuración
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='static/images/ania_avatar_friendly.ico',  # Opcional: agregar icono
    version='3.1.0'
)

# Configuración para COLLECT (solo si no es onefile)
# coll = COLLECT(exe, ...)