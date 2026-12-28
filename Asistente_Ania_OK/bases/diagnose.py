# diagnose.py
import os
import sys
import cv2
import tkinter as tk
from PIL import Image, ImageTk

def check_video_files():
    """Verificar archivos de video"""
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        print("❌ No existe la carpeta assets/")
        return False
    
    video_files = [
        "avatar_idle.mp4",
        "avatar_camina.mp4",
        "avatar_baila.mp4",
        "avatar_tareas.mp4",
        "avatar_pantalla.mp4",
        "avatar_principal.mp4"
    ]
    
    print("🔍 Verificando archivos de video...")
    for video in video_files:
        path = os.path.join(assets_dir, video)
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"  ✅ {video} - {size:,} bytes")
            
            # Intentar abrir con OpenCV
            try:
                cap = cv2.VideoCapture(path)
                if cap.isOpened():
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    cap.release()
                    print(f"     FPS: {fps}, Frames: {frames}")
                else:
                    print(f"     ⚠️  No se puede abrir con OpenCV")
            except Exception as e:
                print(f"     ❌ Error abriendo: {e}")
        else:
            print(f"  ❌ {video} - NO ENCONTRADO")
    
    return True

def check_dependencies():
    """Verificar dependencias"""
    print("\n🔍 Verificando dependencias...")
    
    try:
        import cv2
        print(f"  ✅ OpenCV v{cv2.__version__}")
    except ImportError:
        print("  ❌ OpenCV no instalado")
    
    try:
        import PIL
        print(f"  ✅ PIL v{PIL.__version__}")
    except ImportError:
        print("  ❌ PIL no instalado")
    
    try:
        import pygame
        print(f"  ✅ Pygame v{pygame.version.ver}")
    except ImportError:
        print("  ❌ Pygame no instalado")

def main():
    """Función principal de diagnóstico"""
    print("=" * 60)
    print("🩺 DIAGNÓSTICO DE ASISTENTE ANIA")
    print("=" * 60)
    
    check_dependencies()
    print("\n")
    check_video_files()
    
    print("\n" + "=" * 60)
    print("💡 RECOMENDACIONES:")
    print("1. Asegúrate de que todos los archivos de video estén en assets/")
    print("2. Los videos deben ser MP4 compatibles con OpenCV")
    print("3. Tamaño recomendado: 100x100 píxeles")
    print("4. Duración recomendada: 3-10 segundos")
    print("=" * 60)

if __name__ == "__main__":
    main()