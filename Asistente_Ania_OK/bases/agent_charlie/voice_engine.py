# bases/agent_charlie/voice_engine.py
"""
Motor de síntesis de voz para Charlie usando eSpeak como programa externo
No requiere internet, llama directamente al ejecutable espeak.exe
"""

import subprocess
import threading
import re
import os

class VoiceEngine:
    """Motor de voz que ejecuta el programa eSpeak externo"""
    
    def __init__(self):
        self.is_speaking = False
        self.voice_enabled = True
        self.voice_rate = 150  # Velocidad de habla (80-400 palabras por minuto)
        
        # Buscar la ruta del ejecutable de eSpeak
        self.espeak_path = self._find_espeak()
        
        if self.espeak_path:
            print(f"🎤 Motor de voz eSpeak encontrado en: {self.espeak_path}")
        else:
            print("⚠️ No se encontró eSpeak.exe - la voz no funcionará")
            print("   Verifica que eSpeak esté instalado en:")
            print("   C:\\Program Files (x86)\\eSpeak\\command_line\\espeak.exe")
    
    def _find_espeak(self):
        """Buscar el ejecutable de eSpeak en ubicaciones comunes"""
        # Posibles rutas donde puede estar instalado eSpeak
        possible_paths = [
            r"C:\Program Files (x86)\eSpeak\command_line\espeak.exe",
            r"C:\Program Files\eSpeak\command_line\espeak.exe",
            r"C:\Program Files (x86)\eSpeak\espeak.exe",
            r"C:\Program Files\eSpeak\espeak.exe",
            r"C:\eSpeak\command_line\espeak.exe",
            r"C:\eSpeak\espeak.exe",
            r"D:\eSpeak\command_line\espeak.exe",
            r"D:\eSpeak\espeak.exe",
            r"D:\ia\Proyectos a Trabajar\Asistente_Ania_OK\modelo_vosk\eSpeak\espeak.exe",
        ]
        
        # Verificar cada ruta
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # Si no está en las rutas comunes, buscar en el PATH del sistema
        try:
            result = subprocess.run(['where', 'espeak'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        return None
    
    def speak(self, text, wait=False):
        """
        Hacer que Charlie hable el texto
        Args:
            text: Texto a decir
            wait: Si True, espera a que termine de hablar
        """
        if not self.voice_enabled or not text or self.espeak_path is None:
            return
        
        # Limitar texto para no saturar
        if len(text) > 500:
            text = text[:500] + "..."
        
        # Limpiar texto de emojis y caracteres especiales
        text = self._clean_text(text)
        
        if wait:
            self._speak_sync(text)
        else:
            # Hablar en hilo separado para no bloquear
            thread = threading.Thread(target=self._speak_sync, args=(text,), daemon=True)
            thread.start()
    
    def _speak_sync(self, text):
        """Hablar sincrónicamente (bloquea hasta terminar)"""
        if self.espeak_path is None:
            return
        
        try:
            self.is_speaking = True
            # Construir el comando:
            # -v es     -> Voz en español
            # -s N      -> Velocidad (palabras por minuto)
            # el texto  -> Lo que va a decir
            cmd = [self.espeak_path, "-v", "es", "-s", str(self.voice_rate), text]
            
            # Ejecutar y esperar a que termine
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            print(f"⚠️ Error ejecutando eSpeak (código {e.returncode})")
        except Exception as e:
            print(f"⚠️ Error al hablar: {e}")
        finally:
            self.is_speaking = False
    
    def _clean_text(self, text):
        """Limpiar texto de caracteres no hablables para eSpeak"""
        # Reemplazar emojis comunes por palabras
        emojis = {
            '😊': 'sonrisa',
            '😂': 'risa',
            '🥹': 'emoción',
            '😍': 'amor',
            '🤔': 'pensando',
            '😴': 'dormido',
            '🎉': 'fiesta',
            '✨': 'estrellas',
            '☕': 'café',
            '🎌': 'anime',
            '🧟': 'zombie',
            '💝': 'corazón',
            '⚡': 'relámpago',
            '🌟': 'estrella',
            '✅': 'correcto',
            '❌': 'error',
            '⚠️': 'advertencia',
            '🔊': 'sonido',
            '🔇': 'silenciado',
            '🤖': 'robot',
            '👤': 'usuario',
            '📊': 'estadísticas',
            '🎯': 'objetivo',
            '📖': 'diario',
            '⚙️': 'configuración',
            '💾': 'guardar',
            '🗑️': 'eliminar',
            '📤': 'enviar',
            '🔄': 'actualizar',
        }
        
        for emoji, word in emojis.items():
            text = text.replace(emoji, f" {word} ")
        
        # Eliminar asteriscos, guiones bajos y otros símbolos
        text = re.sub(r'[\*\_\#\@]', ' ', text)
        # Eliminar múltiples espacios
        text = re.sub(r'\s+', ' ', text)
        # Eliminar caracteres que puedan causar problemas
        text = re.sub(r'[^\w\s\.\,\?\¡\¿áéíóúüñ]', ' ', text)
        
        return text.strip()
    
    def set_rate(self, rate):
        """Ajustar velocidad de habla (80-400)"""
        self.voice_rate = max(80, min(400, rate))
    
    def set_volume(self, volume):
        """eSpeak no soporta control de volumen desde la línea de comandos"""
        pass
    
    def set_voice_enabled(self, enabled):
        """Activar/desactivar voz"""
        self.voice_enabled = enabled
    
    def is_available(self):
        """Verificar si la voz está disponible"""
        return self.espeak_path is not None
    
    def stop(self):
        """Detener la voz actual (no implementado para eSpeak externo)"""
        pass