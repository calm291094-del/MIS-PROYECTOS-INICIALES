#!/usr/bin/env python3
"""
Script de construcción automática para Ania π+ GGUF
Construye ejecutable y paquete .deb
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

def run_command(cmd, description):
    """Ejecuta un comando y maneja errores"""
    print(f"\n🔨 {description}...")
    print(f"   Comando: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"   ✅ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error en {description}")
        print(f"   Salida: {e.stdout}")
        print(f"   Error: {e.stderr}")
        return False

def build_executable():
    """Construye el ejecutable con PyInstaller"""
    print("\n" + "="*60)
    print("🚀 CONSTRUYENDO EJECUTABLE PORTABLE")
    print("="*60)
    
    # Limpiar builds anteriores
    for dir_name in ['build', 'dist']:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"🗑️  Limpiado: {dir_name}")
    
    # Construir con PyInstaller
    cmd = [sys.executable, '-m', 'PyInstaller', 'ania.spec', '--clean']
    
    if run_command(cmd, "Construyendo ejecutable"):
        print(f"\n✅ Ejecutable construido en: dist/{os.listdir('dist')[0]}")
        return True
    return False

def build_deb_package():
    """Construye paquete .deb"""
    print("\n" + "="*60)
    print("📦 CONSTRUYENDO PAQUETE .deb")
    print("="*60)
    
    # Verificar que estamos en Linux
    if platform.system() != "Linux":
        print("❌ Los paquetes .deb solo se pueden construir en Linux")
        return False
    
    # Verificar que tenemos dpkg-deb
    if shutil.which("dpkg-deb") is None:
        print("❌ dpkg-deb no encontrado. Instala con: sudo apt install dpkg")
        return False
    
    # Crear estructura del paquete .deb
    deb_dir = "ania-gguf_deb"
    
    # Limpiar si existe
    if os.path.exists(deb_dir):
        shutil.rmtree(deb_dir)
    
    # Crear estructura de directorios
    dirs = [
        f"{deb_dir}/DEBIAN",
        f"{deb_dir}/usr/bin",
        f"{deb_dir}/usr/share/ania-gguf",
        f"{deb_dir}/usr/share/applications",
        f"{deb_dir}/usr/share/doc/ania-gguf",
        f"{deb_dir}/var/lib/ania-gguf/models",
        f"{deb_dir}/var/lib/ania-gguf/config",
        f"{deb_dir}/etc/systemd/system",
    ]
    
    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)
    
    # Copiar ejecutable
    dist_dir = "dist"
    if os.path.exists(dist_dir):
        for item in os.listdir(dist_dir):
            item_path = os.path.join(dist_dir, item)
            dest_path = os.path.join(deb_dir, "usr/share/ania-gguf", item)
            
            if os.path.isdir(item_path):
                shutil.copytree(item_path, dest_path)
            else:
                shutil.copy2(item_path, dest_path)
    
    # Crear archivos de control
    create_deb_files(deb_dir)
    
    # Construir paquete .deb
    cmd = ["dpkg-deb", "--build", deb_dir, "ania-gguf_3.1.0_amd64.deb"]
    
    if run_command(cmd, "Construyendo paquete .deb"):
        print(f"\n✅ Paquete .deb construido: ania-gguf_3.1.0_amd64.deb")
        
        # Verificar paquete
        print("\n🔍 Verificando paquete...")
        subprocess.run(["dpkg-deb", "-I", "ania-gguf_3.1.0_amd64.deb"])
        subprocess.run(["dpkg-deb", "-c", "ania-gguf_3.1.0_amd64.deb"])
        
        return True
    return False

def create_deb_files(deb_dir):
    """Crea los archivos necesarios para el paquete .deb"""
    
    # Archivo control
    control_content = """Package: ania-gguf
Version: 3.1.0
Section: net
Priority: optional
Architecture: amd64
Depends: python3, python3-pip, libopenblas-base, libatomic1
Recommends: curl, wget
Maintainer: Ania Team <ania@example.com>
Description: Ania π+ GGUF - Chatbot IA con Modelo Local
 Ania es un chatbot de inteligencia artificial que funciona completamente
 offline utilizando modelos GGUF. Incluye sistema emocional, gestión de
 tareas persistente y una interfaz web moderna.
 .
 Características:
  * Modelo GGUF local sin internet
  * Sistema emocional adaptativo
  * Gestión de tareas persistente
  * Interfaz web responsive
  * Funciona en WiFi y datos móviles
Homepage: https://github.com/ania-gguf/ania
"""
    
    with open(f"{deb_dir}/DEBIAN/control", "w") as f:
        f.write(control_content)
    
    # Script postinst
    postinst_content = """#!/bin/bash
echo "🚀 Configurando Ania GGUF..."
chmod 755 /usr/share/ania-gguf/start_ania.sh
echo "✅ Instalación completada!"
echo "🌐 Accede en: http://localhost:5000"
"""
    
    with open(f"{deb_dir}/DEBIAN/postinst", "w") as f:
        f.write(postinst_content)
    os.chmod(f"{deb_dir}/DEBIAN/postinst", 0o755)
    
    # Archivo .desktop
    desktop_content = """[Desktop Entry]
Type=Application
Name=Ania GGUF
Comment=Chatbot IA con Modelo Local
Exec=/usr/share/ania-gguf/AniaGGUF
Icon=/usr/share/ania-gguf/static/images/ania_icon.png
Terminal=false
Categories=Network;Chat;
"""
    
    with open(f"{deb_dir}/usr/share/applications/ania-gguf.desktop", "w") as f:
        f.write(desktop_content)

def main():
    """Función principal"""
    print("🔨 CONSTRUCTOR DE ANIA π+ GGUF")
    print("="*60)
    
    # Verificar dependencias
    print("🔍 Verificando dependencias...")
    try:
        import PyInstaller
        print("✅ PyInstaller encontrado")
    except ImportError:
        print("❌ PyInstaller no encontrado")
        print("💡 Instala con: pip install pyinstaller")
        return 1
    
    # Opciones de construcción
    print("\n📋 OPCIONES DE CONSTRUCCIÓN:")
    print("1. Solo ejecutable portable")
    print("2. Solo paquete .deb (Linux)")
    print("3. Ambos")
    
    choice = input("\nSelecciona opción (1-3): ").strip()
    
    success = True
    
    if choice in ["1", "3"]:
        success = build_executable() and success
    
    if choice in ["2", "3"] and platform.system() == "Linux":
        success = build_deb_package() and success
    elif choice in ["2", "3"] and platform.system() != "Linux":
        print("❌ Los paquetes .deb solo se pueden construir en Linux")
        success = False
    
    # Resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE CONSTRUCCIÓN")
    print("="*60)
    
    if success:
        print("✅ ¡Construcción completada exitosamente!")
        print("\n📁 ARCHIVOS GENERADOS:")
        
        if os.path.exists("dist"):
            print(f"• Ejecutable: dist/{os.listdir('dist')[0]}")
        
        if os.path.exists("ania-gguf_3.1.0_amd64.deb"):
            print("• Paquete .deb: ania-gguf_3.1.0_amd64.deb")
        
        print("\n🎯 INSTRUCCIONES:")
        print("1. Ejecutable portable: Copia toda la carpeta 'dist/...'")
        print("2. Coloca modelos GGUF en: user_data/models/")
        print("3. Ejecuta: ./AniaGGUF (Linux) o AniaGGUF.exe (Windows)")
        print("4. Accede en: http://localhost:5000")
        
        return 0
    else:
        print("❌ La construcción encontró errores")
        return 1

if __name__ == "__main__":
    sys.exit(main())