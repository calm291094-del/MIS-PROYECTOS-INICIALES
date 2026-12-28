# -*- mode: python ; coding: utf-8 -*-
# Archivo .spec generado automáticamente para Ania Chatbot
# Fecha: 2026-01-02 20:54:08
# Versión: 3.1.0

block_cipher = None

# ========== ANÁLISIS DEL SCRIPT PRINCIPAL ==========
a = Analysis(
    ['Ania_app_web.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Archivos y carpetas a incluir
        ('templates', 'templates'),
        ('static', 'static'),
        ('knowledge_base', 'knowledge_base'),
        ('model_h5', 'model_h5'),
        ('nltk_init.py', '.'),
        
        # Archivos JSON (se copian pero se guardarán en directorio de usuario)
        ('tasks.json', '.'),
        ('command_aliases.json', '.'),
        ('user_preferences.json', '.'),
        
        # Imágenes
        ('static/images', 'static/images'),
    ],
    hiddenimports=[
        # Flask y extensiones
        'flask',
        'flask_cors',
        'flask.cli',
        
        # TensorFlow y Keras
        'tensorflow',
        'tensorflow.keras',
        'tensorflow.python',
        'tensorflow._api.v2',
        'tensorflow.python.keras',
        'keras',
        
        # Procesamiento de datos
        'numpy',
        'numpy.core._dtype_ctypes',
        'numpy.core._multiarray_umath',
        
        # NLTK y procesamiento de lenguaje
        'nltk',
        'nltk.tokenize',
        'nltk.stem',
        'nltk.corpus',
        'nltk.chunk',
        'nltk.tag',
        
        # Redes y sistema
        'netifaces',
        
        # Utilidades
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
        'collections.abc',
        'html',
        
        # Hooks especiales
        'pkg_resources',
        'pkg_resources.py2_warn',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['nltk_init.py'],  # Hook para inicializar NLTK
    excludes=[
        # Módulos pesados innecesarios
        'tkinter',
        'matplotlib',
        'scipy',
        'pandas',
        'pygame',
        'pyqt5',
        'pyside2',
        'wx',
        'IPython',
        'jupyter',
        'notebook',
        'test',
        'unittest',
        'pydoc',
        'pdb',
        'setuptools',
        'pip',
        'wheel',
        'distutils',
        'Cython',
        'sympy',
        'sklearn',
        'torch',
        'theano',
        'mxnet',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)

# ========== CONFIGURACIÓN DEL PAQUETE PYTHON ==========
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ========== CONFIGURACIÓN DEL EJECUTABLE ==========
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
    upx=True,  # Comprimir con UPX (reduce tamaño significativamente)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Sin consola (aplicación de ventana)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='static/images/ania_avatar_friendly.ico' if os.path.exists('static/images/ania_avatar_friendly.ico') else None,
    version='3.1.0'
)

# Nota: No usamos COLLECT porque queremos un solo archivo (--onefile)
