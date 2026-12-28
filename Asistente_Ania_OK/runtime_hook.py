# -*- coding: utf-8 -*-

"""
runtime_hook.py - Hook simple para PyInstaller
Maneja las rutas cuando se ejecuta desde el ejecutable portable
"""

import sys
import os
from pathlib import Path


def setup_portable_paths():
    """
    Configurar rutas para modo portable
    Esta función se ejecuta automáticamente al iniciar
    """
    if getattr(sys, 'frozen', False):
        # Estamos en modo ejecutable (portable)
        base_path = Path(sys.executable).parent
        
        # Crear carpetas necesarias si no existen
        for folder in ['data', 'logs']:
            folder_path = base_path / folder
            folder_path.mkdir(exist_ok=True)
        
        # Establecer variables de entorno
        os.environ['ANIA_BASE_PATH'] = str(base_path)
        os.environ['ANIA_DATA_PATH'] = str(base_path / 'data')
        
        # Agregar rutas al PATH de Python
        if str(base_path) not in sys.path:
            sys.path.insert(0, str(base_path))
        
        bases_path = base_path / 'bases'
        if bases_path.exists() and str(bases_path) not in sys.path:
            sys.path.insert(0, str(bases_path))
        
        print(f"🔧 Modo portable activado")
        print(f"📁 Base: {base_path}")
        print(f"📁 Datos: {base_path / 'data'}")
        
        return True
    
    return False


# Ejecutar configuración
setup_portable_paths()