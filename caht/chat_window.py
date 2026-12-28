# chat_window.py
import tkinter as tk
from tkinter import ttk, scrolledtext, font, filedialog, messagebox
import time
from datetime import datetime
import os
import threading
from enhanced_ania import EnhancedAniaChat  # Importar la clase mejorada

class ChatWindow:
    def __init__(self, parent, chat_system, level_system=None, diary_system=None):
        self.parent = parent
        self.chat_system = chat_system
        self.level_system = level_system
        self.diary_system = diary_system
        
        # Variables para modelo GGUF
        self.gguf_model = None
        self.ania_assistant = None
        self.is_model_loaded = False
        self.is_loading_model = False
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("💬 Chat con Ania")
        self.window.geometry("550x650")  # Un poco más grande para el botón
        self.window.configure(bg='#2c3e50')
        
        # Hacer que aparezca en primer plano
        self.window.attributes('-topmost', True)
        self.window.focus_force()
        
        # Centrar ventana
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
        
        # Variables
        self.message_history = []
        
        # Crear interfaz
        self.create_widgets()
        
        # Mensaje inicial
        self.add_bot_message("¡Hola! 😊 Soy Ania, tu asistente. ¿En qué puedo ayudarte hoy? *sorbo de café*")
        
        # Registrar en diario si existe
        if self.diary_system and hasattr(self.diary_system, 'add_diary_entry'):
            self.diary_system.add_diary_entry(
                content="Chat iniciado con el usuario",
                category="interaction",
                mood="curious",
                tags=["chat_started", "interaction"]
            )
    
    def create_widgets(self):
        """Crear los widgets de la interfaz"""
        # Frame principal
        main_frame = tk.Frame(self.window, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título y barra superior
        self.create_title_bar(main_frame)
        
        # Barra de estado del modelo
        self.create_model_status_bar(main_frame)
        
        # Área de conversación
        self.create_conversation_area(main_frame)
        
        # Área de entrada
        self.create_input_area(main_frame)
    
    def create_title_bar(self, parent):
        """Crear barra de título con botones"""
        title_frame = tk.Frame(parent, bg='#2c3e50')
        title_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Título
        title_label = tk.Label(
            title_frame,
            text="💬 Chat con Ania",
            font=("Arial", 14, "bold"),
            fg="#ecf0f1",
            bg='#2c3e50'
        )
        title_label.pack(side=tk.LEFT)
        
        # Frame para botones de la derecha
        button_frame = tk.Frame(title_frame, bg='#2c3e50')
        button_frame.pack(side=tk.RIGHT)
        
        # Botón cargar modelo GGUF
        self.model_btn = tk.Button(
            button_frame,
            text="🤖 Cargar Modelo",
            font=("Arial", 9),
            bg="#9b59b6",
            fg="white",
            command=self.load_model_dialog,
            width=12,
            relief=tk.RAISED
        )
        self.model_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Botón cerrar
        close_btn = tk.Button(
            button_frame,
            text="✕",
            font=("Arial", 10, "bold"),
            bg="#e74c3c",
            fg="white",
            command=self.close_window,
            width=3
        )
        close_btn.pack(side=tk.RIGHT)
    
    def create_model_status_bar(self, parent):
        """Crear barra de estado del modelo"""
        self.model_status_frame = tk.Frame(parent, bg='#34495e', height=30)
        self.model_status_frame.pack(fill=tk.X, pady=(0, 10))
        self.model_status_frame.pack_propagate(False)
        
        # Estado del modelo
        self.model_status_label = tk.Label(
            self.model_status_frame,
            text="🤖 Modelo: No cargado | Modo: Chat básico",
            font=("Arial", 9),
            bg='#34495e',
            fg='#95a5a6'
        )
        self.model_status_label.pack(side=tk.LEFT, padx=10)
        
        # Indicador de carga
        self.model_loading_label = tk.Label(
            self.model_status_frame,
            text="",
            font=("Arial", 9),
            bg='#34495e',
            fg='#f39c12'
        )
        self.model_loading_label.pack(side=tk.RIGHT, padx=10)
    
    def create_conversation_area(self, parent):
        """Crear área para mostrar la conversación"""
        # Frame para la conversación
        conv_frame = tk.Frame(parent, bg='#34495e')
        conv_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Canvas con scrollbar para conversación
        self.canvas = tk.Canvas(conv_frame, bg='#34495e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(conv_frame, orient="vertical", command=self.canvas.yview)
        
        # Frame dentro del canvas para los mensajes
        self.messages_frame = tk.Frame(self.canvas, bg='#34495e')
        self.messages_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.messages_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Configurar el canvas para expandirse
        def configure_canvas(event):
            self.canvas.itemconfig(self.canvas_window, width=event.width)
        
        self.canvas.bind('<Configure>', configure_canvas)
        
        # Empaquetar
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configurar scroll con mouse wheel
        def on_mouse_wheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.canvas.bind_all("<MouseWheel>", on_mouse_wheel)
    
    def create_input_area(self, parent):
        """Crear área para escribir mensajes"""
        input_frame = tk.Frame(parent, bg='#2c3e50')
        input_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Entrada de texto
        self.message_entry = tk.Text(
            input_frame,
            height=3,
            font=("Arial", 10),
            bg='#ecf0f1',
            fg='#2c3e50',
            wrap=tk.WORD
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Configurar placeholder
        self.setup_placeholder()
        
        # Enlazar Enter para enviar (sin Shift)
        self.message_entry.bind("<Return>", self.send_on_enter)
        self.message_entry.bind("<Shift-Return>", self.newline_on_enter)
        
        # Frame para botones verticales
        btn_frame = tk.Frame(input_frame, bg='#2c3e50')
        btn_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botón enviar
        self.send_btn = tk.Button(
            btn_frame,
            text="Enviar",
            font=("Arial", 10, "bold"),
            bg="#27ae60",
            fg="white",
            command=self.send_message,
            width=8
        )
        self.send_btn.pack(side=tk.TOP, pady=(0, 5))
        
        # Botón para usar modelo si está cargado
        self.use_model_btn = tk.Button(
            btn_frame,
            text="Usar IA",
            font=("Arial", 9),
            bg="#3498db",
            fg="white",
            command=self.toggle_model_mode,
            width=8,
            state=tk.DISABLED
        )
        self.use_model_btn.pack(side=tk.TOP)
        
        # Info
        info_label = tk.Label(
            input_frame,
            text="Enter: Enviar | Shift+Enter: Nueva línea",
            font=("Arial", 8),
            fg="#95a5a6",
            bg='#2c3e50'
        )
        info_label.pack(side=tk.BOTTOM, fill=tk.X, pady=(2, 0))
    
    def setup_placeholder(self):
        """Configurar placeholder para la entrada de texto"""
        self.placeholder_text = "Escribe tu mensaje aquí..."
        self.message_entry.insert("1.0", self.placeholder_text)
        self.message_entry.config(fg='grey')
        
        def on_focus_in(event):
            if self.message_entry.get("1.0", "end-1c") == self.placeholder_text:
                self.message_entry.delete("1.0", "end")
                self.message_entry.config(fg='#2c3e50')
        
        def on_focus_out(event):
            if not self.message_entry.get("1.0", "end-1c").strip():
                self.message_entry.insert("1.0", self.placeholder_text)
                self.message_entry.config(fg='grey')
        
        self.message_entry.bind("<FocusIn>", on_focus_in)
        self.message_entry.bind("<FocusOut>", on_focus_out)
    
    def load_model_dialog(self):
        """Abrir diálogo para cargar modelo GGUF"""
        if self.is_loading_model:
            messagebox.showinfo("Cargando", "Ya se está cargando un modelo. Por favor espera.")
            return
        
        file_path = filedialog.askopenfilename(
            title="Seleccionar modelo GGUF",
            filetypes=[
                ("Modelos GGUF", "*.gguf"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            # Verificar extensión
            if not file_path.lower().endswith('.gguf'):
                if not messagebox.askyesno("Formato no GGUF", 
                                          "El archivo seleccionado no tiene extensión .gguf.\n"
                                          "¿Deseas intentar cargarlo de todos modos?"):
                    return
            
            # Verificar tamaño del archivo
            file_size = os.path.getsize(file_path)
            file_size_gb = file_size / (1024**3)
            
            if file_size_gb > 10:  # Más de 10 GB
                if not messagebox.askyesno("Archivo grande", 
                                          f"El archivo es muy grande ({file_size_gb:.1f} GB).\n"
                                          "La carga puede ser lenta y requerir mucha RAM.\n"
                                          "¿Continuar?"):
                    return
            
            # Cargar modelo en segundo plano
            self.load_model_background(file_path)
    
    def load_model_background(self, model_path):
        """Cargar modelo GGUF en segundo plano"""
        self.is_loading_model = True
        self.model_loading_label.config(text="⏳ Cargando modelo...")
        self.model_btn.config(state=tk.DISABLED, bg="#7f8c8d")
        
        def load_model_thread():
            try:
                # Mostrar mensaje de carga
                self.window.after(0, lambda: self.add_system_message(
                    f"⚙️ Cargando modelo GGUF: {os.path.basename(model_path)}\n"
                    f"📊 Tamaño: {os.path.getsize(model_path) / (1024**3):.2f} GB\n"
                    "⏳ Por favor espera, esto puede tomar unos minutos..."
                ))
                
                # Cargar modelo
                self.ania_assistant = EnhancedAniaChat(model_path)
                
                # Verificar si se cargó correctamente
                if self.ania_assistant.llm is not None:
                    self.gguf_model = model_path
                    self.is_model_loaded = True
                    
                    # Actualizar UI en hilo principal
                    self.window.after(0, self.on_model_loaded)
                else:
                    self.window.after(0, self.on_model_load_failed, 
                                     "El modelo no se pudo inicializar correctamente")
                    
            except Exception as e:
                error_msg = str(e)
                self.window.after(0, self.on_model_load_failed, error_msg)
        
        # Iniciar hilo de carga
        threading.Thread(target=load_model_thread, daemon=True).start()
    
    def on_model_loaded(self):
        """Cuando el modelo se carga exitosamente"""
        self.is_loading_model = False
        model_name = os.path.basename(self.gguf_model)
        
        # Actualizar interfaz
        self.model_status_label.config(
            text=f"🤖 Modelo: {model_name[:20]}... | Modo: Chat básico",
            fg='#27ae60'
        )
        self.model_loading_label.config(text="✅ Cargado")
        self.model_btn.config(state=tk.NORMAL, bg="#9b59b6", text="🔄 Cambiar Modelo")
        self.use_model_btn.config(state=tk.NORMAL, bg="#3498db")
        
        # Mostrar mensaje de éxito
        self.add_system_message(
            f"✅ Modelo cargado exitosamente: {model_name}\n"
            "🤖 Ahora puedes usar el botón 'Usar IA' para respuestas con el modelo.\n"
            "💡 Consejo: El modelo puede ser más lento pero más inteligente."
        )
        
        # Registrar en diario
        if self.diary_system and hasattr(self.diary_system, 'add_diary_entry'):
            self.diary_system.add_diary_entry(
                content=f"Modelo GGUF cargado: {model_name}",
                category="system",
                mood="excited",
                tags=["model_loaded", "ai", "gguf"]
            )
    
    def on_model_load_failed(self, error_msg):
        """Cuando falla la carga del modelo"""
        self.is_loading_model = False
        
        # Actualizar interfaz
        self.model_status_label.config(
            text="🤖 Modelo: Error al cargar | Modo: Chat básico",
            fg='#e74c3c'
        )
        self.model_loading_label.config(text="❌ Error")
        self.model_btn.config(state=tk.NORMAL, bg="#9b59b6")
        self.use_model_btn.config(state=tk.DISABLED, bg="#7f8c8d")
        
        # Mostrar mensaje de error
        self.add_system_message(
            f"❌ Error al cargar el modelo GGUF\n"
            f"Error: {error_msg[:100]}\n"
            "💡 Se continuará usando el chat básico."
        )
        
        messagebox.showerror("Error", f"No se pudo cargar el modelo:\n{error_msg}")
    
    def toggle_model_mode(self):
        """Alternar entre modo básico y modo IA"""
        if not self.is_model_loaded or self.ania_assistant is None:
            messagebox.showwarning("Modelo no cargado", 
                                 "Primero carga un modelo GGUF usando el botón 'Cargar Modelo'")
            return
        
        # Cambiar estado
        self.use_model_btn.config(
            text="Usar Básico" if self.use_model_btn.cget('text') == "Usar IA" else "Usar IA",
            bg="#e67e22" if self.use_model_btn.cget('text') == "Usar Básico" else "#3498db"
        )
        
        # Actualizar estado
        current_mode = "IA" if self.use_model_btn.cget('text') == "Usar Básico" else "Básico"
        self.model_status_label.config(
            text=f"🤖 Modelo: {os.path.basename(self.gguf_model)[:20]}... | Modo: {current_mode}"
        )
        
        # Mensaje informativo
        mode_msg = "IA (modelo GGUF)" if current_mode == "IA" else "básico (respuestas predefinidas)"
        self.add_system_message(f"🔄 Cambiando a modo {mode_msg}")
    
    def add_message(self, text, is_user=True, is_system=False):
        """Añadir un mensaje a la conversación"""
        message_frame = tk.Frame(self.messages_frame, bg='#34495e')
        message_frame.pack(fill=tk.X, pady=5, padx=5)
        
        if is_system:
            # Mensaje del sistema
            align = "center"
            bg_color = "#f39c12"  # Naranja para sistema
            text_color = "white"
            avatar_text = "⚙️"
            justify = tk.CENTER
            wraplength = 450
        elif is_user:
            # Mensaje del usuario
            align = "right"
            bg_color = "#3498db"  # Azul para usuario
            text_color = "white"
            avatar_text = "👤"
            justify = tk.LEFT
            wraplength = 300
        else:
            # Mensaje de Ania
            align = "left"
            bg_color = "#e74c3c"  # Rojo/rosa para Ania
            text_color = "white"
            avatar_text = "👩"
            justify = tk.LEFT
            wraplength = 300
        
        # Frame para contenido del mensaje
        content_frame = tk.Frame(message_frame, bg='#34495e')
        
        if align == "right":
            content_frame.pack(anchor="e")
            # Avatar usuario (derecha)
            avatar_label = tk.Label(
                message_frame,
                text=avatar_text,
                font=("Arial", 12),
                bg='#34495e',
                fg='white'
            )
            avatar_label.pack(side=tk.RIGHT, padx=(5, 0))
        elif align == "left":
            content_frame.pack(anchor="w")
            # Avatar Ania (izquierda)
            avatar_label = tk.Label(
                message_frame,
                text=avatar_text,
                font=("Arial", 12),
                bg='#34495e',
                fg='white'
            )
            avatar_label.pack(side=tk.LEFT, padx=(0, 5))
        else:  # center
            content_frame.pack(anchor="center")
        
        # Texto del mensaje
        message_text = tk.Label(
            content_frame,
            text=text,
            font=("Arial", 10),
            bg=bg_color,
            fg=text_color,
            wraplength=wraplength,
            justify=justify,
            padx=10,
            pady=5,
            relief=tk.RAISED,
            borderwidth=1
        )
        message_text.pack()
        
        # Hora del mensaje (solo para chat, no sistema)
        if not is_system:
            time_label = tk.Label(
                content_frame,
                text=datetime.now().strftime("%H:%M"),
                font=("Arial", 7),
                bg='#34495e',
                fg='#95a5a6'
            )
            time_label.pack(pady=(2, 0))
        
        # Guardar en historial
        self.message_history.append({
            "text": text,
            "is_user": is_user,
            "is_system": is_system,
            "time": datetime.now().strftime("%H:%M:%S")
        })
        
        # Scroll automático al final
        self.canvas.yview_moveto(1.0)
        
        # Actualizar canvas
        self.messages_frame.update_idletasks()
    
    def add_system_message(self, text):
        """Añadir mensaje del sistema"""
        self.add_message(text, is_user=False, is_system=True)
    
    def add_user_message(self, text):
        """Añadir mensaje del usuario"""
        self.add_message(text, is_user=True)
    
    def add_bot_message(self, text):
        """Añadir mensaje de Ania"""
        self.add_message(text, is_user=False)
    
    def send_message(self):
        """Enviar mensaje"""
        message = self.message_entry.get("1.0", "end-1c").strip()
        
        # Ignorar si es el placeholder o vacío
        if not message or message == self.placeholder_text:
            return
        
        # Limpiar entrada
        self.message_entry.delete("1.0", "end")
        
        # Mostrar mensaje del usuario
        self.add_user_message(message)
        
        # Determinar qué sistema usar
        use_ai_model = (self.use_model_btn.cget('text') == "Usar Básico" and 
                       self.is_model_loaded and 
                       self.ania_assistant is not None)
        
        if use_ai_model:
            # Usar modelo GGUF para respuesta
            self.generate_ai_response(message)
        else:
            # Usar chat básico
            response = self.chat_system.buscar_respuesta(message)
            self.window.after(500, lambda: self.add_bot_message(response))
        
        # Ganar XP si hay sistema de niveles
        if self.level_system and hasattr(self.level_system, 'add_experience'):
            leveled_up, new_level = self.level_system.add_experience(
                2,  # XP por mensaje
                "interaction",
                "Mensaje en chat"
            )
        
        # Registrar en diario si existe
        if self.diary_system and hasattr(self.diary_system, 'add_diary_entry'):
            mode = "IA" if use_ai_model else "básico"
            self.diary_system.add_diary_entry(
                content=f"Chat ({mode}): {message[:50]}...",
                category="chat",
                mood="conversational",
                tags=["chat_message", "interaction", "ai" if use_ai_model else "basic"]
            )
    
    def generate_ai_response(self, user_message):
        """Generar respuesta usando el modelo GGUF"""
        if not self.is_model_loaded or self.ania_assistant is None:
            self.add_bot_message("Lo siento, el modelo no está disponible. Usando chat básico.")
            response = self.chat_system.buscar_respuesta(user_message)
            self.window.after(500, lambda: self.add_bot_message(response))
            return
        
        # Mostrar indicador de que está procesando
        processing_msg = self.add_system_message("🤖 Ania está pensando...")
        
        # Deshabilitar botones mientras procesa
        self.send_btn.config(state=tk.DISABLED)
        self.use_model_btn.config(state=tk.DISABLED)
        
        def generate_in_thread():
            try:
                # Generar respuesta
                response = self.ania_assistant.generate_response(user_message)
                
                # Actualizar en hilo principal
                self.window.after(0, lambda: self.show_ai_response(response))
                
            except Exception as e:
                error_msg = f"Error en el modelo: {str(e)[:100]}"
                self.window.after(0, lambda: self.show_ai_error(error_msg))
        
        # Ejecutar en hilo separado
        threading.Thread(target=generate_in_thread, daemon=True).start()
    
    def show_ai_response(self, response):
        """Mostrar respuesta del modelo IA"""
        # Limpiar mensaje de procesamiento
        for widget in self.messages_frame.winfo_children()[-1:]:
            widget.destroy()
        
        # Mostrar respuesta
        self.add_bot_message(response)
        
        # Rehabilitar botones
        self.send_btn.config(state=tk.NORMAL)
        self.use_model_btn.config(state=tk.NORMAL)
    
    def show_ai_error(self, error_msg):
        """Mostrar error del modelo IA"""
        # Limpiar mensaje de procesamiento
        for widget in self.messages_frame.winfo_children()[-1:]:
            widget.destroy()
        
        # Mostrar error y usar chat básico
        self.add_system_message(f"❌ {error_msg}\n🔄 Cambiando a chat básico...")
        
        # Cambiar a modo básico
        self.use_model_btn.config(text="Usar IA", bg="#3498db")
        self.model_status_label.config(
            text=f"🤖 Modelo: {os.path.basename(self.gguf_model)[:20]}... | Modo: Básico (error)"
        )
        
        # Rehabilitar botones
        self.send_btn.config(state=tk.NORMAL)
        self.use_model_btn.config(state=tk.NORMAL)
        
        # Usar chat básico para esta respuesta
        response = self.chat_system.buscar_respuesta(self.message_history[-2]["text"])
        self.window.after(500, lambda: self.add_bot_message(response))
    
    def send_on_enter(self, event):
        """Enviar mensaje al presionar Enter"""
        self.send_message()
        return "break"  # Prevenir nueva línea
    
    def newline_on_enter(self, event):
        """Nueva línea al presionar Shift+Enter"""
        self.message_entry.insert(tk.INSERT, "\n")
        return "break"
    
    def close_window(self):
        """Cerrar ventana de chat"""
        # Liberar recursos del modelo si está cargado
        if self.ania_assistant and self.ania_assistant.llm:
            try:
                del self.ania_assistant.llm
            except:
                pass
        
        # Registrar fin de chat en diario
        if self.diary_system and hasattr(self.diary_system, 'add_diary_entry'):
            try:
                summary = self.chat_system.get_conversation_summary()
            except AttributeError as e:
                print(f"⚠️ Error obteniendo resumen de conversación: {e}")
                summary = "Resumen no disponible"
            
            self.diary_system.add_diary_entry(
                content=f"Chat finalizado. {summary}",
                category="chat",
                mood="satisfied",
                tags=["chat_ended", "interaction"]
            )
        
        self.window.destroy()