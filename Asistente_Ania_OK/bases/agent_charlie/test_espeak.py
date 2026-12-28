import subprocess

# Cambia esta ruta por la ubicación REAL de tu espeak.exe
espeak_path = r"C:\Program Files (x86)\eSpeak\command_line\espeak.exe"

# Probar que funciona
try:
    cmd = [espeak_path, "-v", "es", "-s", "150", "Hola, estoy funcionando correctamente"]
    subprocess.run(cmd, check=True)
    print("✅ eSpeak funciona correctamente")
except FileNotFoundError:
    print(f"❌ No se encontró eSpeak en: {espeak_path}")
    print("Busca manualmente la ubicación de espeak.exe en tu PC")
except Exception as e:
    print(f"❌ Error: {e}")