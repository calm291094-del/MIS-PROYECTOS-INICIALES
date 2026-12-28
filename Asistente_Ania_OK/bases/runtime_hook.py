# runtime_hook.py
import sys
import os

def runtime_hook():
    """
    Runtime hook para PyInstaller.
    Se ejecuta antes de que comience la aplicación.
    """
    # Si estamos en modo frozen (empaquetado)
    if getattr(sys, 'frozen', False):
        # La carpeta de la aplicación es donde está el ejecutable
        if hasattr(sys, '_MEIPASS'):
            # Modo onefile - temporal extraction
            base_path = sys._MEIPASS
        else:
            # Modo onedir - directorio del ejecutable
            base_path = os.path.dirname(sys.executable)
        
        # Asegurar que las rutas existan
        required_dirs = [
            os.path.join(base_path, 'assets'),
            os.path.join(base_path, 'bases'),
            os.path.join(base_path, 'data'),
        ]
        
        for dir_path in required_dirs:
            if not os.path.exists(dir_path):
                try:
                    os.makedirs(dir_path, exist_ok=True)
                except:
                    pass
        
        # Actualizar sys.path
        if base_path not in sys.path:
            sys.path.insert(0, base_path)
        
        # Configurar variables de entorno
        os.environ['ANIA_APP_DIR'] = base_path
        os.environ['ANIA_DATA_DIR'] = os.path.join(base_path, 'data')
        os.environ['ANIA_ASSETS_DIR'] = os.path.join(base_path, 'assets')
        os.environ['ANIA_BASES_DIR'] = os.path.join(base_path, 'bases')

# Ejecutar el hook
runtime_hook()