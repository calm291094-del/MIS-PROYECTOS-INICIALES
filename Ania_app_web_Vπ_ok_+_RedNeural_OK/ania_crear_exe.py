# ania_crear_exe.py
# Script para crear un EXE portable de Ania Chatbot
# Autor: Sistema Automatizado

import os
import sys
import shutil
import subprocess
import json
import platform
from datetime import datetime

class AniaEXEBuilder:
    def __init__(self):
        self.project_name = "Ania_Chatbot"
        self.version = "3.1.0"
        self.build_dir = "build_exe"
        self.dist_dir = "dist"
        self.temp_dir = "temp_build"
        self.requirements_file = "requirements_exe.txt"
        
        # Sistema operativo
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.is_linux = self.system == "Linux"
        self.is_mac = self.system == "Darwin"
        
        # Colores para consola (Windows)
        if self.is_windows:
            os.system("color")
        
        # Rutas de archivos importantes
        self.essential_files = [
            "Ania_app_web.py",
            "templates/chat.html",
            "static/",
            "knowledge_base/",
            "model_h5/",
            "tasks.json",
            "command_aliases.json",
            "user_preferences.json"
        ]
        
        self.print_banner()
    
    def print_banner(self):
        """Mostrar banner de inicio"""
        print("\n" + "="*70)
        print("🧠 ANIA CHATBOT - CONSTRUCTOR DE EXECUTABLE PORTABLE")
        print(f"⚡ Versión: {self.version} | Sistema: {self.system}")
        print("📦 Creando un único archivo EXE auto-contenido")
        print("="*70)
    
    def check_requirements(self):
        """Verificar requisitos previos"""
        print("\n[1/8] 🔍 VERIFICANDO REQUISITOS...")
        
        # Verificar Python
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
            print(f"  ❌ Python {python_version.major}.{python_version.minor} detectado")
            print("  💡 Se requiere Python 3.8 o superior")
            return False
        print(f"  ✅ Python {python_version.major}.{python_version.minor}.{python_version.micro} - OK")
        
        # Verificar archivos esenciales
        missing_files = []
        for file in self.essential_files:
            if file.endswith('/'):
                if not os.path.exists(file):
                    missing_files.append(file)
            else:
                if not os.path.exists(file):
                    missing_files.append(file)
        
        if missing_files:
            print("  ❌ Archivos faltantes:")
            for file in missing_files:
                print(f"    - {file}")
            return False
        print("  ✅ Todos los archivos esenciales encontrados")
        
        # Verificar PyInstaller
        try:
            import PyInstaller
            print(f"  ✅ PyInstaller disponible")
        except ImportError:
            print("  ❌ PyInstaller no está instalado")
            print("  💡 Instalando automáticamente...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("  ✅ PyInstaller instalado")
        
        return True
    
    def create_requirements_file(self):
        """Crear archivo de requisitos optimizado para EXE"""
        print("\n[2/8] 📋 CREANDO ARCHIVO DE REQUISITOS OPTIMIZADO...")
        
        requirements = [
            "flask==2.3.3",
            "flask-cors==4.0.0",
            "tensorflow-cpu==2.13.0",  # Versión CPU para reducir tamaño
            "numpy==1.24.3",
            "nltk==3.8.1",
            "netifaces==0.11.0",
            "pyinstaller==5.13.0",     # Solo para construcción
            "pyinstaller-hooks-contrib==2023.6"  # Hooks adicionales
        ]
        
        with open(self.requirements_file, 'w', encoding='utf-8') as f:
            for req in requirements:
                f.write(req + "\n")
        
        print(f"  ✅ Archivo creado: {self.requirements_file}")
        return True
       
    def download_nltk_data(self):
        """Descargar datos necesarios de NLTK"""
        print("\n[4/8] 📚 DESCARGANDO RECURSOS NLTK...")
        
        try:
            import nltk
            
            # Datos necesarios para español
            nltk_data = [
                ('punkt', 'tokenizers/punkt'),
                ('stopwords', 'corpora/stopwords'),
                ('wordnet', 'corpora/wordnet'),
                ('omw-eng', 'corpora/omw'),
                ('spanish', 'taggers/spanish')
            ]
            
            for data_id, data_path in nltk_data:
                try:
                    print(f"  ↪ Descargando {data_id}...")
                    nltk.download(data_id, quiet=True)
                except:
                    print(f"  ⚠️  No se pudo descargar {data_id}, continuando...")
            
            # Crear archivo de inicialización para NLTK
            self.create_nltk_init_file()
            print("  ✅ Recursos NLTK configurados")
            return True
        except Exception as e:
            print(f"  ⚠️  Error con NLTK: {e}")
            return True  # Continuar aunque falle
    
    def create_nltk_init_file(self):
        """Crear archivo para inicializar NLTK en modo EXE"""
        nltk_init = """
import nltk
import os
import sys

# Configurar NLTK para modo EXE
if getattr(sys, 'frozen', False):
    # Si estamos en un EXE
    nltk_data_dir = os.path.join(sys._MEIPASS, 'nltk_data')
    if not os.path.exists(nltk_data_dir):
        nltk_data_dir = os.path.join(os.path.dirname(sys.executable), 'nltk_data')
else:
    nltk_data_dir = None

# Configurar path de datos NLTK
if nltk_data_dir and os.path.exists(nltk_data_dir):
    nltk.data.path.append(nltk_data_dir)
"""
        
        with open("nltk_init.py", 'w', encoding='utf-8') as f:
            f.write(nltk_init)
    
    def modify_main_file_for_exe(self):
        """Modificar el archivo principal para compatibilidad con EXE"""
        print("\n[5/8] 🔧 MODIFICANDO ARCHIVO PRINCIPAL PARA EXE...")
        
        try:
            with open("Ania_app_web.py", 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Agregar código para manejar rutas en modo EXE al inicio
            exe_code = '''
import sys
import os

# ================= CONFIGURACIÓN PARA MODO EXE =================
def get_base_path():
    """Obtener ruta base dependiendo del modo (EXE o desarrollo)"""
    if getattr(sys, 'frozen', False):
        # Si estamos en un EXE
        base_path = sys._MEIPASS
    else:
        # Si estamos en desarrollo
        base_path = os.path.dirname(os.path.abspath(__file__))
    return base_path

# Configurar rutas para modo EXE
BASE_DIR = get_base_path()
'''
            
            # Buscar la sección de configuración inicial
            config_section = '# === CONFIGURACIÓN INICIAL ==='
            if config_section in content:
                # Insertar después de la sección de imports
                imports_end = content.find(config_section)
                new_content = content[:imports_end] + exe_code + content[imports_end:]
                
                # Reemplazar rutas estáticas
                replacements = {
                    "KNOWLEDGE_BASE_PATH = 'knowledge_base'": 
                        "KNOWLEDGE_BASE_PATH = os.path.join(BASE_DIR, 'knowledge_base') if not os.path.exists('knowledge_base') else 'knowledge_base'",
                    
                    "MODEL_H5_PATH = 'model_h5'": 
                        "MODEL_H5_PATH = os.path.join(BASE_DIR, 'model_h5') if not os.path.exists('model_h5') else 'model_h5'",
                    
                    "STATIC_PATH = 'static'": 
                        "STATIC_PATH = os.path.join(BASE_DIR, 'static') if not os.path.exists('static') else 'static'",
                    
                    "IMAGES_PATH = os.path.join(STATIC_PATH, 'images')": 
                        "IMAGES_PATH = os.path.join(STATIC_PATH, 'images')",
                    
                    "TASKS_FILE = 'tasks.json'": 
                        "TASKS_FILE = 'tasks.json'  # Se guarda en directorio de usuario",
                    
                    "ALIAS_FILE = 'command_aliases.json'": 
                        "ALIAS_FILE = 'command_aliases.json'  # Se guarda en directorio de usuario",
                    
                    "USER_PREFS_FILE = 'user_preferences.json'": 
                        "USER_PREFS_FILE = 'user_preferences.json'  # Se guarda en directorio de usuario"
                }
                
                for old, new in replacements.items():
                    new_content = new_content.replace(old, new)
                
                # Guardar copia de seguridad
                backup_file = "Ania_app_web.py.backup"
                if not os.path.exists(backup_file):
                    with open(backup_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"  ✅ Backup creado: {backup_file}")
                
                # Guardar archivo modificado
                with open("Ania_app_web.py", 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                print("  ✅ Archivo principal modificado para EXE")
                return True
            else:
                print("  ⚠️  No se encontró la sección de configuración")
                return False
                
        except Exception as e:
            print(f"  ❌ Error modificando archivo: {e}")
            return False
    
    def create_exe_spec_file(self):
        """Crear archivo .spec para PyInstaller"""
        print("\n[6/8] 📄 CREANDO ARCHIVO DE CONFIGURACIÓN (.spec)...")
        
        spec_content = f"""# -*- mode: python ; coding: utf-8 -*-
# Archivo .spec generado automáticamente para Ania Chatbot
# Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# Versión: {self.version}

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
    hooksconfig={{}},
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
    name='{self.project_name}',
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
    version='{self.version}'
)

# Nota: No usamos COLLECT porque queremos un solo archivo (--onefile)
"""
        
        spec_file = f"{self.project_name}.spec"
        with open(spec_file, 'w', encoding='utf-8') as f:
            f.write(spec_content)
        
        print(f"  ✅ Archivo .spec creado: {spec_file}")
        return spec_file
    
    def build_exe(self, spec_file):
        """Construir el ejecutable usando PyInstaller"""
        print("\n[7/8] 🔨 CONSTRUYENDO EJECUTABLE...")
        print("  ⏳ Esto puede tardar varios minutos. Por favor, sea paciente...")
        
        try:
            # Comando de PyInstaller
            cmd = [
                sys.executable,
                "-m",
                "PyInstaller",
                "--clean",  # Limpiar builds anteriores
                "--onefile",  # Un solo archivo EXE
                "--noconsole",  # Sin ventana de consola
                "--distpath", self.dist_dir,  # Carpeta de salida
                "--workpath", "build",  # Carpeta temporal
                "--specpath", ".",  # Carpeta del spec
                spec_file
            ]
            
            # Agregar opciones específicas del sistema
            if self.is_windows:
                cmd.extend(["--windowed"])  # Aplicación de ventana en Windows
            elif self.is_mac:
                cmd.extend(["--windowed"])  # Aplicación de ventana en Mac
            
            # Ejecutar PyInstaller
            print(f"  ↪ Ejecutando: {' '.join(cmd)}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            # Mostrar salida en tiempo real
            for line in process.stdout:
                if "INFO:" in line or "WARNING:" in line or "ERROR:" in line:
                    print(f"    {line.strip()}")
            
            process.wait()
            
            if process.returncode == 0:
                print("  ✅ Ejecutable construido exitosamente")
                return True
            else:
                print(f"  ❌ Error en la construcción (código: {process.returncode})")
                return False
                
        except Exception as e:
            print(f"  ❌ Error durante la construcción: {e}")
            return False
    
    def cleanup(self):
        """Limpiar archivos temporales"""
        print("\n[8/8] 🧹 LIMPIANDO ARCHIVOS TEMPORALES...")
        
        # Archivos y carpetas a eliminar
        temp_items = [
            "build",
            "__pycache__",
            "*.spec",
            "requirements_exe.txt",
            "nltk_init.py",
            "*.pyc"
        ]
        
        for item in temp_items:
            try:
                if '*' in item:
                    import glob
                    for file in glob.glob(item):
                        if os.path.exists(file):
                            os.remove(file)
                elif os.path.exists(item):
                    if os.path.isdir(item):
                        shutil.rmtree(item)
                    else:
                        os.remove(item)
            except:
                pass  # Ignorar errores en limpieza
        
        print("  ✅ Limpieza completada")
    
    def verify_exe(self):
        """Verificar que el EXE se creó correctamente"""
        print("\n📋 VERIFICANDO RESULTADO...")
        
        exe_name = f"{self.project_name}"
        if self.is_windows:
            exe_name += ".exe"
        
        exe_path = os.path.join(self.dist_dir, exe_name)
        
        if os.path.exists(exe_path):
            exe_size = os.path.getsize(exe_path) / (1024 * 1024)  # Tamaño en MB
            print(f"  ✅ EJECUTABLE CREADO: {exe_path}")
            print(f"  📏 Tamaño: {exe_size:.2f} MB")
            print(f"  📂 Ubicación: {os.path.abspath(exe_path)}")
            
            # Información adicional
            print("\n🎯 INSTRUCCIONES DE USO:")
            print("  1. El archivo es completamente portable")
            print("  2. Ejecútalo haciendo doble clic")
            print("  3. Se abrirá automáticamente tu navegador en http://localhost:5000")
            print("  4. Para usar en otros dispositivos:")
            print("     - Comparte el ejecutable")
            print("     - En otros dispositivos, accede via http://[IP_DEL_PC]:5000")
            print("     - Usa el comando /conexion en el chat para ver las IPs disponibles")
            
            return True
        else:
            print(f"  ❌ No se encontró el ejecutable: {exe_path}")
            return False
    
    def create_readme(self):
        """Crear archivo README para el usuario"""
        readme_content = f"""# ANIA CHATBOT - Ejecutable Portable

## Información del Ejecutable
- **Versión:** {self.version}
- **Fecha de construcción:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Sistema:** {self.system}
- **Tamaño aproximado:** 200-300 MB

## Cómo Usar

### Ejecución Local
1. Haz doble clic en `{self.project_name}{'.exe' if self.is_windows else ''}`
2. Se abrirá automáticamente tu navegador en: http://localhost:5000
3. ¡Comienza a chatear con Ania!

### Acceso desde Otros Dispositivos
1. Asegúrate de que ambos dispositivos estén en la misma red WiFi
2. En el chat de Ania, escribe: `/conexion`
3. Ania te mostrará las direcciones IP disponibles
4. Desde otro dispositivo, ve a: http://[IP_DEL_PC]:5000

### Comandos Principales
- `/ayuda` - Muestra todos los comandos disponibles
- `/tareas` - Gestiona tus tareas
- `/modelo` - Información del modelo neuronal
- `/emocion` - Estado emocional de Ania
- `/conexion` - Cómo conectar desde otros dispositivos

## Características
✅ Sistema de tareas persistente
✅ Modelo neuronal con deep learning
✅ Sistema emocional adaptativo
✅ Acceso desde múltiples dispositivos
✅ Base de conocimiento extensible
✅ Completamente portable (no requiere instalación)

## Solución de Problemas

### El navegador no se abre automáticamente
- Abre manualmente tu navegador
- Ve a: http://localhost:5000

### Error de puerto en uso
- Cierra otras instancias de Ania
- O usa: http://localhost:5001 (cambiando el puerto)

### No puedo acceder desde otros dispositivos
- Verifica que estén en la misma red
- Desactiva el firewall temporalmente
- Usa la IP correcta mostrada por `/conexion`

## Notas Importantes
- Todas las tareas y preferencias se guardan automáticamente
- El modelo neuronal se carga al inicio (puede tardar unos segundos)
- Para mejores resultados, usa conexión estable

---

© {datetime.now().year} Ania Chatbot - Sistema de IA Conversacional
"""
        
        readme_file = os.path.join(self.dist_dir, "LEEME.txt")
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"  📄 Archivo de ayuda creado: {readme_file}")
    
    def run(self):
        """Ejecutar todo el proceso de construcción"""
        print(f"\n🚀 INICIANDO CONSTRUCCIÓN DE {self.project_name} v{self.version}")
        print("="*70)
        
        steps = [
            (self.check_requirements, "Verificar requisitos"),
            (self.create_requirements_file, "Crear archivo de requisitos"),
            (self.download_nltk_data, "Configurar NLTK"),
            (self.modify_main_file_for_exe, "Modificar para EXE"),
            (self.create_exe_spec_file, "Crear archivo .spec"),
            (lambda: self.build_exe(f"{self.project_name}.spec"), "Construir EXE"),
            (self.cleanup, "Limpiar archivos temporales")
        ]
        
        all_success = True
        for i, (step_func, step_name) in enumerate(steps, 1):
            try:
                if not step_func():
                    print(f"\n❌ ERROR en paso {i}: {step_name}")
                    all_success = False
                    break
            except Exception as e:
                print(f"\n❌ EXCEPCIÓN en paso {i} ({step_name}): {e}")
                all_success = False
                break
        
        if all_success:
            if self.verify_exe():
                self.create_readme()
                
                print("\n" + "="*70)
                print("🎉 ¡CONSTRUCCIÓN COMPLETADA EXITOSAMENTE!")
                print("="*70)
                print("\n📋 RESUMEN:")
                print(f"  • Ejecutable: {self.project_name}{'.exe' if self.is_windows else ''}")
                print(f"  • Ubicación: dist/")
                print(f"  • Sistema: {self.system}")
                print(f"  • Versión: {self.version}")
                print("\n🚀 ¡Tu Ania Chatbot portable está listo!")
                print("💡 Ejecuta el archivo en la carpeta 'dist' para comenzar.")
                
                # Preguntar si abrir la carpeta
                if self.is_windows:
                    open_folder = input("\n¿Abrir carpeta con el ejecutable? (s/n): ").lower()
                    if open_folder == 's':
                        os.startfile("dist")
            else:
                print("\n❌ La construcción falló en la verificación final")
        else:
            print("\n❌ CONSTRUCCIÓN FALLIDA")
            print("💡 Revisa los mensajes de error y vuelve a intentar")
        
        print("\n" + "="*70)
        
        # Restaurar backup si existe
        if os.path.exists("Ania_app_web.py.backup"):
            restore = input("\n¿Restaurar el archivo original? (s/n): ").lower()
            if restore == 's':
                shutil.copy("Ania_app_web.py.backup", "Ania_app_web.py")
                os.remove("Ania_app_web.py.backup")
                print("✅ Archivo original restaurado")

def main():
    """Función principal"""
    try:
        builder = AniaEXEBuilder()
        builder.run()
    except KeyboardInterrupt:
        print("\n\n⏹️  Construcción cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()