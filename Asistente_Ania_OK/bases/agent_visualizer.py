"""
agent_visualizer.py - Visualizador de agentes con interruptores estilo móvil
Muestra todos los agentes con toggles para activar/desactivar
"""

import tkinter as tk
from tkinter import ttk
import logging


class AgentVisualizer:
    """
    Ventana que muestra los agentes con interruptores estilo Android/iOS
    
    CARACTERÍSTICAS:
    - Interruptores deslizantes para activar/desactivar
    - Colores: verde (activo), gris (inactivo)
    - Tarjetas con icono, nombre, confianza
    - Botones para activar/desactivar todos
    """
    
    def __init__(self, parent, orchestrator):
        """
        Inicializar visualizador
        
        Args:
            parent: Ventana padre
            orchestrator: Orquestador de agentes
        """
        self.parent = parent
        self.orchestrator = orchestrator
        
        # Logger
        self.logger = logging.getLogger("AgentVisualizer")
        
        # Colores del tema
        self.colors = {
            'bg': '#f0f2f5',
            'card': '#ffffff',
            'accent': '#6F4E37',  # Café
            'success': '#27ae60',  # Verde
            'error': '#e74c3c',    # Rojo
            'warning': '#f39c12',  # Amarillo
            'text': '#2c3e50',
            'text_secondary': '#7f8c8d',
            'border': '#e0e0e0',
            'toggle_on': '#27ae60',  # Verde para activo
            'toggle_off': '#bdc3c7',  # Gris para inactivo
            'toggle_thumb': '#ffffff'  # Blanco para el círculo
        }
        
        # Crear ventana
        self.window = None
        self.is_visible = False
        self.toggle_vars = {}  # Variables para los toggles
        
    def show(self):
        """Mostrar la ventana del visualizador"""
        if self.window is None or not self.window.winfo_exists():
            self._create_window()
        else:
            self.window.deiconify()
            self.window.lift()
            self.window.focus_force()
        
        self.is_visible = True
        self.refresh()
        self.logger.info("👁️ Visualizador de agentes mostrado")
    
    def hide(self):
        """Ocultar la ventana"""
        if self.window and self.window.winfo_exists():
            self.window.withdraw()
        self.is_visible = False
        self.logger.info("👁️ Visualizador de agentes ocultado")
    
    def toggle(self):
        """Alternar visibilidad"""
        if self.is_visible:
            self.hide()
        else:
            self.show()
    
    def _create_window(self):
        """Crear la ventana principal"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("🤖 Control de Agentes")
        self.window.geometry("600x500")
        self.window.configure(bg=self.colors['bg'])
        self.window.attributes('-topmost', True)
        
        # Configurar cierre
        self.window.protocol("WM_DELETE_WINDOW", self.hide)
        self.window.bind('<Escape>', lambda e: self.hide())
        
        # ===== FRAME PRINCIPAL =====
        main_frame = tk.Frame(self.window, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # ===== ENCABEZADO =====
        header_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            header_frame,
            text="🤖 CONTROL DE AGENTES",
            font=("Arial", 16, "bold"),
            fg=self.colors['accent'],
            bg=self.colors['bg']
        ).pack(side=tk.LEFT)
        
        # ===== ESTADÍSTICAS =====
        self.stats_frame = tk.Frame(main_frame, bg=self.colors['card'], relief=tk.FLAT, bd=1)
        self.stats_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.stats_label = tk.Label(
            self.stats_frame,
            text="Cargando estadísticas...",
            font=("Arial", 10),
            fg=self.colors['text'],
            bg=self.colors['card'],
            pady=8
        )
        self.stats_label.pack()
        
        # ===== BOTONES DE ACCIÓN RÁPIDA =====
        actions_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        actions_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Botón Activar Todos
        self.btn_activate_all = tk.Button(
            actions_frame,
            text="✅ ACTIVAR TODOS",
            font=("Arial", 10, "bold"),
            bg=self.colors['success'],
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            cursor="hand2",
            command=self._activate_all
        )
        self.btn_activate_all.pack(side=tk.LEFT, padx=5)
        
        # Botón Desactivar Todos
        self.btn_deactivate_all = tk.Button(
            actions_frame,
            text="⏸️ DESACTIVAR TODOS",
            font=("Arial", 10, "bold"),
            bg=self.colors['error'],
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            cursor="hand2",
            command=self._deactivate_all
        )
        self.btn_deactivate_all.pack(side=tk.LEFT, padx=5)
        
        # Botón Actualizar
        self.btn_refresh = tk.Button(
            actions_frame,
            text="🔄 ACTUALIZAR",
            font=("Arial", 10, "bold"),
            bg=self.colors['warning'],
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            cursor="hand2",
            command=self.refresh
        )
        self.btn_refresh.pack(side=tk.RIGHT, padx=5)
        
        # ===== CANVAS CON SCROLL PARA AGENTES =====
        canvas_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas
        self.canvas = tk.Canvas(
            canvas_frame,
            bg=self.colors['bg'],
            highlightthickness=0
        )
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(
            canvas_frame,
            orient="vertical",
            command=self.canvas.yview
        )
        
        # Frame para los agentes
        self.agents_frame = tk.Frame(self.canvas, bg=self.colors['bg'])
        self.agents_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.agents_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar canvas y scrollbar
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Cargar agentes
        self.refresh()
    
    def refresh(self):
        """Actualizar la visualización de agentes"""
        if not hasattr(self, 'agents_frame'):
            return
        
        # Limpiar frame de agentes
        for widget in self.agents_frame.winfo_children():
            widget.destroy()
        
        # Obtener estado de agentes
        agent_status = self.orchestrator.get_agent_status()
        
        if not agent_status:
            tk.Label(
                self.agents_frame,
                text="No hay agentes disponibles",
                font=("Arial", 12),
                fg=self.colors['text_secondary'],
                bg=self.colors['bg']
            ).pack(pady=50)
            return
        
        # Actualizar estadísticas
        self._update_stats()
        
        # Crear una tarjeta para cada agente
        for name, info in agent_status.items():
            self._create_agent_card(name, info)
    
    def _create_agent_card(self, name, info):
        """
        Crear tarjeta para un agente con interruptor
        
        Args:
            name: Nombre del agente
            info: Información del agente
        """
        # Frame de la tarjeta
        card = tk.Frame(
            self.agents_frame,
            bg=self.colors['card'],
            relief=tk.RAISED,
            bd=1
        )
        card.pack(fill=tk.X, pady=5, padx=5)
        
        # Contenedor interno con padding
        inner = tk.Frame(card, bg=self.colors['card'], padx=10, pady=10)
        inner.pack(fill=tk.X)
        
        # ===== LADO IZQUIERDO: ICONO Y DATOS =====
        left_frame = tk.Frame(inner, bg=self.colors['card'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Fila 1: Icono y Nombre
        row1 = tk.Frame(left_frame, bg=self.colors['card'])
        row1.pack(fill=tk.X, pady=(0, 5))
        
        # Icono según estado
        icon = info.get('status_emoji', '🤖')
        icon_label = tk.Label(
            row1,
            text=icon,
            font=("Arial", 16),
            bg=self.colors['card']
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 5))
        
        # Nombre
        name_label = tk.Label(
            row1,
            text=name,
            font=("Arial", 12, "bold"),
            fg=self.colors['text'],
            bg=self.colors['card']
        )
        name_label.pack(side=tk.LEFT)
        
        # Tipo (etiqueta)
        tipo = info.get('type', 'unknown')
        tipo_colors = {
            'json': '#3498db',      # Azul
            'model': '#9b59b6',     # Púrpura
            'specialized': '#e67e22' # Naranja
        }
        tipo_color = tipo_colors.get(tipo, self.colors['text_secondary'])
        
        tipo_label = tk.Label(
            row1,
            text=tipo.upper(),
            font=("Arial", 8, "bold"),
            bg=tipo_color,
            fg="white",
            padx=5,
            pady=2
        )
        tipo_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Fila 2: Descripción
        desc = info.get('description', 'Sin descripción')
        if len(desc) > 50:
            desc = desc[:50] + "..."
        
        tk.Label(
            left_frame,
            text=desc,
            font=("Arial", 9),
            fg=self.colors['text_secondary'],
            bg=self.colors['card'],
            anchor=tk.W
        ).pack(fill=tk.X, pady=(0, 5))
        
        # Fila 3: Métricas
        metrics_frame = tk.Frame(left_frame, bg=self.colors['card'])
        metrics_frame.pack(fill=tk.X)
        
        # Confianza
        confianza = info.get('confidence_percent', 0)
        conf_color = self.colors['success'] if confianza > 70 else self.colors['warning'] if confianza > 40 else self.colors['error']
        
        tk.Label(
            metrics_frame,
            text=f"Confianza: ",
            font=("Arial", 8),
            fg=self.colors['text_secondary'],
            bg=self.colors['card']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            metrics_frame,
            text=f"{confianza}%",
            font=("Arial", 8, "bold"),
            fg=conf_color,
            bg=self.colors['card']
        ).pack(side=tk.LEFT)
        
        # Usos
        tk.Label(
            metrics_frame,
            text=f"  |  Usos: {info.get('uses', 0)}",
            font=("Arial", 8),
            fg=self.colors['text_secondary'],
            bg=self.colors['card']
        ).pack(side=tk.LEFT)
        
        # ===== LADO DERECHO: INTERRUPTOR (TOGGLE) =====
        right_frame = tk.Frame(inner, bg=self.colors['card'])
        right_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Crear interruptor personalizado
        enabled = info.get('enabled', True)
        toggle = self._create_toggle_switch(
            right_frame,
            initial_state=enabled,
            agent_name=name
        )
        toggle.pack()
        
        # Guardar referencia
        self.toggle_vars[name] = toggle
    
    def _create_toggle_switch(self, parent, initial_state=True, agent_name=None):
        """
        Crear un interruptor estilo móvil
        
        Args:
            parent: Frame padre
            initial_state: Estado inicial (True=activo)
            agent_name: Nombre del agente para el callback
            
        Returns:
            Frame: El interruptor creado
        """
        # Frame del interruptor
        toggle_frame = tk.Frame(parent, bg=self.colors['card'])
        
        # Canvas para dibujar el interruptor
        canvas = tk.Canvas(
            toggle_frame,
            width=60,
            height=30,
            bg=self.colors['card'],
            highlightthickness=0
        )
        canvas.pack()
        
        # Estado actual
        state = initial_state
        
        # Función para dibujar el interruptor según el estado
        def draw_switch():
            canvas.delete("all")
            
            if state:
                # Activo: fondo verde, círculo a la derecha
                canvas.create_oval(0, 0, 60, 30, fill=self.colors['toggle_on'], outline="")
                canvas.create_oval(35, 5, 55, 25, fill=self.colors['toggle_thumb'], outline="")
                canvas.create_text(15, 15, text="ON", fill="white", font=("Arial", 8, "bold"))
            else:
                # Inactivo: fondo gris, círculo a la izquierda
                canvas.create_oval(0, 0, 60, 30, fill=self.colors['toggle_off'], outline="")
                canvas.create_oval(5, 5, 25, 25, fill=self.colors['toggle_thumb'], outline="")
                canvas.create_text(45, 15, text="OFF", fill="white", font=("Arial", 8, "bold"))
        
        # Función para cambiar el estado al hacer clic
        def toggle_switch(event):
            nonlocal state
            state = not state
            
            # Actualizar en el orquestador
            if agent_name:
                if state:
                    self.orchestrator.enable_agent(agent_name)
                else:
                    self.orchestrator.disable_agent(agent_name)
            
            # Redibujar
            draw_switch()
        
        # Dibujar inicial
        draw_switch()
        
        # Bind clic
        canvas.bind("<Button-1>", toggle_switch)
        
        return toggle_frame
    
    def _update_stats(self):
        """Actualizar estadísticas en la parte superior"""
        stats = self.orchestrator.get_statistics()
        
        text = f"📊 Total: {stats['agents_registered']} | "
        text += f"✅ Activos: {stats['agents_enabled']} | "
        text += f"⏸️ Inactivos: {stats['agents_disabled']} | "
        text += f"💬 Mensajes: {stats['total_messages']}"
        
        self.stats_label.config(text=text)
    
    def _activate_all(self):
        """Activar todos los agentes"""
        for agent in self.orchestrator.agents:
            self.orchestrator.enable_agent(agent["name"])
        self.refresh()
    
    def _deactivate_all(self):
        """Desactivar todos los agentes"""
        for agent in self.orchestrator.agents:
            self.orchestrator.disable_agent(agent["name"])
        self.refresh()
    
    def destroy(self):
        """Destruir ventana"""
        try:
            self.hide()
            if self.window:
                self.window.destroy()
        except:
            pass