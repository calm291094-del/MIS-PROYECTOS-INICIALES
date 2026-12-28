# AniaChatbotGUI.py - Interfaz WhatsApp-style con personalidad Ania (V11 Mejorada - Modo Mobile)
import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import os
import datetime
import json
import platform
import math
import re

class AniaChatbotGUI:
    def __init__(self, root, chatbot, config=None):
        self.root = root
        self.chatbot = chatbot
        self.config = config or type('', (), {
            'WINDOW_TITLE': 'Ania Chatbot π+ v11',
            'VERSION': '11.0'
        })()

        # Detectar plataforma y ambiente
        self.is_pydroid = any(env in os.environ for env in ['ANDROID_ROOT', 'TERMUX_VERSION'])
        self.is_mobile = self.is_pydroid or platform.system() == 'Linux'
        self.is_pc = not self.is_mobile  # Para Windows, macOS, etc.
        
        # Configurar ventana
        self.root.title(self.config.WINDOW_TITLE)
        width, height = (380, 700) if self.is_mobile else (420, 750)
        self.root.geometry(f"{width}x{height}")
        self.root.resizable(True, True)

        # Estado
        self.dark_mode = True
        self.menu_frame = None
        self.menu_open = False
        self.message_count = 0
        self.conversation_history = []

        # Estilos y widgets
        self.setup_styles()
        self.create_widgets()
        self.add_message("Ania", "¡Hola! Soy Ania, tu asistente con personalidad de anime, café y corazón digital. Escribe /ayuda para ver comandos.", False)
        self.user_input.focus_set()

    def setup_styles(self):
        if self.dark_mode:
            self.bg = "#121212"
            self.chat_bg = "#1e1e1e"
            self.user_msg = "#0d47a1"
            self.bot_msg = "#2d2d2d"
            self.text = "white"
            self.menu_bg = "#252525"
            self.accent = "#1976d2"
            self.input_bg = "#2d2d2d"
            self.status_bg = "#121212"
        else:
            self.bg = "#f0f0f0"
            self.chat_bg = "white"
            self.user_msg = "#0084ff"
            self.bot_msg = "#e3e3e3"
            self.text = "black"
            self.menu_bg = "white"
            self.accent = "#0084ff"
            self.input_bg = "white"
            self.status_bg = "#f0f0f0"

        self.root.configure(bg=self.bg)

    def create_widgets(self):
        # Barra superior
        top_bar = tk.Frame(self.root, bg=self.accent, height=50)
        top_bar.pack(fill=tk.X)
        top_bar.pack_propagate(False)

        # Menú hamburguesa
        self.menu_btn = tk.Button(
            top_bar, text="☰", font=("Arial", 16), bg=self.accent, fg="white",
            relief="flat", command=self.toggle_menu
        )
        self.menu_btn.pack(side=tk.LEFT, padx=10)

        # Título CENTRADO
        title_frame = tk.Frame(top_bar, bg=self.accent)
        title_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        # Espacio flexible izquierdo
        tk.Frame(title_frame, bg=self.accent).pack(side=tk.LEFT, expand=True)
        
        # Título centrado
        title = tk.Label(
            title_frame, 
            text="Ania π+", 
            font=("Arial", 14, "bold"), 
            bg=self.accent, 
            fg="white"
        )
        title.pack(side=tk.LEFT)
        
        # Espacio flexible derecho
        tk.Frame(title_frame, bg=self.accent).pack(side=tk.LEFT, expand=True)

        # Indicador ML (solo si está en PC o con emojis compatibles)
        if hasattr(self.chatbot, 'ml_enabled') and self.chatbot.ml_enabled:
            if self.is_pc:
                ml_text = "🧠"
            else:
                ml_text = "[ML]"
            ml_label = tk.Label(
                top_bar, 
                text=ml_text, 
                bg=self.accent, 
                fg="#00ff00", 
                font=("Arial", 14)
            )
            ml_label.pack(side=tk.RIGHT, padx=10)

        # Área de chat
        chat_frame = tk.Frame(self.root, bg=self.chat_bg)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.chat_text = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, font=("Segoe UI", 10),
            bg=self.chat_bg, fg=self.text, state='disabled',
            padx=10, pady=10
        )
        self.chat_text.pack(fill=tk.BOTH, expand=True)

        # Entrada
        input_frame = tk.Frame(self.root, bg=self.status_bg, height=60)
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        input_frame.pack_propagate(False)

        self.user_input = tk.Entry(
            input_frame, 
            font=("Segoe UI", 11), 
            bg=self.input_bg, 
            fg=self.text, 
            insertbackground=self.text
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.user_input.bind("<Return>", lambda e: self.send_message())

        # Botón de enviar con texto según plataforma
        send_text = "➤" if self.is_pc else "Enviar"
        send_btn = tk.Button(
            input_frame, 
            text=send_text, 
            font=("Arial", 14 if self.is_pc else 11), 
            bg=self.accent, 
            fg="white", 
            width=3 if self.is_pc else 6, 
            command=self.send_message
        )
        send_btn.pack(side=tk.RIGHT)

        # Barra inferior
        status = tk.Frame(self.root, bg=self.status_bg, height=25)
        status.pack(fill=tk.X)
        self.counter = tk.Label(
            status, 
            text="Msgs: 0", 
            font=("Arial", 8), 
            bg=self.status_bg, 
            fg=self.text
        )
        self.counter.pack(side=tk.LEFT, padx=5)
        self.time_label = tk.Label(
            status, 
            text="", 
            font=("Arial", 8), 
            bg=self.status_bg, 
            fg=self.text
        )
        self.time_label.pack(side=tk.RIGHT, padx=5)
        self.update_time()

        self.configure_tags()

    def configure_tags(self):
        self.chat_text.tag_config("user", background=self.user_msg, 
                                 foreground="white", lmargin1=50, rmargin=10, 
                                 spacing1=4, spacing3=4)
        self.chat_text.tag_config("bot", background=self.bot_msg, 
                                 foreground=self.text, lmargin1=10, rmargin=50, 
                                 spacing1=4, spacing3=4)
        self.chat_text.tag_config("highlight", foreground="#00ff88")
        self.chat_text.tag_config("timestamp", foreground="#888888", 
                                 font=("Arial", 8))

    def toggle_menu(self):
        if self.menu_open:
            self.close_menu()
            return
        
        self.menu_open = True
        self.menu_frame = tk.Frame(self.root, bg=self.menu_bg, width=220)
        self.menu_frame.place(x=0, y=50, relheight=1)
        self.menu_frame.lift()
        
        # Cerrar al tocar fuera - MEJORADO para pantalla táctil
        self.root.bind("<Button-1>", self.check_close_menu)
        self.menu_frame.bind("<Button-1>", self.stop_propagation)

        # Contenido del menú
        tk.Label(
            self.menu_frame, 
            text="AJUSTES", 
            font=("Arial", 10, "bold"), 
            bg=self.menu_bg, 
            fg=self.accent
        ).pack(pady=(10,5), padx=10, anchor="w")
        
        # Opciones del menú con iconos según plataforma
        menu_options = []
        
        if self.is_pc:
            # Emojis para PC
            menu_options = [
                ("📁 Cargar carpeta JSON", self.load_knowledge_folder),
                ("📊 Estadísticas", self.show_stats),
                ("💾 Guardar conversación", self.save_conversation),
                ("🌙 Modo oscuro", self.toggle_dark_mode),
                ("🔄 Reiniciar conocimiento", self.restart_kb),
                ("ℹ️ Acerca de", self.show_about),
                ("❌ Cerrar menú", self.close_menu_gui)
            ]
        else:
            # Texto simple para móvil
            menu_options = [
                ("Cargar carpeta JSON", self.load_knowledge_folder),
                ("Estadisticas", self.show_stats),
                ("Guardar conversacion", self.save_conversation),
                ("Modo oscuro", self.toggle_dark_mode),
                ("Reiniciar conocimiento", self.restart_kb),
                ("Acerca de", self.show_about),
                ("Cerrar menu", self.close_menu_gui)
            ]
        
        for label, cmd in menu_options:
            btn = tk.Button(
                self.menu_frame, 
                text=label, 
                font=("Arial", 10), 
                bg=self.menu_bg, 
                fg=self.text, 
                anchor="w", 
                relief="flat", 
                padx=10, 
                pady=6, 
                command=lambda c=cmd: self.menu_action(c)
            )
            btn.pack(fill=tk.X, padx=5, pady=2)
            
            # Para mejor experiencia táctil en móvil
            if self.is_mobile:
                btn.config(pady=8)

    def stop_propagation(self, event):
        """Detiene la propagación del evento para que no cierre el menú"""
        return "break"

    def check_close_menu(self, event):
        if self.menu_frame and self.menu_open:
            # Obtener coordenadas del menú
            menu_x = self.menu_frame.winfo_x()
            menu_y = self.menu_frame.winfo_y()
            menu_width = self.menu_frame.winfo_width()
            menu_height = self.menu_frame.winfo_height()
            
            # Verificar si el clic fue fuera del menú
            click_x = event.x
            click_y = event.y
            
            # Convertir a coordenadas relativas a la ventana principal
            click_x_abs = self.root.winfo_pointerx() - self.root.winfo_rootx()
            click_y_abs = self.root.winfo_pointery() - self.root.winfo_rooty()
            
            # Verificar si el clic está fuera del área del menú
            if (click_x_abs < menu_x or click_x_abs > menu_x + menu_width or 
                click_y_abs < menu_y or click_y_abs > menu_y + menu_height):
                self.close_menu()

    def close_menu(self):
        if self.menu_frame:
            self.menu_frame.destroy()
            self.menu_frame = None
            self.menu_open = False
            self.root.unbind("<Button-1>")

    def menu_action(self, func):
        self.close_menu()
        func()

    def close_menu_gui(self):
        self.close_menu()

    def send_message(self):
        msg = self.user_input.get().strip()
        if not msg: 
            return
        
        self.add_message("Tú", msg, True)
        self.user_input.delete(0, tk.END)

        if msg.startswith('/'):
            self.process_command(msg)
        else:
            try:
                response = self.chatbot.get_response(msg)
                self.add_message("Ania", response, False)
            except Exception as e:
                self.add_message("Sistema", f"Error: {str(e)}", False)

    def add_message(self, sender, text, is_user):
        self.chat_text.config(state='normal')
        tag = "user" if is_user else "bot"
        
        # Limpiar emojis problemáticos en móvil
        if self.is_mobile and not self.is_pc:
            # Reemplazar emojis específicos que se ven mal en Pydroid
            text = text.replace('✨', '*')
            text = text.replace('☕', '[cafe]')
            text = text.replace('🧠', '[cerebro]')
            text = text.replace('🤖', '[robot]')
            text = text.replace('💻', '[compu]')
            text = text.replace('📱', '[movil]')
            text = text.replace('🌙', '[luna]')
            text = text.replace('☀️', '[sol]')
            text = text.replace('⭐', '[estrella]')
            text = text.replace('🌟', '[brillo]')
            text = text.replace('💫', '[destello]')
            text = text.replace('💖', '[corazon]')
            text = text.replace('🎮', '[juego]')
            text = text.replace('🎨', '[arte]')
            text = text.replace('🎵', '[musica]')
            text = text.replace('📚', '[libros]')
            text = text.replace('🔍', '[buscar]')
            text = text.replace('✅', '[OK]')
            text = text.replace('⚠️', '[alerta]')
            text = text.replace('❌', '[X]')
            text = text.replace('⏰', '[reloj]')
            text = text.replace('📅', '[calendario]')
            text = text.replace('📋', '[lista]')
            text = text.replace('🎉', '[fiesta]')
            text = text.replace('🛠️', '[herramientas]')
            text = text.replace('🔄', '[recargar]')
            text = text.replace('🌡️', '[termometro]')
            text = text.replace('🧮', '[calculadora]')
            text = text.replace('🤔', '[pensar]')
            text = text.replace('😊', ':)')
            text = text.replace('👋', '[adios]')
            text = text.replace('💬', '[chat]')
        
        if not is_user and "[ML" in text:
            tag = "highlight"
        
        self.chat_text.insert(tk.END, f"{sender}: {text}\n", tag)
        self.chat_text.insert(tk.END, 
                             f"  [{datetime.datetime.now().strftime('%H:%M:%S')}]\n", 
                             "timestamp")
        self.chat_text.config(state='disabled')
        self.chat_text.see(tk.END)
        self.message_count += 1
        self.counter.config(text=f"Msgs: {self.message_count}")
        
        self.conversation_history.append({
            "sender": sender, 
            "text": text, 
            "time": datetime.datetime.now().isoformat()
        })

    def process_command(self, cmd):
        parts = cmd.split()
        cmd_base = parts[0].lower()
        
        commands = {
            '/ayuda': self.show_help,
            '/help': self.show_help,
            '/estadisticas': self.show_stats,
            '/stats': self.show_stats,
            '/guardar': self.save_conversation,
            '/cargar': self.load_knowledge_folder,
            '/cargarcarpeta': self.load_knowledge_folder,
            '/reiniciar': self.restart_kb,
            '/info': self.show_about,
            '/acerca': self.show_about,
            '/conocimientos': self.show_knowledge_info,
            '/calcula': lambda: self.calculate_expression(' '.join(parts[1:])) if len(parts) > 1 else self.add_message("Sistema", "Uso: /calcula [expresion]", False),
            '/respuesta': lambda: self.get_response_by_tag(parts[1] if len(parts) > 1 else None),
            '/tag': lambda: self.predict_tag(' '.join(parts[1:])) if len(parts) > 1 else self.add_message("Sistema", "Uso: /tag [texto]", False),
            '/preguntas': lambda: self.show_questions_by_tag(parts[1] if len(parts) > 1 else None),
            '/limpiar': self.clear_chat,
            '/hora': self.show_time,
            '/fecha': self.show_date,
            '/version': self.show_version,
            '/temperatura': lambda: self.convert_temperature(' '.join(parts[1:])) if len(parts) > 1 else self.add_message("Sistema", "Uso: /temperatura [valor][C/F] ej: /temperatura 25C", False),
            '/pi': lambda: self.add_message("Ania", f"π ≈ {math.pi:.10f}...", False),
            '/emoji': lambda: self.add_message("Ania", self.get_emoji_list(), False),
            '/comandos': self.show_all_commands,
            '/random': self.random_fact,
            '/modo': self.toggle_dark_mode,
            '/exportar': self.export_conversation,
            '/mode': self.toggle_work_mode,  # NUEVO COMANDO
            '/modotrabajo': self.toggle_work_mode,  # NUEVO COMANDO
            '/config': self.show_config,  # NUEVO COMANDO
            '/debug': self.toggle_debug,  # NUEVO COMANDO
            '/historial': self.show_history_stats,  # NUEVO COMANDO
            '/clear': self.clear_chat,
            '/cls': self.clear_chat,
        }
        
        if cmd_base in commands:
            try:
                commands[cmd_base]()
            except Exception as e:
                self.add_message("Sistema", f"Error ejecutando comando: {str(e)}", False)
        else:
            self.add_message("Sistema", f"Comando '{cmd_base}' no reconocido. Escribe /ayuda para ver comandos.", False)

    def get_emoji_list(self):
        """Devuelve lista de emojis según plataforma"""
        if self.is_pc:
            return "✨ Emojis disponibles: ☕ 🤖 🧠 💻 📱 🌙 ☀️ ⭐ 🌟 💫 💖 🎮 🎨 🎵 📚 🔍 ✅ ⚠️ ❌"
        else:
            return "Emojis disponibles: :) :( ;) :D [cafe] [robot] [corazon] [musica] [libros]"

    def show_help(self):
        if self.is_pc:
            help_text = """
📚 COMANDOS DISPONIBLES:

📊 INFORMACIÓN:
/ayuda, /help - Muestra esta ayuda
/info, /acerca - Información del chatbot
/version - Versión actual
/comandos - Lista todos los comandos
/config - Configuración actual
/historial - Estadísticas de historial

💬 CHAT Y CONOCIMIENTO:
/conocimientos - Muestra estadísticas de conocimiento
/preguntas [tag] - Muestra preguntas de un tag específico
/tag [texto] - Predice el tag de un texto (ML)
/respuesta [tag] - Obtiene respuesta de un tag

🔧 UTILIDADES:
/calcula [expresión] - Calcula expresión matemática
/temperatura [valor] - Convierte temperaturas (ej: 25C, 77F)
/pi - Muestra valor de π
/hora - Muestra hora actual
/fecha - Muestra fecha actual
/random - Dato aleatorio interesante
/emoji - Muestra emojis disponibles

⚙️ CONFIGURACIÓN:
/mode, /modotrabajo - Alterna modo trabajo/chat
/cargar - Carga nueva carpeta JSON
/reiniciar - Reinicia conocimiento base
/guardar - Guarda conversación actual
/exportar - Exporta conversación en JSON
/limpiar, /clear, /cls - Limpia el chat
/modo - Alterna modo oscuro/claro
/debug - Alterna modo depuración
"""
        else:
            help_text = """
COMANDOS DISPONIBLES:

INFORMACION:
/ayuda, /help - Muestra esta ayuda
/info, /acerca - Informacion del chatbot
/version - Version actual
/comandos - Lista todos los comandos
/config - Configuracion actual
/historial - Estadisticas de historial

CHAT Y CONOCIMIENTO:
/conocimientos - Estadisticas de conocimiento
/preguntas [tag] - Preguntas de un tag
/tag [texto] - Predice el tag (ML)
/respuesta [tag] - Respuesta de un tag

UTILIDADES:
/calcula [expresion] - Calcula expresion matematica
/temperatura [valor] - Convierte temperaturas
/pi - Muestra valor de pi
/hora - Muestra hora actual
/fecha - Muestra fecha actual
/random - Dato aleatorio interesante
/emoji - Muestra emojis disponibles

CONFIGURACION:
/mode, /modotrabajo - Alterna modo trabajo/chat
/cargar - Carga nueva carpeta JSON
/reiniciar - Reinicia conocimiento base
/guardar - Guarda conversacion actual
/exportar - Exporta conversacion en JSON
/limpiar, /clear, /cls - Limpia el chat
/modo - Alterna modo oscuro/claro
/debug - Alterna modo depuracion
"""
        self.add_message("Sistema", help_text, False)

    def show_all_commands(self):
        commands_list = [
            "/ayuda", "/help", "/estadisticas", "/stats", "/guardar", "/cargar",
            "/reiniciar", "/info", "/acerca", "/conocimientos", "/calcula",
            "/respuesta", "/tag", "/preguntas", "/limpiar", "/hora", "/fecha",
            "/version", "/temperatura", "/pi", "/emoji", "/comandos", "/random",
            "/modo", "/exportar", "/mode", "/modotrabajo", "/config", "/debug",
            "/historial", "/clear", "/cls"
        ]
        self.add_message("Sistema", f"Comandos disponibles: {', '.join(commands_list)}", False)

    # NUEVO: Modo trabajo
    def toggle_work_mode(self):
        """Alterna entre modo trabajo y modo chat normal"""
        if not hasattr(self, 'work_mode'):
            self.work_mode = False
        
        self.work_mode = not self.work_mode
        
        if self.work_mode:
            # Configurar para modo trabajo
            self.add_message("Sistema", "🛠️ Modo trabajo activado. Respuestas más concisas y técnicas.", False)
            # Cambiar colores para modo trabajo
            if self.dark_mode:
                self.user_msg = "#1565c0"  # Azul más profesional
                self.bot_msg = "#424242"   # Gris más oscuro
            else:
                self.user_msg = "#005cb2"
                self.bot_msg = "#f5f5f5"
            self.configure_tags()
        else:
            # Volver a modo normal
            self.setup_styles()
            self.configure_tags()
            self.add_message("Sistema", "💬 Modo chat normal activado.", False)

    # NUEVO: Mostrar configuración
    def show_config(self):
        config_info = f"""
Configuracion actual:
• Plataforma: {'PC' if self.is_pc else 'Mobile'}
• Modo: {'Oscuro' if self.dark_mode else 'Claro'}
• Modo trabajo: {'Activado' if getattr(self, 'work_mode', False) else 'Desactivado'}
• ML activado: {'Si' if getattr(self.chatbot, 'ml_enabled', False) else 'No'}
• Mensajes: {self.message_count}
• Version: {self.config.VERSION}
"""
        self.add_message("Sistema", config_info, False)

    # NUEVO: Modo debug
    def toggle_debug(self):
        """Activa/desactiva modo depuración"""
        if not hasattr(self, 'debug_mode'):
            self.debug_mode = False
        
        self.debug_mode = not self.debug_mode
        
        if self.debug_mode:
            self.add_message("DEBUG", "Modo depuracion activado. Mostrando detalles tecnicos.", False)
            # Aquí podrías activar logging detallado
        else:
            self.add_message("DEBUG", "Modo depuracion desactivado.", False)

    # NUEVO: Estadísticas de historial
    def show_history_stats(self):
        if not self.conversation_history:
            self.add_message("Sistema", "No hay historial de conversacion.", False)
            return
        
        user_msgs = sum(1 for msg in self.conversation_history if msg["sender"] == "Tú")
        ania_msgs = sum(1 for msg in self.conversation_history if msg["sender"] == "Ania")
        system_msgs = sum(1 for msg in self.conversation_history if msg["sender"] == "Sistema")
        
        if self.conversation_history:
            first_msg = self.conversation_history[0]["time"]
            last_msg = self.conversation_history[-1]["time"]
            try:
                first_time = datetime.datetime.fromisoformat(first_msg)
                last_time = datetime.datetime.fromisoformat(last_msg)
                duration = last_time - first_time
                duration_str = str(duration).split('.')[0]  # Remover microsegundos
            except:
                duration_str = "Desconocida"
        else:
            duration_str = "0:00:00"
        
        stats = f"""
Estadisticas de historial:
• Total mensajes: {len(self.conversation_history)}
• Tuyos: {user_msgs}
• Ania: {ania_msgs}
• Sistema: {system_msgs}
• Duracion sesion: {duration_str}
• Tamaño aprox: {len(json.dumps(self.conversation_history)) / 1024:.1f} KB
"""
        self.add_message("Sistema", stats, False)

    def show_stats(self):
        try:
            stats = self.chatbot.get_knowledge_stats()
            if self.is_pc:
                msg = (
                    f"📊 ESTADÍSTICAS DETALLADAS\n"
                    f"• Mensajes en chat: {self.message_count}\n"
                    f"• Patrones cargados: {stats.get('total_patterns', 0)}\n"
                    f"• Respuestas disponibles: {stats.get('total_responses', 0)}\n"
                    f"• Tags únicos: {stats.get('unique_tags', 0)}\n"
                    f"• ML activado: {'✅ Sí' if getattr(self.chatbot, 'ml_enabled', False) else '❌ No'}\n"
                    f"• Historial: {len(self.conversation_history)} registros"
                )
            else:
                msg = (
                    f"ESTADISTICAS DETALLADAS\n"
                    f"• Mensajes en chat: {self.message_count}\n"
                    f"• Patrones cargados: {stats.get('total_patterns', 0)}\n"
                    f"• Respuestas disponibles: {stats.get('total_responses', 0)}\n"
                    f"• Tags unicos: {stats.get('unique_tags', 0)}\n"
                    f"• ML activado: {'[OK] Si' if getattr(self.chatbot, 'ml_enabled', False) else '[X] No'}\n"
                    f"• Historial: {len(self.conversation_history)} registros"
                )
            self.add_message("Sistema", msg, False)
        except Exception as e:
            self.add_message("Sistema", f"Error al obtener estadísticas: {e}", False)

    def show_knowledge_info(self):
        try:
            stats = self.chatbot.get_knowledge_stats()
            tags = stats.get('tags', [])
            
            if tags:
                tags_info = "\n".join([f"  • {tag}: {stats['tags'][tag]} patrones" 
                                     for tag in list(tags.keys())[:10]])
                if len(tags) > 10:
                    tags_info += f"\n  ... y {len(tags) - 10} tags más"
            else:
                tags_info = "  (sin tags cargados)"
            
            if self.is_pc:
                msg = (
                    f"📚 CONOCIMIENTO ACTUAL\n"
                    f"Patrones totales: {stats.get('total_patterns', 0)}\n"
                    f"Respuestas totales: {stats.get('total_responses', 0)}\n"
                    f"Tags disponibles ({len(tags)}):\n{tags_info}"
                )
            else:
                msg = (
                    f"CONOCIMIENTO ACTUAL\n"
                    f"Patrones totales: {stats.get('total_patterns', 0)}\n"
                    f"Respuestas totales: {stats.get('total_responses', 0)}\n"
                    f"Tags disponibles ({len(tags)}):\n{tags_info}"
                )
            self.add_message("Sistema", msg, False)
        except Exception as e:
            self.add_message("Sistema", f"Error: {e}", False)

    def calculate_expression(self, expression):
        try:
            # Seguridad: solo permitir operaciones matemáticas básicas
            safe_dict = {
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'pow': pow, 'sqrt': math.sqrt,
                'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                'pi': math.pi, 'e': math.e
            }
            
            # Remover caracteres peligrosos
            expression = re.sub(r'[^0-9+\-*/().\s]', '', expression)
            
            result = eval(expression, {"__builtins__": None}, safe_dict)
            if self.is_pc:
                self.add_message("Calculadora", f"🧮 {expression} = {result}", False)
            else:
                self.add_message("Calculadora", f"[calculadora] {expression} = {result}", False)
        except Exception as e:
            self.add_message("Calculadora", f"Error: {str(e)}", False)

    def get_response_by_tag(self, tag):
        if not tag:
            self.add_message("Sistema", "Uso: /respuesta [tag]", False)
            return
            
        try:
            # Intentar obtener respuesta del chatbot
            response = self.chatbot.get_response(f"/tag {tag}")
            self.add_message("Ania", f"[Tag: {tag}] {response}", False)
        except Exception as e:
            self.add_message("Sistema", f"Tag '{tag}' no encontrado. Error: {e}", False)

    def predict_tag(self, text):
        if hasattr(self.chatbot, 'ml_enabled') and self.chatbot.ml_enabled:
            try:
                # Simular predicción
                self.add_message("ML", f"Analizando: '{text}'", False)
                self.add_message("ML", "Prediccion simulada (implementa tu logica ML aqui)", False)
            except Exception as e:
                self.add_message("ML", f"Error en prediccion: {e}", False)
        else:
            self.add_message("ML", "ML no esta activado en esta sesion", False)

    def show_questions_by_tag(self, tag):
        if not tag:
            self.add_message("Sistema", "Uso: /preguntas [tag]", False)
            return
            
        try:
            # Aquí deberías tener acceso a los patrones del chatbot
            if hasattr(self.chatbot, 'knowledge_base'):
                kb = self.chatbot.knowledge_base
                if tag in kb:
                    patterns = kb[tag].get('patterns', [])
                    if patterns:
                        questions = "\n".join([f"  • {p}" for p in patterns[:10]])
                        msg = f"Preguntas para tag '{tag}':\n{questions}"
                        if len(patterns) > 10:
                            msg += f"\n  ... y {len(patterns)-10} mas"
                    else:
                        msg = f"Tag '{tag}' no tiene preguntas registradas"
                else:
                    msg = f"Tag '{tag}' no encontrado en la base de conocimiento"
            else:
                msg = "No se puede acceder a la base de conocimiento"
            
            self.add_message("Sistema", msg, False)
        except Exception as e:
            self.add_message("Sistema", f"Error: {e}", False)

    def clear_chat(self):
        self.chat_text.config(state='normal')
        self.chat_text.delete(1.0, tk.END)
        self.chat_text.config(state='disabled')
        self.message_count = 0
        self.counter.config(text="Msgs: 0")
        if self.is_pc:
            self.add_message("Sistema", "💥 Chat limpiado correctamente", False)
        else:
            self.add_message("Sistema", "[limpio] Chat limpiado correctamente", False)

    def show_time(self):
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        self.add_message("Sistema", f"Hora actual: {current_time}", False)

    def show_date(self):
        current_date = datetime.datetime.now().strftime("%A, %d de %B de %Y")
        self.add_message("Sistema", f"Fecha: {current_date}", False)

    def show_version(self):
        self.add_message("Sistema", f"Ania π+ v{self.config.VERSION} - Asistente con personalidad anime", False)

    def convert_temperature(self, temp_str):
        try:
            match = re.match(r'([-+]?\d*\.?\d+)\s*([CF])', temp_str, re.IGNORECASE)
            if match:
                value, unit = match.groups()
                value = float(value)
                unit = unit.upper()
                
                if unit == 'C':
                    fahrenheit = (value * 9/5) + 32
                    if self.is_pc:
                        self.add_message("Temperatura", f"🌡️ {value}°C = {fahrenheit:.1f}°F", False)
                    else:
                        self.add_message("Temperatura", f"[temp] {value}°C = {fahrenheit:.1f}°F", False)
                else:
                    celsius = (value - 32) * 5/9
                    if self.is_pc:
                        self.add_message("Temperatura", f"🌡️ {value}°F = {celsius:.1f}°C", False)
                    else:
                        self.add_message("Temperatura", f"[temp] {value}°F = {celsius:.1f}°C", False)
            else:
                self.add_message("Sistema", "Formato invalido. Usa: 25C o 77F", False)
        except Exception as e:
            self.add_message("Sistema", f"Error: {e}", False)

    def random_fact(self):
        facts = [
            "El cafe es la segunda bebida mas consumida en el mundo despues del agua.",
            "π (pi) tiene infinitos decimales sin patron repetitivo.",
            "El primer chatbot se creo en 1966 y se llamaba ELIZA.",
            "Los animes se originaron en Japon a principios del siglo XX.",
            "Python fue nombrado por Monty Python, no por la serpiente.",
            "Un dia en Venus dura mas que un ano en Venus.",
            "El corazon humano late aproximadamente 100,000 veces al dia.",
            "Los emojis fueron creados en Japon en 1999.",
            "La luz tarda 8 minutos en viajar del Sol a la Tierra.",
            "Hay mas formas de barajar un mazo de cartas que atomos en la Tierra."
        ]
        import random
        fact = random.choice(facts)
        if self.is_pc:
            self.add_message("Curiosidad", f"🧠 {fact}", False)
        else:
            self.add_message("Curiosidad", f"[dato] {fact}", False)

    def export_conversation(self):
        try:
            filename = f"ania_chat_export_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            export_data = {
                "metadata": {
                    "version": self.config.VERSION,
                    "export_date": datetime.datetime.now().isoformat(),
                    "total_messages": len(self.conversation_history),
                    "platform": "PC" if self.is_pc else "Mobile"
                },
                "conversation": self.conversation_history
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            if self.is_pc:
                self.add_message("Sistema", f"✅ Conversación exportada: {filename}", False)
            else:
                self.add_message("Sistema", f"[OK] Conversacion exportada: {filename}", False)
        except Exception as e:
            self.add_message("Sistema", f"Error al exportar: {e}", False)

    def save_conversation(self):
        try:
            filename = f"chat_ania_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                for msg in self.conversation_history:
                    f.write(f"[{msg['time']}] {msg['sender']}: {msg['text']}\n")
            if self.is_pc:
                self.add_message("Sistema", f"✅ Guardado: {filename}", False)
            else:
                self.add_message("Sistema", f"[OK] Guardado: {filename}", False)
        except Exception as e:
            self.add_message("Sistema", f"Error: {e}", False)

    def load_knowledge_folder(self):
        folder = filedialog.askdirectory()
        if not folder: 
            return
        
        self.add_message("Sistema", f"Cargando: {os.path.basename(folder)}", False)
        
        try:
            from JsonLoader import JsonLoader
            loader = JsonLoader()
            # Corregido: pasar el folder como argumento
            new_kb = loader.load_all_knowledge_optimized(folder_path=folder)
            self.chatbot.load_knowledge(new_kb)
            if self.is_pc:
                self.add_message("Sistema", f"✅ {len(new_kb)} tags añadidos.", False)
            else:
                self.add_message("Sistema", f"[OK] {len(new_kb)} tags añadidos.", False)
        except Exception as e:
            self.add_message("Sistema", f"Error al cargar: {e}", False)

    def restart_kb(self):
        try:
            from JsonLoader import JsonLoader
            loader = JsonLoader()
            kb = loader.load_all_knowledge_optimized()
            self.chatbot.load_knowledge(kb)
            if self.is_pc:
                self.add_message("Sistema", "🔄 Conocimiento reiniciado a base original.", False)
            else:
                self.add_message("Sistema", "[recargar] Conocimiento reiniciado a base original.", False)
        except Exception as e:
            self.add_message("Sistema", f"Error: {e}", False)

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.setup_styles()
        self.root.configure(bg=self.bg)
        self.chat_text.configure(bg=self.chat_bg, fg=self.text)
        self.user_input.configure(bg=self.input_bg, fg=self.text, 
                                 insertbackground=self.text)
        if self.is_pc:
            mode = "oscuro 🌙" if self.dark_mode else "claro ☀️"
        else:
            mode = "oscuro [luna]" if self.dark_mode else "claro [sol]"
        self.add_message("Sistema", f"Modo {mode} activado.", False)

    def show_about(self):
        if self.is_pc:
            about = (
                f"🤖 Ania Vπ+ {self.config.VERSION}\n"
                f"✨ Creada por Carlos Lorenzo Marros\n"
                f"☕ IA con personalidad: anime, café, π y corazón digital\n"
                f"🧠 Soporte ML + JSON + Reglas\n"
                f"📱 Multiplataforma: Android (Pydroid) + Windows + Linux\n"
                f"🎯 Comandos mejorados: /ayuda para ver todos\n"
                f"💖 Hecho con Python, Tkinter y mucho café"
            )
        else:
            about = (
                f"Ania Vπ+ {self.config.VERSION}\n"
                f"Creada por Carlos Lorenzo Marros\n"
                f"IA con personalidad: anime, cafe, pi y corazon digital\n"
                f"Soporte ML + JSON + Reglas\n"
                f"Multiplataforma: Android + Windows + Linux\n"
                f"Comandos mejorados: /ayuda para ver todos\n"
                f"Hecho con Python, Tkinter y mucho cafe"
            )
        self.add_message("Sistema", about, False)

    def update_time(self):
        self.time_label.config(text=datetime.datetime.now().strftime("%H:%M:%S"))
        self.root.after(1000, self.update_time)