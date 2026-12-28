# bases/agent_charlie/text_input.py
"""
Modo de entrada de texto para el Agente Charlie (sin micrófono)
Con soporte de voz usando eSpeak externo
"""

import threading
import tkinter as tk
from tkinter import scrolledtext

class TextInputMode:
    """
    Permite usar el Agente Charlie escribiendo texto en lugar de hablar.
    """
    
    def __init__(self, command_executor, parent_window=None):
        self.executor = command_executor
        self.parent_window = parent_window
        self.is_active = False
        self.input_window = None
        self.history = []
        
        # Motor de voz
        self.voice_engine = None
        self._init_voice()
    
    def _init_voice(self):
        """Inicializar motor de voz con eSpeak externo"""
        try:
            from .voice_engine import VoiceEngine
            self.voice_engine = VoiceEngine()
            if self.voice_engine.is_available():
                print("🔊 Charlie puede hablar usando eSpeak")
            else:
                print("⚠️ Voz no disponible - eSpeak no encontrado")
        except ImportError as e:
            print(f"⚠️ Voz no disponible: {e}")
            self.voice_engine = None
    
    def start(self):
        """Iniciar el modo de entrada por texto"""
        self.is_active = True
        self._show_input_dialog()
    
    def stop(self):
        """Detener el modo de entrada"""
        self.is_active = False
        if self.input_window:
            try:
                self.input_window.destroy()
            except:
                pass
            self.input_window = None
    
    def _show_input_dialog(self):
        """Mostrar ventana de entrada de comandos"""
        if not self.is_active:
            return
        
        if self.input_window is None or not self.input_window.winfo_exists():
            self._create_input_window()
        else:
            self.input_window.lift()
            self.input_window.focus_force()
    
    def _create_input_window(self):
        """Crear la ventana de entrada de texto con controles de voz"""
        # Si no hay parent_window, crear una temporal
        if self.parent_window is None:
            self.parent_window = tk.Tk()
            self.parent_window.withdraw()
        
        self.input_window = tk.Toplevel(self.parent_window)
        self.input_window.title("🤖 Charlie - Modo Texto")
        self.input_window.geometry("600x600")
        self.input_window.attributes('-topmost', True)
        self.input_window.configure(bg='#f0f2f5')
        
        # Configurar cierre
        self.input_window.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Frame principal
        main_frame = tk.Frame(self.input_window, padx=10, pady=10, bg='#f0f2f5')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = tk.Label(main_frame, text="🤖 Agente Charlie - Modo Texto",
                               font=("Arial", 14, "bold"), bg='#f0f2f5')
        title_label.pack(pady=(0, 10))
        
        # Instrucciones
        instructions = tk.Label(main_frame, 
                                text="Escribe tus comandos y Charlie los ejecutará.\n"
                                     "Ejemplos: 'dime la hora', 'abrir navegador', 'escribir hola'\n"
                                     "Presiona Enter o haz clic en Enviar.",
                                font=("Arial", 9), justify=tk.LEFT, fg="gray", bg='#f0f2f5')
        instructions.pack(pady=(0, 10))
        
        # ===== CONTROLES DE VOZ (CON BOTÓN VISIBLE) =====
        voice_frame = tk.LabelFrame(main_frame, text="🔊 Voz de Charlie (eSpeak)",
                                    bg='#f0f2f5', fg='#6F4E37', font=("Arial", 10, "bold"))
        voice_frame.pack(fill=tk.X, pady=(0, 10), padx=5)
        
        voice_controls = tk.Frame(voice_frame, bg='#f0f2f5')
        voice_controls.pack(padx=10, pady=8)
        
        # Botón de activar/desactivar voz (CHECKBUTTON VISIBLE)
        self.voice_var = tk.BooleanVar(value=True)
        voice_check = tk.Checkbutton(voice_controls, 
                                     text="🔊 Activar voz",
                                     variable=self.voice_var,
                                     command=self._toggle_voice,
                                     font=("Arial", 10),
                                     bg='#f0f2f5',
                                     fg='#2c3e50',
                                     selectcolor='#f0f2f5')
        voice_check.pack(side=tk.LEFT, padx=5)
        
        # Control de velocidad
        tk.Label(voice_controls, text="Velocidad:", bg='#f0f2f5', font=("Arial", 9)).pack(side=tk.LEFT, padx=(10, 5))
        self.rate_scale = tk.Scale(voice_controls, from_=80, to=400,
                                   orient=tk.HORIZONTAL, length=120,
                                   command=self._change_rate,
                                   bg='#f0f2f5')
        self.rate_scale.set(150)
        self.rate_scale.pack(side=tk.LEFT, padx=5)
        
        # Botón de probar voz
        test_btn = tk.Button(voice_controls, text="🔊 Probar",
                             command=self._test_voice,
                             bg='#6F4E37', fg='white', padx=10,
                             cursor='hand2')
        test_btn.pack(side=tk.LEFT, padx=10)
        
        # Indicador de estado de voz
        if self.voice_engine and self.voice_engine.is_available():
            status_text = "✅ Voz lista"
            status_color = "green"
        else:
            status_text = "❌ Voz no disponible"
            status_color = "red"
        
        self.voice_status = tk.Label(voice_controls, text=status_text, 
                                     fg=status_color, bg='#f0f2f5', font=("Arial", 8))
        self.voice_status.pack(side=tk.LEFT, padx=10)
        
        # ===== ÁREA DE HISTORIAL =====
        history_frame = tk.LabelFrame(main_frame, text="Historial de conversación",
                                      bg='#f0f2f5', font=("Arial", 10, "bold"))
        history_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10), padx=5)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, height=12,
                                                       wrap=tk.WORD, font=("Arial", 10),
                                                       bg='white', fg='#2c3e50')
        self.history_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.history_text.config(state=tk.DISABLED)
        
        # Mostrar mensaje de bienvenida
        self._add_to_history("🤖 Charlie: ¡Hola! Estoy listo para ayudarte. Escribe tu comando.")
        if self.voice_engine and self.voice_engine.is_available():
            self._add_to_history("🔊 Charlie va a HABLAR las respuestas usando eSpeak.")
        else:
            self._add_to_history("⚠️ La voz no está disponible. Solo recibirás respuestas escritas.")
        
        # ===== ÁREA DE ENTRADA =====
        input_frame = tk.Frame(main_frame, bg='#f0f2f5')
        input_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Label para entrada
        tk.Label(input_frame, text="✏️ Comando:", bg='#f0f2f5', font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        entry_container = tk.Frame(input_frame, bg='#f0f2f5')
        entry_container.pack(fill=tk.X, pady=(5, 0))
        
        self.input_entry = tk.Entry(entry_container, font=("Arial", 11), bg='white', fg='#2c3e50')
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_entry.bind("<Return>", self._on_submit)
        
        send_button = tk.Button(entry_container, text="📤 Enviar", 
                                command=self._on_submit,
                                bg="#4CAF50", fg="white", padx=15,
                                font=("Arial", 9, "bold"), cursor='hand2')
        send_button.pack(side=tk.RIGHT)
        
        # ===== BOTONES ADICIONALES =====
        buttons_frame = tk.Frame(main_frame, bg='#f0f2f5')
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        clear_button = tk.Button(buttons_frame, text="🗑️ Limpiar historial",
                                 command=self._clear_history, 
                                 bg="#FF9800", fg="white", padx=10,
                                 cursor='hand2')
        clear_button.pack(side=tk.LEFT, padx=5)
        
        close_button = tk.Button(buttons_frame, text="❌ Cerrar",
                                 command=self._on_close, 
                                 bg="#f44336", fg="white", padx=10,
                                 cursor='hand2')
        close_button.pack(side=tk.RIGHT, padx=5)
        
        # Forzar foco
        self.input_entry.focus_force()
    
    def _add_to_history(self, text):
        """Agregar mensaje al historial"""
        self.history_text.config(state=tk.NORMAL)
        self.history_text.insert(tk.END, text + "\n\n")
        self.history_text.see(tk.END)
        self.history_text.config(state=tk.DISABLED)
        self.history.append(text)
    
    def _on_submit(self, event=None):
        """Procesar comando enviado con voz"""
        command = self.input_entry.get().strip()
        if not command:
            return
        
        # Limpiar entrada
        self.input_entry.delete(0, tk.END)
        
        # Mostrar comando del usuario
        self._add_to_history(f"👤 Tú: {command}")
        
        # Ejecutar comando
        try:
            response = self.executor.execute(command)
            self._add_to_history(f"🤖 Charlie: {response}")
            
            # HABLAR la respuesta si la voz está activada
            self._speak_response(response)
            
        except Exception as e:
            self._add_to_history(f"❌ Error: {e}")
    
    def _speak_response(self, response):
        """Hacer que Charlie hable la respuesta"""
        if self.voice_engine and self.voice_engine.is_available() and self.voice_var.get():
            # Limpiar la respuesta para hacerla más natural al hablar
            text_to_speak = self._clean_for_speech(response)
            if text_to_speak:
                self.voice_engine.speak(text_to_speak)
    
    def _clean_for_speech(self, text):
        """Limpiar texto para hacerlo más natural al hablar"""
        import re
        # Reemplazar caracteres comunes
        text = text.replace('✅', 'correcto')
        text = text.replace('❌', 'error')
        text = text.replace('⚠️', 'advertencia')
        text = text.replace('*', '')
        text = text.replace(':', ',')
        text = text.replace('_', ' ')
        text = text.replace('📤', '')
        text = text.replace('🔊', '')
        
        # Eliminar múltiples espacios
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _toggle_voice(self):
        """Activar/desactivar voz"""
        if self.voice_engine and self.voice_engine.is_available():
            self.voice_engine.set_voice_enabled(self.voice_var.get())
            status = "activada" if self.voice_var.get() else "desactivada"
            self._add_to_history(f"🔊 Voz {status}")
            self.voice_status.config(text=f"✅ Voz {status}", fg="green" if self.voice_var.get() else "gray")
    
    def _change_rate(self, value):
        """Cambiar velocidad de habla"""
        if self.voice_engine:
            self.voice_engine.set_rate(int(value))
    
    def _test_voice(self):
        """Probar la voz"""
        if self.voice_engine and self.voice_engine.is_available() and self.voice_var.get():
            self.voice_engine.speak("Hola, soy Charlie. Tu asistente de voz usando eSpeak. ¿En qué puedo ayudarte?")
            self._add_to_history("🔊 Probando voz...")
        elif not self.voice_engine or not self.voice_engine.is_available():
            self._add_to_history("❌ Voz no disponible - eSpeak no encontrado")
            self.voice_status.config(text="❌ Voz no disponible", fg="red")
        else:
            self._add_to_history("⚠️ Voz desactivada - Actívala con el botón")
    
    def _clear_history(self):
        """Limpiar el historial"""
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        self.history_text.config(state=tk.DISABLED)
        self.history = []
        self._add_to_history("🤖 Charlie: Historial limpiado. ¿En qué puedo ayudarte?")
    
    def _on_close(self):
        """Cerrar la ventana"""
        self.stop()