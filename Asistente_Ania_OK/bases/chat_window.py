"""
bases/chat_window.py

Ventana de chat rediseñada - Estilo Lan Messenger + Telegram
VERSIÓN COMPLETA CON DISEÑO MODERNO
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import random
import traceback


class ChatWindow:
    """
    Ventana de chat con diseño moderno tipo Lan Messenger/Telegram
    
    CARACTERÍSTICAS:
    - Menú lateral deslizante (☰) con opciones
    - Burbujas de mensaje con colores distintos
    - Avatar animado en los mensajes
    - Indicador de escritura
    - Tema claro/oscuro adaptable
    - Efectos visuales suaves
    """

    # Paleta de colores moderna y alegre
    COLORS = {
        # Tema principal
        'bg_primary': '#f0f2f5',      # Fondo general (gris muy claro)
        'bg_secondary': '#ffffff',      # Fondo de elementos
        'bg_tertiary': '#e8eef3',       # Fondo alternativo
        'accent_primary': '#6F4E37',    # Café (color principal)
        'accent_secondary': '#FF6B6B',   # Rosa/Anime
        'accent_tertiary': '#4A90E2',    # Azul
        'text_primary': '#2c3e50',       # Texto principal
        'text_secondary': '#7f8c8d',      # Texto secundario
        'text_light': '#ffffff',          # Texto claro
        
        # Burbujas de chat
        'bubble_user': '#dcf8c6',         # Verde claro (como WhatsApp)
        'bubble_ania': '#ffffff',         # Blanco
        'bubble_system': '#f1f0f0',       # Gris claro
        
        # Estados
        'success': '#27ae60',
        'warning': '#e67e22',
        'error': '#e74c3c',
        'info': '#3498db',
        
        # Sombras
        'shadow': '#a9a9a9'
    }
    
    def __init__(self, parent, chat_system, level_system=None, diary_system=None, 
                 mission_system=None, agent_orchestrator=None):
        """
        Inicializar ventana de chat
        Args:
            parent: Ventana padre
            chat_system: Sistema de chat
            level_system: Sistema de niveles
            diary_system: Sistema de diario
            mission_system: Sistema de misiones
            agent_orchestrator: Orquestador de agentes (NUEVO)
        """
        self.parent = parent
        self.chat_system = chat_system
        self.level_system = level_system
        self.diary_system = diary_system
        self.mission_system = mission_system
        self.agent_orchestrator = agent_orchestrator  # NUEVO
    
        # Conectar el orquestador al chat system si existe
        if self.chat_system and self.agent_orchestrator:
            self.chat_system.agent_orchestrator = self.agent_orchestrator

        # Verificar chat system
        if not self.chat_system:
            raise ValueError("ChatSystem es requerido")

        # Estado de la interfaz
        self.sidebar_visible = False
        self.message_history = []
        self.typing_animation_active = False
        self.current_mood = "feliz"

        # Obtener estado de ánimo si está disponible
        if self.mission_system:
            try:
                mood_info = self.mission_system.get_mood_display_info()
                self.current_mood = mood_info.get('state', 'feliz')
            except:
                pass

        # Crear ventana
        self._create_window()

        # Mensaje de bienvenida
        self._show_welcome()

        print("✅ ChatWindow rediseñado inicializado")

    def _create_window(self):
        """Crear la ventana principal con diseño moderno"""
        
        # Configuración de la ventana
        self.window = tk.Toplevel(self.parent)
        self.window.title("💬 Ania Chat")
        self.window.geometry("900x600")
        self.window.configure(bg=self.COLORS['bg_primary'])
        self.window.attributes('-topmost', True)

        # Centrar en pantalla
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

        # Frame principal con dos paneles
        self.main_container = tk.Frame(self.window, bg=self.COLORS['bg_primary'])
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # ===== MENÚ LATERAL (inicialmente oculto) =====
        self._create_sidebar()

        # ===== ÁREA PRINCIPAL DE CHAT =====
        self.chat_container = tk.Frame(self.main_container, bg=self.COLORS['bg_primary'])
        self.chat_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Barra superior
        self._create_top_bar()

        # Área de mensajes
        self._create_message_area()

        # Área de entrada
        self._create_input_area()

        # Bindings
        self.window.bind('<Control-m>', lambda e: self.toggle_sidebar())
        self.window.bind('<Escape>', lambda e: self.hide_sidebar())
        self.window.protocol("WM_DELETE_WINDOW", self.close)

    def _create_sidebar(self):
        """Crear menú lateral estilo Telegram"""
        
        self.sidebar = tk.Frame(
            self.main_container,
            bg=self.COLORS['bg_secondary'],
            width=280,
            relief=tk.RAISED,
            borderwidth=1
        )

        # ===== PERFIL DE ANIA =====
        profile_frame = tk.Frame(self.sidebar, bg=self.COLORS['bg_secondary'])
        profile_frame.pack(fill=tk.X, padx=15, pady=20)

        # Avatar grande
        avatar_label = tk.Label(
            profile_frame,
            text="👩‍💻",
            font=("Arial", 40),
            bg=self.COLORS['bg_secondary']
        )
        avatar_label.pack()

        # Nombre
        tk.Label(
            profile_frame,
            text="Ania",
            font=("Arial", 16, "bold"),
            fg=self.COLORS['accent_primary'],
            bg=self.COLORS['bg_secondary']
        ).pack()

        # Estado de ánimo
        mood_frame = tk.Frame(profile_frame, bg=self.COLORS['bg_secondary'])
        mood_frame.pack(pady=5)

        mood_emoji = self._get_mood_emoji()
        tk.Label(
            mood_frame,
            text=f"{mood_emoji} {self.current_mood.capitalize()}",
            font=("Arial", 10),
            fg=self.COLORS['text_secondary'],
            bg=self.COLORS['bg_secondary']
        ).pack()

        # Separador
        separator = tk.Frame(self.sidebar, height=2, bg=self.COLORS['bg_tertiary'])
        separator.pack(fill=tk.X, padx=10, pady=10)

        # ===== OPCIONES DEL MENÚ =====
        options = [
            ("👤 Mi Perfil", self._show_profile, self.COLORS['accent_primary']),
            ("🎯 Misiones", self._show_missions, self.COLORS['accent_secondary']),
            ("📊 Estadísticas", self._show_stats, self.COLORS['accent_tertiary']),
            ("📋 Recordatorios", self._show_tasks, self.COLORS['success']),
            ("📖 Diario", self._show_diary, self.COLORS['warning']),
            ("🤖 Agentes", self._show_agents, self.COLORS['info']),
            ("⚙️ Configuración", self._show_settings, self.COLORS['text_secondary']),
        ]

        for text, command, color in options:
            btn_frame = tk.Frame(self.sidebar, bg=self.COLORS['bg_secondary'])
            btn_frame.pack(fill=tk.X, padx=10, pady=2)

            btn = tk.Button(
                btn_frame,
                text=text,
                font=("Arial", 11),
                fg=color,
                bg=self.COLORS['bg_secondary'],
                activebackground=self.COLORS['bg_tertiary'],
                activeforeground=color,
                bd=0,
                anchor=tk.W,
                cursor="hand2",
                command=command
            )
            btn.pack(fill=tk.X, padx=5, pady=5)

        # Separador
        tk.Frame(self.sidebar, height=2, bg=self.COLORS['bg_tertiary']).pack(fill=tk.X, padx=10, pady=10)

        # ===== BOTÓN DE CERRAR SESIÓN =====
        close_btn = tk.Button(
            self.sidebar,
            text="🚪 Cerrar Chat",
            font=("Arial", 11),
            fg=self.COLORS['error'],
            bg=self.COLORS['bg_secondary'],
            activebackground=self.COLORS['bg_tertiary'],
            bd=0,
            cursor="hand2",
            command=self.close
        )
        close_btn.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=20)

        # Versión
        tk.Label(
            self.sidebar,
            text="Ania v3.0 · Hecho con 💝",
            font=("Arial", 8),
            fg=self.COLORS['text_secondary'],
            bg=self.COLORS['bg_secondary']
        ).pack(side=tk.BOTTOM, pady=5)

    def _create_top_bar(self):
        """Crear barra superior con botón de menú"""
        
        top_bar = tk.Frame(
            self.chat_container,
            bg=self.COLORS['bg_secondary'],
            height=50
        )
        top_bar.pack(fill=tk.X)
        top_bar.pack_propagate(False)

        # Sombra inferior
        shadow = tk.Frame(top_bar, height=1, bg=self.COLORS['shadow'])
        shadow.pack(side=tk.BOTTOM, fill=tk.X)

        # Botón menú (☰)
        menu_btn = tk.Button(
            top_bar,
            text="☰",
            font=("Arial", 18),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['accent_primary'],
            bd=0,
            cursor="hand2",
            activebackground=self.COLORS['bg_tertiary'],
            command=self.toggle_sidebar
        )
        menu_btn.pack(side=tk.LEFT, padx=15)

        # Título del chat
        title_frame = tk.Frame(top_bar, bg=self.COLORS['bg_secondary'])
        title_frame.pack(side=tk.LEFT, padx=5)

        tk.Label(
            title_frame,
            text="Chat con Ania",
            font=("Arial", 12, "bold"),
            fg=self.COLORS['text_primary'],
            bg=self.COLORS['bg_secondary']
        ).pack(anchor=tk.W)

        # Estado de conexión
        status_label = tk.Label(
            title_frame,
            text="● En línea",
            font=("Arial", 8),
            fg=self.COLORS['success'],
            bg=self.COLORS['bg_secondary']
        )
        status_label.pack(anchor=tk.W)

        # Nivel del usuario (si existe)
        if self.level_system:
            try:
                stats = self.level_system.get_statistics()
                level = stats.get('level', 1)
                
                level_frame = tk.Frame(top_bar, bg=self.COLORS['bg_secondary'])
                level_frame.pack(side=tk.RIGHT, padx=15)

                tk.Label(
                    level_frame,
                    text=f"Nivel {level}",
                    font=("Arial", 10, "bold"),
                    fg=self.COLORS['accent_primary'],
                    bg=self.COLORS['bg_secondary']
                ).pack()
            except:
                pass

    def _create_message_area(self):
        """Crear área de mensajes con scroll"""
        
        # Frame contenedor
        message_container = tk.Frame(
            self.chat_container,
            bg=self.COLORS['bg_primary']
        )
        message_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Canvas con scroll
        self.message_canvas = tk.Canvas(
            message_container,
            bg=self.COLORS['bg_primary'],
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            message_container,
            orient="vertical",
            command=self.message_canvas.yview
        )

        # Frame para mensajes
        self.messages_frame = tk.Frame(self.message_canvas, bg=self.COLORS['bg_primary'])
        self.messages_frame.bind(
            "<Configure>",
            lambda e: self.message_canvas.configure(
                scrollregion=self.message_canvas.bbox("all")
            )
        )

        self.message_canvas.create_window(
            (0, 0),
            window=self.messages_frame,
            anchor="nw"
        )
        self.message_canvas.configure(yscrollcommand=scrollbar.set)

        # Configurar canvas
        def configure_canvas(event):
            self.message_canvas.itemconfig("all", width=event.width)

        self.message_canvas.bind('<Configure>', configure_canvas)

        # Empaquetar
        self.message_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Scroll con rueda
        def on_mousewheel(event):
            if self.message_canvas.winfo_exists():
                self.message_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self._mousewheel_binding = self.message_canvas.bind_all("<MouseWheel>", on_mousewheel)

    def _create_input_area(self):
        """Crear área de entrada de mensajes"""
        
        input_container = tk.Frame(
            self.chat_container,
            bg=self.COLORS['bg_primary']
        )
        input_container.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Frame para el input
        input_frame = tk.Frame(
            input_container,
            bg=self.COLORS['bg_secondary'],
            relief=tk.FLAT,
            bd=0
        )
        input_frame.pack(fill=tk.X)

        # Sombra superior
        shadow = tk.Frame(input_frame, height=1, bg=self.COLORS['shadow'])
        shadow.pack(side=tk.TOP, fill=tk.X)

        # Botón de emoji
        emoji_btn = tk.Button(
            input_frame,
            text="😊",
            font=("Arial", 14),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            bd=0,
            cursor="hand2",
            activebackground=self.COLORS['bg_tertiary'],
            command=self._insert_emoji
        )
        emoji_btn.pack(side=tk.LEFT, padx=5, pady=5)

        # Campo de texto
        self.message_entry = tk.Text(
            input_frame,
            height=2,
            font=("Arial", 10),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            insertbackground=self.COLORS['accent_primary'],
            wrap=tk.WORD,
            bd=0,
            padx=10,
            pady=8,
            relief=tk.FLAT
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Placeholder
        self._setup_placeholder()

        # Bindings
        self.message_entry.bind("<Return>", self._send_on_enter)
        self.message_entry.bind("<Shift-Return>", self._newline_on_enter)

        # Botón enviar
        self.send_btn = tk.Button(
            input_frame,
            text="📤 Enviar",
            font=("Arial", 10, "bold"),
            bg=self.COLORS['accent_primary'],
            fg=self.COLORS['text_light'],
            bd=0,
            cursor="hand2",
            activebackground=self.COLORS['accent_secondary'],
            command=self.send_message,
            padx=15,
            pady=5
        )
        self.send_btn.pack(side=tk.RIGHT, padx=5, pady=5)

    def _setup_placeholder(self):
        """Configurar placeholder"""
        self.placeholder = "Escribe tu mensaje aquí..."
        self.message_entry.insert("1.0", self.placeholder)
        self.message_entry.config(fg=self.COLORS['text_secondary'])

        def on_focus_in(event):
            if self.message_entry.get("1.0", "end-1c") == self.placeholder:
                self.message_entry.delete("1.0", "end")
                self.message_entry.config(fg=self.COLORS['text_primary'])

        def on_focus_out(event):
            if not self.message_entry.get("1.0", "end-1c").strip():
                self.message_entry.insert("1.0", self.placeholder)
                self.message_entry.config(fg=self.COLORS['text_secondary'])

        self.message_entry.bind("<FocusIn>", on_focus_in)
        self.message_entry.bind("<FocusOut>", on_focus_out)

    def _get_mood_emoji(self):
        """Obtener emoji según estado de ánimo"""
        emojis = {
            'feliz': '😊',
            'pensativa': '🤔',
            'energica': '⚡',
            'dormilona': '😴',
            'emocionada': '🎉',
            'tranquila': '😌',
            'nostalgica': '🥹'
        }
        return emojis.get(self.current_mood, '😊')

    def _show_welcome(self):
        """Mostrar mensaje de bienvenida personalizado"""
        
        # Mensaje según estado de ánimo
        if self.mission_system:
            welcome = self.mission_system.get_mood_message("greeting")
        else:
            welcome = "✨ ¡Hola! Soy Ania. ¿En qué puedo ayudarte hoy?"

        # Añadir información de nivel
        if self.level_system:
            try:
                stats = self.level_system.get_statistics()
                level = stats.get('level', 1)
                title = stats.get('title', 'Ania')
                welcome += f"\n\n📊 Nivel {level} - {title}"
            except:
                pass

        self.add_message(welcome, is_user=False)

    # ==================== MÉTODOS PRINCIPALES ====================

    def add_message(self, text, is_user=True):
        """
        Añadir mensaje a la conversación - DISEÑO DE BURBUJAS
        
        Args:
            text: Texto del mensaje
            is_user: True si es del usuario
        """
        try:
            # Frame del mensaje
            msg_frame = tk.Frame(
                self.messages_frame,
                bg=self.COLORS['bg_primary']
            )
            msg_frame.pack(fill=tk.X, pady=5, padx=10)

            # Determinar estilo
            if is_user:
                bg_color = self.COLORS['bubble_user']
                anchor = "e"
                avatar = "👤"
                justify = tk.LEFT
            else:
                bg_color = self.COLORS['bubble_ania']
                anchor = "w"
                avatar = f"👩‍💻{self._get_mood_emoji()}"
                justify = tk.LEFT

            # Frame para alinear
            align_frame = tk.Frame(msg_frame, bg=self.COLORS['bg_primary'])
            align_frame.pack(anchor=anchor, fill=tk.X)

            # Avatar
            avatar_label = tk.Label(
                align_frame,
                text=avatar,
                font=("Arial", 12),
                bg=self.COLORS['bg_primary']
            )
            if is_user:
                avatar_label.pack(side=tk.RIGHT, padx=(5, 0))
            else:
                avatar_label.pack(side=tk.LEFT, padx=(0, 5))

            # Burbuja
            bubble = tk.Frame(
                align_frame,
                bg=bg_color,
                padx=12,
                pady=8,
                relief=tk.FLAT
            )
            
            # Sombra de la burbuja (efecto visual)
            bubble.config(highlightbackground=self.COLORS['shadow'],
                         highlightthickness=1)
            
            if is_user:
                bubble.pack(side=tk.RIGHT)
            else:
                bubble.pack(side=tk.LEFT)

            # Texto
            msg_label = tk.Message(
                bubble,
                text=text,
                font=("Arial", 10),
                bg=bg_color,
                fg=self.COLORS['text_primary'],
                width=350,
                justify=justify
            )
            msg_label.pack()

            # Hora
            time_label = tk.Label(
                bubble,
                text=datetime.now().strftime("%H:%M"),
                font=("Arial", 7),
                bg=bg_color,
                fg=self.COLORS['text_secondary']
            )
            time_label.pack(anchor="e")

            # Scroll al final
            self.messages_frame.update_idletasks()
            self.message_canvas.yview_moveto(1.0)

            # Guardar en historial
            self.message_history.append({
                "text": text,
                "is_user": is_user,
                "time": datetime.now().strftime("%H:%M:%S")
            })

            # Verificar misiones de chat
            if not is_user and self.mission_system:
                # Incrementar contador de chat
                self.mission_system.check_mission_completion("chat", value=1)
                
                # Detectar temas
                topics = self._detect_topics(text)
                for topic in topics:
                    self.mission_system.check_mission_completion("topic", target=topic, value=1)

        except Exception as e:
            print(f"Error en add_message: {e}")
            traceback.print_exc()

    def _detect_topics(self, text):
        """Detectar temas en el texto"""
        topics = []
        text_lower = text.lower()
        
        topic_keywords = {
            "cafe": ["café", "cafe", "espresso", "taza", "barista"],
            "anime": ["anime", "manga", "isekai", "personaje"],
            "zombie": ["zombie", "apocalipsis", "supervivencia"]
        }
        
        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    topics.append(topic)
                    break
                    
        return topics

    def send_message(self):
        """Enviar mensaje o procesar comando"""
        try:
            message = self.message_entry.get("1.0", "end-1c").strip()

            if not message or message == self.placeholder:
                return

            # Limpiar entrada
            self.message_entry.delete("1.0", "end")

            # Verificar si es un comando (empieza con /)
            if message.startswith('/'):
                if self._procesar_comando(message):
                    return  # Era un comando, no procesar como mensaje normal

            # Mostrar mensaje del usuario
            self.add_message(message, is_user=True)

            # Obtener respuesta
            self._get_response(message)

        except Exception as e:
            print(f"Error en send_message: {e}")
            traceback.print_exc()

    def _get_response(self, message):
        """Obtener respuesta del chat system"""
        try:
            if not self.chat_system:
                self.add_message("❌ Sistema de chat no disponible", is_user=False)
                return

            # Obtener respuesta
            response = self.chat_system.buscar_respuesta(message)

            if response:
                self.add_message(response, is_user=False)
            else:
                self.add_message("... *piensa* No sé cómo responder a eso.", is_user=False)

        except Exception as e:
            print(f"Error en _get_response: {e}")
            traceback.print_exc()
            self.add_message(f"⚠️ Error: {str(e)[:50]}", is_user=False)

    def _insert_emoji(self):
        """Insertar emoji aleatorio"""
        emojis = ["😊", "😂", "🥹", "😍", "🤔", "😴", "🎉", "✨", "☕", "🎌", "🧟", "💝", "⚡", "🌟"]
        self.message_entry.insert(tk.INSERT, random.choice(emojis))

    def _send_on_enter(self, event):
        """Enviar con Enter"""
        self.send_message()
        return "break"

    def _newline_on_enter(self, event):
        """Nueva línea con Shift+Enter"""
        self.message_entry.insert(tk.INSERT, "\n")
        return "break"

    # ==================== CONTROL DEL MENÚ LATERAL ====================

    def toggle_sidebar(self):
        """Mostrar/ocultar menú lateral con animación"""
        if self.sidebar_visible:
            self.hide_sidebar()
        else:
            self.show_sidebar()

    def show_sidebar(self):
        """Mostrar menú lateral"""
        if not self.sidebar_visible:
            self.sidebar.pack(side=tk.LEFT, fill=tk.Y, before=self.chat_container)
            self.sidebar_visible = True

    def hide_sidebar(self):
        """Ocultar menú lateral"""
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            self.sidebar_visible = False

    # ==================== OPCIONES DEL MENÚ ====================

    def _show_profile(self):
        """Mostrar perfil"""
        self.hide_sidebar()
        if self.level_system:
            try:
                stats = self.level_system.get_statistics()
                profile = f"📊 **Mi Perfil**\n\n"
                profile += f"📈 Nivel: {stats.get('level', 1)}\n"
                profile += f"🏆 Título: {stats.get('title', 'Ania')}\n"
                profile += f"✨ XP: {stats.get('experience', 0):,}\n"
                profile += f"🔥 Racha: {stats.get('streak_days', 0)} días\n\n"
                
                # Especializaciones
                profile += "**Especializaciones:**\n"
                specs = stats.get('specializations', {})
                for cat, points in specs.items():
                    profile += f"• {cat.capitalize()}: {points} pts\n"
                
                self.add_message(profile, is_user=False)
            except Exception as e:
                self.add_message("📊 Error cargando perfil", is_user=False)

    def _show_missions(self):
        """Mostrar misiones"""
        self.hide_sidebar()
        if self.parent and hasattr(self.parent, 'show_missions_dialog'):
            self.parent.show_missions_dialog()
        elif self.mission_system:
            missions = self.mission_system.get_daily_missions()
            msg = "🎯 **Misiones Diarias**\n\n"
            for m in missions:
                progress = m.get('percentage', 0)
                bar = "█" * int(progress/10) + "░" * (10 - int(progress/10))
                msg += f"{m['name']}\n"
                msg += f"{m['description']}\n"
                msg += f"[{bar}] {progress}%\n\n"
            self.add_message(msg, is_user=False)

    def _show_stats(self):
        """Mostrar estadísticas"""
        self.hide_sidebar()
        stats = f"📊 **Estadísticas del Chat**\n\n"
        stats += f"💬 Mensajes totales: {len(self.message_history)}\n"
        user_msgs = len([m for m in self.message_history if m.get('is_user')])
        ania_msgs = len([m for m in self.message_history if not m.get('is_user')])
        stats += f"👤 Tú: {user_msgs}\n"
        stats += f"🤖 Ania: {ania_msgs}"
        self.add_message(stats, is_user=False)

    def _show_tasks(self):
        """Mostrar recordatorios"""
        self.hide_sidebar()
        if self.parent and hasattr(self.parent, 'show_tasks_dialog'):
            self.parent.show_tasks_dialog()
        else:
            self.add_message("📋 Recordatorios no disponibles", is_user=False)

    def _show_diary(self):
        """Mostrar diario"""
        self.hide_sidebar()
        if self.parent and hasattr(self.parent, 'show_diary_dialog'):
            self.parent.show_diary_dialog()
        else:
            self.add_message("📖 Diario no disponible", is_user=False)

    def _show_agents(self):
        """Mostrar visualizador de agentes con interruptores"""
        self.hide_sidebar()
    
        if hasattr(self, 'agent_orchestrator') and self.agent_orchestrator:
            # Verificar si ya existe el visualizador
            if not hasattr(self, 'agent_visualizer') or not self.agent_visualizer:
                # Importar aquí para evitar circular imports
                from bases.agent_visualizer import AgentVisualizer
                self.agent_visualizer = AgentVisualizer(self.window, self.agent_orchestrator)
        
            # Mostrar visualizador
            self.agent_visualizer.show()
        else:
            self.add_message("🤖 Orquestador de agentes no disponible", is_user=False)

    def _show_settings(self):
        """Mostrar configuración"""
        self.hide_sidebar()
        if self.parent and hasattr(self.parent, 'show_settings_dialog'):
            self.parent.show_settings_dialog()
        else:
            self.add_message("⚙️ Configuración no disponible", is_user=False)

    def _procesar_comando(self, mensaje):
        """Procesar comandos especiales"""
        if not mensaje.startswith('/'):
            return False
    
        comando = mensaje[1:].lower().strip()
    
        # ===== COMANDO /agentes =====
        if comando == "agentes" or comando.startswith("agentes "):
            self._show_agents()  # Ahora abre el visualizador con interruptores
            return True
    
        # ===== COMANDO /activar =====
        elif comando.startswith("activar "):
            nombre_agente = comando[8:].strip()
            if self.agent_orchestrator:
                if self.agent_orchestrator.enable_agent(nombre_agente):
                    self.add_message(f"✅ Agente '{nombre_agente}' activado", is_user=False)
                    # Actualizar visualizador si está abierto
                    if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
                        self.agent_visualizer.refresh()
                else:
                    self.add_message(f"❌ No se pudo activar '{nombre_agente}'", is_user=False)
            return True
    
        # ===== COMANDO /desactivar =====
        elif comando.startswith("desactivar "):
            nombre_agente = comando[11:].strip()
            if self.agent_orchestrator:
                if self.agent_orchestrator.disable_agent(nombre_agente):
                    self.add_message(f"⏸️ Agente '{nombre_agente}' desactivado", is_user=False)
                    if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
                        self.agent_visualizer.refresh()
                else:
                    self.add_message(f"❌ No se pudo desactivar '{nombre_agente}'", is_user=False)
            return True
    
        # ===== COMANDO /toggle =====
        elif comando.startswith("toggle "):
            nombre_agente = comando[7:].strip()
            if self.agent_orchestrator:
                nuevo_estado = self.agent_orchestrator.toggle_agent(nombre_agente)
                estado = "ACTIVADO" if nuevo_estado else "DESACTIVADO"
                self.add_message(f"🔄 Agente '{nombre_agente}' {estado}", is_user=False)
                if hasattr(self, 'agent_visualizer') and self.agent_visualizer:
                    self.agent_visualizer.refresh()
            return True
    
        # ===== COMANDO /ayuda =====
        elif comando == "ayuda" or comando == "help":
            self._mostrar_ayuda_comandos()
            return True
    
        return False

    def _mostrar_control_agentes(self, comando):
        """Mostrar interfaz de control de agentes"""
        if not self.agent_orchestrator:
            self.add_message("🤖 Orquestador de agentes no disponible", is_user=False)
            return
    
        # Verificar si pide activar/desactivar específico
        partes = comando.split()
        if len(partes) > 1:
            if partes[1] == "activos":
                # Mostrar solo activos
                enabled = self.agent_orchestrator.get_enabled_agents()
                msg = "✅ **AGENTES ACTIVOS**\n\n"
                for a in enabled:
                    msg += f"• {a['name']}\n"
                self.add_message(msg, is_user=False)
                return
            elif partes[1] == "inactivos":
                # Mostrar solo inactivos
                disabled = self.agent_orchestrator.get_disabled_agents()
                msg = "⏸️ **AGENTES INACTIVOS**\n\n"
                for a in disabled:
                    msg += f"• {a['name']}\n"
                self.add_message(msg, is_user=False)
                return
    
        # Mostrar todos los agentes con su estado
        status = self.agent_orchestrator.get_agent_status()
    
        msg = "🤖 **CONTROL DE AGENTES**\n\n"
        msg += "Usa: /activar NOMBRE, /desactivar NOMBRE, /toggle NOMBRE\n\n"
    
        for name, info in status.items():
            emoji = info["status_emoji"]
            confidence = info["confidence_percent"]
            msg += f"{emoji} **{name}**\n"
            msg += f"   • Confianza: {confidence}%\n"
            msg += f"   • Usos: {info['uses']}\n"
            msg += f"   • Tipo: {info['type']}\n\n"
    
        # Estadísticas
        stats = self.agent_orchestrator.get_statistics()
        msg += f"📊 **Estadísticas**\n"
        msg += f"   • Activos: {stats['agents_enabled']} / {stats['agents_registered']}\n"
        msg += f"   • Mensajes: {stats['total_messages']}\n"
    
        self.add_message(msg, is_user=False)

    def _mostrar_ayuda_comandos(self):
        """Mostrar ayuda de comandos"""
        ayuda = """
             📚 **COMANDOS DISPONIBLES**

            **Control de agentes (INTERFAZ GRÁFICA):**
            • `/agentes` - Abre ventana con interruptores para activar/desactivar

            **Control de agentes (TEXTO):**
            • `/activar NOMBRE` - Activar un agente específico
            • `/desactivar NOMBRE` - Desactivar un agente específico
            • `/toggle NOMBRE` - Cambiar estado de un agente
    
            **Agente Documentos:**
            • `lista documentos` - Ver documentos disponibles
            • `lee NOMBRE` - Leer un documento específico
            • `buscar TEXTO en documentos` - Buscar en documentos
            • `actualiza documentos` - Refrescar lista

            **Generales:**
            • `/ayuda` - Mostrar esta ayuda
            """
        self.add_message(ayuda, is_user=False)

    def close(self):
        if hasattr(self, '_mousewheel_binding'):
            self.message_canvas.unbind_all("<MouseWheel>")
        try:
            self.window.destroy()
        except:
            pass
