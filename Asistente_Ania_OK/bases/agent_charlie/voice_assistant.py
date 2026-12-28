# bases/agent_charlie/voice_assistant.py
"""
Asistente de voz Charlie - Modo texto con eSpeak externo
"""

from .command_executor import CommandExecutor
from .config import *

# Importar modo texto
try:
    from .text_input import TextInputMode
    TEXT_MODE_AVAILABLE = True
except ImportError:
    TEXT_MODE_AVAILABLE = False
    print("⚠️ Modo texto no disponible")

class VoiceAssistant:
    def __init__(self, wake_word=WAKE_WORD, mode=LISTENING_MODE, use_text_mode=True, parent_window=None):
        self.wake_word = wake_word.lower()
        self.mode = mode
        self.use_text_mode = use_text_mode and TEXT_MODE_AVAILABLE
        self.parent_window = parent_window
        self.executor = CommandExecutor()
        self.text_mode = None
        
        # Inicializar modo texto si está habilitado
        if self.use_text_mode:
            self.text_mode = TextInputMode(self.executor, parent_window)
            print("✅ Charlie: Modo texto habilitado")
    
    def start(self):
        """Iniciar Charlie en modo texto"""
        if self.use_text_mode and self.text_mode:
            print("\n" + "="*60)
            print("🤖 AGENTE CHARLIE - MODO TEXTO CON VOZ (eSpeak)")
            print("="*60)
            print("Para usar Charlie, escribe comandos en la ventana que aparecerá.")
            print("Charlie HABLARÁ las respuestas usando eSpeak.")
            print("\nEjemplos de comandos:")
            print("  • 'dime la hora' - Muestra y dice la hora actual")
            print("  • 'abrir navegador' - Abre el navegador web")
            print("  • 'escribir hola mundo' - Escribe el texto donde estés")
            print("  • 'buscar en internet python' - Busca en Google")
            print("="*60 + "\n")
            
            # Iniciar modo texto
            self.text_mode.start()
    
    def speak(self, text):
        """Hacer que Charlie hable (método público)"""
        if self.text_mode and hasattr(self.text_mode, 'voice_engine') and self.text_mode.voice_engine:
            if hasattr(self.text_mode, 'voice_var') and self.text_mode.voice_var.get():
                self.text_mode.voice_engine.speak(text)
    
    def stop(self):
        """Detener Charlie"""
        if self.text_mode:
            self.text_mode.stop()
    
    def is_available(self):
        """Verificar si Charlie está disponible"""
        return self.use_text_mode