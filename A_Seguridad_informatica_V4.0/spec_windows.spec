# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_all, collect_submodules, collect_data_files
from PyInstaller.utils.hooks import logger, exec_statement
import PyInstaller.config
import PyInstaller.log as logging

# Configuración básica
a = Analysis(
    ['main.py'],  # Archivo principal
    pathex=[],  # Ruta base
    binaries=[],  # Binarios adicionales
    datas=[
        # Incluir assets si existen
        ('assets', 'assets'),
        # Incluir plantillas de reportes
        ('templates', 'templates'),
        # Incluir icono
        ('assets/icon.ico', '.'),
    ],
    hiddenimports=[
        # Módulos que PyInstaller no detecta automáticamente
        'tkinter',
        'tkinter.ttk',
        'PIL',
        'PIL._tkinter_finder',
        'win10toast',
        'win32api',
        'win32con',
        'win32com',
        'win32com.shell',
        'win32com.shell.shell',
        'psutil',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'matplotlib.pyplot',
        'numpy',
        'email',
        'email.mime',
        'email.mime.text',
        'email.mime.multipart',
        'email.mime.base',
        'email.encoders',
        'smtplib',
        'socket',
        'platform',
        'threading',
        'schedule',
        'json',
        'csv',
        'zipfile',
        'datetime',
        'time',
        'ipaddress',
        're',
        'subprocess',
        'concurrent',
        'concurrent.futures',
        # Módulos de seguridad/red
        'winreg',
        '_socket',
        '_ssl',
        # Módulos del proyecto
        'classes.sistema_alertas',
        'classes.escaner_red',
        'classes.reportes',
        'classes.monitoreo_auto',
        'classes.sistema_tray',
        'classes.compliance',
        'utils.config_manager',
        'utils.helpers',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Excluir módulos innecesarios para reducir tamaño
        'test',
        'unittest',
        'pydoc',
        'pdb',
        'pyreadline',
        'difflib',
        'doctest',
        'pickle',
        'curses',
        'idlelib',
        'turtle',
        'tarfile',
        'distutils',
        'ensurepip',
        'venv',
        'http',
        'html',
        'xml',
        'xmlrpc',
        'pydoc_data',
        'lib2to3',
        'mypy',
        'jupyter',
        'notebook',
        'ipykernel',
        'qtpy',
        'PyQt5',
        'PySide2',
        'pygments',
        'sphinx',
        'numpydoc',
        'babel',
        'setuptools',
        'pip',
        'wheel',
        'twine',
        'virtualenv',
        'ipython',
        'spyder',
        # Excluir backends de matplotlib no necesarios
        'matplotlib.backends.backend_qt5',
        'matplotlib.backends.backend_qt4',
        'matplotlib.backends.backend_gtk3',
        'matplotlib.backends.backend_gtk4',
        'matplotlib.backends.backend_wx',
        'matplotlib.backends.backend_macosx',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# Configurar icono
icon_path = 'assets/icon.ico' if os.path.exists('assets/icon.ico') else None

# Configuración de PyInstaller
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# Configurar el EXE
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CySecAuditor',  # Nombre del ejecutable
    debug=False,  # No incluir información de debug
    bootloader_ignore_signals=False,
    strip=False,  # No strip para mantener compatibilidad
    upx=True,  # Comprimir con UPX (reduce tamaño)
    upx_exclude=[],  # No excluir nada de UPX
    runtime_tmpdir=None,
    console=False,  # Sin consola (aplicación GUI)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,  # Icono de la aplicación
)

# Configurar recolección de datos adicionales
if sys.platform == 'win32':
    # Para Windows, incluir recursos específicos
    try:
        from PyInstaller.utils.win32 import icon
        if icon_path and os.path.exists(icon_path):
            a.datas.append((icon_path, '.'))
    except:
        pass

# Configuración de COLLECT (solo si se necesita directorio)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CySecAuditor'  # Nombre de la carpeta de salida
)