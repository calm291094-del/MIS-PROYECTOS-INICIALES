import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
from PIL import Image, ImageTk, ImageDraw, ImageFont
import platform
import socket
import psutil
import os
import json
from datetime import datetime
import threading
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Importar módulos propios
from classes.sistema_alertas import SistemaAlertas
from classes.escaner_red import EscanerRed
from classes.reportes import ReportesManager
from classes.monitoreo_auto import MonitoreoAutomatico
from classes.sistema_tray import SystemTray
from classes.compliance import ComplianceManager
from utils.config_manager import ConfigManager
from utils.helpers import crear_avatar, obtener_color_estado, crear_fondo_hacker

# Colores del tema
COLORES = {
    'fondo': '#0a0a0a',
    'panel': '#111111',
    'panel_oscuro': '#080808',
    'borde': '#00ff41',
    'borde_claro': '#00cc33',
    'texto': '#ffffff',
    'texto_secundario': '#cccccc',
    'acento': '#00ff41',
    'acento_secundario': '#ff003c',
    'exito': '#00ff41',
    'alerta': '#ff9900',
    'peligro': '#ff003c',
    'hover': '#1a1a1a',
    'hover_verde': '#002200',
}

class HackerMenuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CySec Auditor v3.0")
        self.root.geometry("500x600")
        self.root.configure(bg=COLORES['fondo'])
        self.root.resizable(True, True)
        
        # Variables para métricas
        self.metric_vars = {}
        self.progress_bars = {}
        self.cpu_history = []
        self.ram_history = []
        
        # Cargar configuración
        self.config_manager = ConfigManager()
        self.config = self.config_manager.config
        
        # Inicializar componentes
        self.sistema_alertas = SistemaAlertas(self)
        self.escaner_red = EscanerRed(self)
        self.reportes_manager = ReportesManager(self)
        self.monitoreo_auto = MonitoreoAutomatico(self)
        self.compliance = ComplianceManager(self)
        
        # Variables del sistema
        self.nombre_empresa = tk.StringVar(value=self.config.get('empresa', ''))
        self.departamento = tk.StringVar(value=self.config.get('departamento', ''))
        self.responsable = tk.StringVar(value=self.config.get('responsable', 'Carlos Andrés Lorenzo Marro'))
        self.cargo = tk.StringVar(value=self.config.get('cargo', 'Responsable de Seguridad Informática'))
        
        # Variables para escaneo automático
        self.rango_ip = tk.StringVar(value=self.config.get('rango_ip', '192.168.1.0/24'))
        self.hora_escaneo = tk.StringVar(value=self.config.get('hora_escaneo', '22:00'))
        self.email_reporte = tk.StringVar(value=self.config.get('email_reporte', ''))
        
        # Configurar icono
        self.setup_icono()
        
        # Setup interfaz
        self.setup_interfaz()
        
        # Iniciar monitoreo
        self.actualizar_sistema()
        self.monitoreo_auto.iniciar()
        
        # Verificar alertas iniciales
        self.verificar_alertas_iniciales()
    
    def setup_icono(self):
        """Configurar icono de la aplicación"""
        try:
            if os.path.exists("assets/icon.ico"):
                self.root.iconbitmap("assets/icon.ico")
            elif os.path.exists("icon.ico"):
                self.root.iconbitmap("icon.ico")
        except:
            pass
    
    def setup_interfaz(self):
        """Configurar la interfaz principal"""
        # Fondo hacker
        self.setup_fondo()
        
        # Panel lateral
        self.panel_menu = tk.Frame(self.root, bg=COLORES['panel'], width=140, relief='flat')
        self.panel_menu.pack(side=tk.LEFT, fill=tk.Y)
        self.panel_menu.pack_propagate(False)
        
        # Logo
        self.setup_logo()
        
        # Botones del menú
        self.setup_botones_menu()
        
        # Panel principal
        self.panel_contenido = tk.Frame(self.root, bg=COLORES['fondo'])
        self.panel_contenido.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Encabezado
        self.setup_encabezado()
        
        # Contenido
        self.contenido_frame = tk.Frame(self.panel_contenido, bg=COLORES['fondo'])
        self.contenido_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Mostrar dashboard inicial
        self.mostrar_dashboard()
        
        # Footer
        self.setup_footer()
    
    def setup_fondo(self):
        """Configurar fondo hacker"""
        try:
            fondo_img = crear_fondo_hacker(500, 600)
            self.bg_photo = ImageTk.PhotoImage(fondo_img)
            
            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            
        except Exception as e:
            print(f"Error fondo: {e}")
            self.root.configure(bg=COLORES['fondo'])
    
    def setup_logo(self):
        """Configurar logo del menú"""
        try:
            logo_frame = tk.Frame(self.panel_menu, bg=COLORES['panel'], height=80)
            logo_frame.pack(fill=tk.X, pady=(15, 20))
            logo_frame.pack_propagate(False)
            
            # Crear avatar
            avatar_img = crear_avatar(60, 60)
            self.logo_photo = ImageTk.PhotoImage(avatar_img)
            
            logo_label = tk.Label(
                logo_frame,
                image=self.logo_photo,
                bg=COLORES['panel'],
                cursor='hand2'
            )
            logo_label.pack()
            
            logo_label.bind("<Button-1>", 
                lambda e: messagebox.showinfo("CySec Auditor", 
                    "v3.0\nDesarrollado por Carlos Andrés Lorenzo Marro"))
            
        except Exception as e:
            print(f"Error logo: {e}")
    
    def setup_botones_menu(self):
        """Configurar botones del menú lateral"""
        botones_menu = [
            ("📊", "Dashboard", self.mostrar_dashboard),
            ("🔍", "Auditoría", self.mostrar_auditoria),
            ("🌐", "Escaneo Red", self.mostrar_escaneo_red),
            ("⚡", "Escaneo Rápido", self.mostrar_escaneo_rapido),
            ("📋", "Informes", self.mostrar_informes),
            ("🛡️", "Protección", self.mostrar_proteccion),
            ("🤖", "Auto-Escaneo", self.mostrar_auto_escaneo),
            ("⚙️", "Configuración", self.mostrar_configuracion),
            ("❓", "Ayuda", self.mostrar_ayuda),
            ("🚪", "Salir", self.salir_app)
        ]
        
        for icono, texto, comando in botones_menu:
            self.crear_boton_menu(icono, texto, comando)
    
    def crear_boton_menu(self, icono, texto, comando):
        """Crear un botón del menú"""
        btn_frame = tk.Frame(self.panel_menu, bg=COLORES['panel'], height=45)
        btn_frame.pack(fill=tk.X, pady=2, padx=5)
        
        def on_enter(e):
            btn_frame.config(bg=COLORES['hover_verde'])
            btn.config(bg=COLORES['hover_verde'])
        
        def on_leave(e):
            btn_frame.config(bg=COLORES['panel'])
            btn.config(bg=COLORES['panel'])
        
        btn = tk.Label(
            btn_frame,
            text=f" {icono} {texto}",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 8),
            justify=tk.LEFT,
            cursor='hand2',
            anchor='w',
            padx=10
        )
        btn.pack(expand=True, fill=tk.BOTH)
        
        btn.bind("<Button-1>", lambda e: comando())
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    def setup_encabezado(self):
        """Configurar encabezado con alertas"""
        encabezado_frame = tk.Frame(
            self.panel_contenido,
            bg=COLORES['panel'],
            height=45,
            relief='flat',
            highlightbackground=COLORES['borde'],
            highlightthickness=1
        )
        encabezado_frame.pack(fill=tk.X, pady=(0, 10))
        encabezado_frame.pack_propagate(False)
        
        self.titulo_label = tk.Label(
            encabezado_frame,
            text="⚡ CYSEC AUDITOR",
            bg=COLORES['panel'],
            fg=COLORES['acento'],
            font=('Consolas', 13, 'bold')
        )
        self.titulo_label.pack(side=tk.LEFT, padx=15)
        
        # Badge de alertas
        self.sistema_alertas.badge_label = tk.Label(
            encabezado_frame,
            text="",
            bg=COLORES['panel'],
            fg=COLORES['peligro'],
            font=('Consolas', 10, 'bold'),
            cursor='hand2'
        )
        self.sistema_alertas.badge_label.pack(side=tk.LEFT, padx=5)
        self.sistema_alertas.badge_label.bind("<Button-1>", 
            lambda e: self.sistema_alertas.mostrar_ventana_alertas())
        
        self.estado_label = tk.Label(
            encabezado_frame,
            text="● ACTIVO",
            bg=COLORES['panel'],
            fg=COLORES['exito'],
            font=('Consolas', 10)
        )
        self.estado_label.pack(side=tk.RIGHT, padx=15)
    
    def setup_footer(self):
        """Configurar footer"""
        footer_frame = tk.Frame(self.root, bg=COLORES['panel_oscuro'], height=35)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X)
        footer_frame.pack_propagate(False)
        
        # Avatar pequeño
        try:
            avatar_img = crear_avatar(30, 30)
            self.avatar_footer_photo = ImageTk.PhotoImage(avatar_img)
            
            avatar_label = tk.Label(
                footer_frame,
                image=self.avatar_footer_photo,
                bg=COLORES['panel_oscuro'],
                cursor='hand2'
            )
            avatar_label.pack(side=tk.RIGHT, padx=(0, 5))
            
            avatar_label.bind("<Button-1>",
                lambda e: messagebox.showinfo("Desarrollador",
                    "Carlos Andrés Lorenzo Marro\n"
                    "Responsable de Seguridad Informática\n"
                    "Especialista en Ciberseguridad"))
        except:
            pass
        
        tk.Label(
            footer_frame,
            text="Carlos Andrés Lorenzo Marro",
            bg=COLORES['panel_oscuro'],
            fg=COLORES['texto_secundario'],
            font=('Consolas', 9)
        ).pack(side=tk.LEFT, padx=10)
        
        self.hora_label = tk.Label(
            footer_frame,
            text=datetime.now().strftime("%H:%M:%S"),
            bg=COLORES['panel_oscuro'],
            fg=COLORES['borde_claro'],
            font=('Consolas', 9)
        )
        self.hora_label.pack(side=tk.RIGHT, padx=10)
    
    def limpiar_contenido(self):
        """Limpiar área de contenido"""
        for widget in self.contenido_frame.winfo_children():
            widget.destroy()
    
    # ===========================================
    # VISTAS PRINCIPALES
    # ===========================================
    
    def mostrar_dashboard(self):
        """Mostrar dashboard principal con gráficos"""
        self.limpiar_contenido()
        self.titulo_label.config(text="📊 DASHBOARD INTERACTIVO")
        
        # Frame con scroll
        container = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        container.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(container, bg=COLORES['fondo'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORES['fondo'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Información del sistema
        info_frame = tk.LabelFrame(
            scrollable_frame,
            text="🖥️ INFORMACIÓN DEL SISTEMA",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        info_frame.pack(fill=tk.X, pady=5, padx=5)
        
        info_text = f"""
Host: {socket.gethostname()}
OS: {platform.system()} {platform.release()}
User: {os.getlogin()}
CPU: {psutil.cpu_percent()}% | RAM: {psutil.virtual_memory().percent}%
IP: {self.obtener_ip()}
        """
        
        tk.Label(
            info_frame,
            text=info_text.strip(),
            bg=COLORES['panel'],
            fg=COLORES['texto_secundario'],
            font=('Consolas', 9),
            justify=tk.LEFT
        ).pack(anchor='w')
        
        # Métricas en tiempo real
        metricas_frame = tk.LabelFrame(
            scrollable_frame,
            text="📈 MÉTRICAS EN TIEMPO REAL",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        metricas_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Crear métricas
        self.crear_metricas_tiempo_real(metricas_frame)
        
        # Gráficos
        self.crear_graficos_dashboard(scrollable_frame)
        
        # Configurar scroll con rueda
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def crear_metricas_tiempo_real(self, parent):
        """Crear métricas en tiempo real"""
        self.metric_vars.clear()
        self.progress_bars.clear()
        
        metricas = [
            ("CPU", "cpu", COLORES['acento']),
            ("RAM", "ram", COLORES['alerta']),
            ("DISK", "disk", COLORES['peligro']),
            ("NET", "net", COLORES['exito'])
        ]
        
        for nombre, key, color in metricas:
            metric_frame = tk.Frame(parent, bg=COLORES['panel'])
            metric_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(
                metric_frame,
                text=nombre,
                bg=COLORES['panel'],
                fg=COLORES['texto_secundario'],
                font=('Consolas', 9),
                width=6,
                anchor='w'
            ).pack(side=tk.LEFT)
            
            var = tk.StringVar(value="0%")
            self.metric_vars[key] = var
            
            tk.Label(
                metric_frame,
                textvariable=var,
                bg=COLORES['panel'],
                fg=color,
                font=('Consolas', 9, 'bold'),
                width=6
            ).pack(side=tk.LEFT, padx=5)
            
            bar_frame = tk.Frame(metric_frame, bg='#222222', height=8, width=120)
            bar_frame.pack(side=tk.LEFT, padx=5)
            bar_frame.pack_propagate(False)
            
            bar = tk.Frame(bar_frame, bg=color, height=8)
            bar.pack(side=tk.LEFT)
            
            self.progress_bars[key] = bar
    
    def crear_graficos_dashboard(self, parent):
        """Crear gráficos para dashboard"""
        try:
            graficos_frame = tk.LabelFrame(
                parent,
                text="📊 GRÁFICOS EN TIEMPO REAL",
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 10, 'bold'),
                padx=10,
                pady=10
            )
            graficos_frame.pack(fill=tk.BOTH, expand=True, pady=5, padx=5)
            
            # Crear figura
            fig = Figure(figsize=(10, 6), dpi=80, facecolor=COLORES['panel'])
            
            # Gráfico de CPU
            ax1 = fig.add_subplot(221)
            ax1.set_facecolor('#111111')
            ax1.set_title('Uso de CPU', color=COLORES['texto'], fontsize=10)
            ax1.set_ylim(0, 100)
            ax1.tick_params(colors=COLORES['texto_secundario'])
            self.cpu_line, = ax1.plot([], [], color=COLORES['acento'], linewidth=2)
            
            # Gráfico de RAM
            ax2 = fig.add_subplot(222)
            ax2.set_facecolor('#111111')
            ax2.set_title('Uso de RAM', color=COLORES['texto'], fontsize=10)
            ax2.set_ylim(0, 100)
            ax2.tick_params(colors=COLORES['texto_secundario'])
            self.ram_line, = ax2.plot([], [], color=COLORES['alerta'], linewidth=2)
            
            # Ajustar layout
            fig.tight_layout()
            
            # Crear canvas
            self.canvas_fig = FigureCanvasTkAgg(fig, master=graficos_frame)
            self.canvas_fig.draw()
            self.canvas_fig.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            # Inicializar datos
            self.cpu_history = []
            self.ram_history = []
            
        except Exception as e:
            print(f"Error creando gráficos: {e}")
    
    def actualizar_graficos(self):
        """Actualizar gráficos en tiempo real"""
        try:
            if hasattr(self, 'canvas_fig') and self.canvas_fig:
                cpu = psutil.cpu_percent()
                ram = psutil.virtual_memory().percent
                
                self.cpu_history.append(cpu)
                self.ram_history.append(ram)
                
                if len(self.cpu_history) > 20:
                    self.cpu_history.pop(0)
                    self.ram_history.pop(0)
                
                if hasattr(self, 'cpu_line'):
                    self.cpu_line.set_data(range(len(self.cpu_history)), self.cpu_history)
                    self.cpu_line.axes.relim()
                    self.cpu_line.axes.autoscale_view()
                
                if hasattr(self, 'ram_line'):
                    self.ram_line.set_data(range(len(self.ram_history)), self.ram_history)
                    self.ram_line.axes.relim()
                    self.ram_line.axes.autoscale_view()
                
                self.canvas_fig.draw()
                
        except Exception as e:
            print(f"Error actualizando gráficos: {e}")
    
    def mostrar_auditoria(self):
        """Mostrar panel de auditoría"""
        self.limpiar_contenido()
        self.titulo_label.config(text="🔍 AUDITORÍA PROFESIONAL")
        
        # Contenedor con scroll
        container = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        container.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(container, bg=COLORES['fondo'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORES['fondo'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botones de auditoría
        auditorias = [
            ("🔐 AUDITORÍA COMPLETA", "Escaneo completo del sistema", 
             lambda: self.escaner_red.ejecutar_auditoria_completa()),
            ("💀 ANÁLISIS DE VULNERABILIDADES", "Detectar puntos débiles críticos",
             lambda: self.escaner_red.ejecutar_analisis_vulnerabilidades()),
            ("🛡️ EVALUACIÓN DE SEGURIDAD", "Nivel de protección actual",
             lambda: self.compliance.evaluacion_seguridad()),
            ("👤 AUDITORÍA DE USUARIOS", "Control de accesos y permisos",
             lambda: self.compliance.auditoria_usuarios()),
            ("🌐 ESCANEO DE RED", "Análisis de red y puertos",
             lambda: self.escaner_red.escaneo_red_completo()),
            ("📜 COMPLIANCE NIST", "Framework NIST CSF",
             lambda: self.compliance.verificar_nist()),
            ("🇪🇺 COMPLIANCE GDPR", "Reglamento Europeo",
             lambda: self.compliance.verificar_gdpr()),
            ("🧪 PENETRATION TEST", "Pruebas de intrusión básicas",
             lambda: self.escaner_red.penetration_test()),
            ("📊 INFORME CONSOLIDADO", "Reporte ejecutivo completo",
             lambda: self.reportes_manager.generar_informe_consolidado())
        ]
        
        for texto, descripcion, comando in auditorias:
            btn_frame = tk.Frame(
                scrollable_frame,
                bg=COLORES['panel'],
                relief='flat',
                highlightbackground=COLORES['borde'],
                highlightthickness=1
            )
            btn_frame.pack(fill=tk.X, pady=2, padx=5)
            
            btn = tk.Button(
                btn_frame,
                text=texto,
                command=comando,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9, 'bold'),
                relief='flat',
                anchor='w',
                padx=10,
                pady=8,
                cursor='hand2',
                wraplength=320,
                justify=tk.LEFT
            )
            btn.pack(fill=tk.X)
            
            tk.Label(
                btn_frame,
                text=descripcion,
                bg=COLORES['panel'],
                fg=COLORES['texto_secundario'],
                font=('Consolas', 8),
                anchor='w',
                padx=10,
                wraplength=320,
                justify=tk.LEFT
            ).pack(fill=tk.X, pady=(0, 5))
        
        # Configurar scroll con rueda
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def mostrar_escaneo_red(self):
        """Mostrar panel de escaneo de red"""
        self.limpiar_contenido()
        self.titulo_label.config(text="🌐 ESCANEO DE RED AVANZADO")
        
        # Frame principal
        main_frame = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configuración de escaneo
        config_frame = tk.LabelFrame(
            main_frame,
            text="CONFIGURACIÓN DE ESCANEO",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Rango IP
        tk.Label(
            config_frame,
            text="Rango IP:",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=0, column=0, sticky='w', pady=5)
        
        tk.Entry(
            config_frame,
            textvariable=self.rango_ip,
            bg='#222222',
            fg=COLORES['texto'],
            font=('Consolas', 9),
            width=30
        ).grid(row=0, column=1, pady=5, padx=5)
        
        # Ejemplos
        tk.Label(
            config_frame,
            text="Ej: 192.168.1.0/24, 10.0.0.1-100, 192.168.1.1",
            bg=COLORES['panel'],
            fg=COLORES['texto_secundario'],
            font=('Consolas', 8)
        ).grid(row=1, column=1, sticky='w', pady=(0, 10))
        
        # Opciones de escaneo
        options_frame = tk.Frame(config_frame, bg=COLORES['panel'])
        options_frame.grid(row=2, column=0, columnspan=2, pady=5)
        
        self.scan_ports = tk.BooleanVar(value=True)
        self.scan_services = tk.BooleanVar(value=True)
        self.scan_vulns = tk.BooleanVar(value=True)
        
        tk.Checkbutton(
            options_frame,
            text="Escanear puertos",
            variable=self.scan_ports,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            selectcolor=COLORES['panel'],
            activebackground=COLORES['panel'],
            activeforeground=COLORES['texto']
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Checkbutton(
            options_frame,
            text="Detectar servicios",
            variable=self.scan_services,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            selectcolor=COLORES['panel'],
            activebackground=COLORES['panel'],
            activeforeground=COLORES['texto']
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Checkbutton(
            options_frame,
            text="Buscar vulnerabilidades",
            variable=self.scan_vulns,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            selectcolor=COLORES['panel'],
            activebackground=COLORES['panel'],
            activeforeground=COLORES['texto']
        ).pack(side=tk.LEFT, padx=5)
        
        # Botones de acción
        btn_frame = tk.Frame(config_frame, bg=COLORES['panel'])
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        tk.Button(
            btn_frame,
            text="🔍 ESCANEAR AHORA",
            command=self.ejecutar_escaneo_red,
            bg=COLORES['exito'],
            fg=COLORES['fondo'],
            font=('Consolas', 9, 'bold'),
            relief='flat',
            padx=20,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="💾 GUARDAR CONFIG",
            command=self.guardar_config_escaneo,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=15,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        # Resultados previos
        if os.path.exists("ultimo_escaneo.json"):
            tk.Button(
                btn_frame,
                text="📊 VER ÚLTIMO ESCANEO",
                command=self.mostrar_ultimo_escaneo,
                bg=COLORES['alerta'],
                fg=COLORES['fondo'],
                font=('Consolas', 9),
                relief='flat',
                padx=15,
                pady=8
            ).pack(side=tk.LEFT, padx=5)
        
        # Área de resultados
        result_frame = tk.LabelFrame(
            main_frame,
            text="RESULTADOS",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            wrap=tk.WORD,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            height=10
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        self.result_text.insert('1.0', "Los resultados aparecerán aquí...")
        self.result_text.config(state='disabled')
    
    def mostrar_auto_escaneo(self):
        """Mostrar configuración de escaneo automático"""
        self.limpiar_contenido()
        self.titulo_label.config(text="🤖 ESCANEO AUTOMÁTICO")
        
        main_frame = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configuración automática
        config_frame = tk.LabelFrame(
            main_frame,
            text="CONFIGURACIÓN AUTOMÁTICA",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Hora de escaneo
        tk.Label(
            config_frame,
            text="Hora diaria:",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=0, column=0, sticky='w', pady=5)
        
        tk.Entry(
            config_frame,
            textvariable=self.hora_escaneo,
            bg='#222222',
            fg=COLORES['texto'],
            font=('Consolas', 9),
            width=10
        ).grid(row=0, column=1, sticky='w', pady=5, padx=5)
        
        tk.Label(
            config_frame,
            text="(Formato: HH:MM, 24h)",
            bg=COLORES['panel'],
            fg=COLORES['texto_secundario'],
            font=('Consolas', 8)
        ).grid(row=0, column=2, sticky='w', pady=5, padx=5)
        
        # Email para reportes
        tk.Label(
            config_frame,
            text="Email reportes:",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=1, column=0, sticky='w', pady=5)
        
        tk.Entry(
            config_frame,
            textvariable=self.email_reporte,
            bg='#222222',
            fg=COLORES['texto'],
            font=('Consolas', 9),
            width=30
        ).grid(row=1, column=1, pady=5, padx=5, columnspan=2)
        
        # Estado
        estado_frame = tk.Frame(config_frame, bg=COLORES['panel'])
        estado_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        self.estado_auto_label = tk.Label(
            estado_frame,
            text="Estado: INACTIVO",
            bg=COLORES['panel'],
            fg=COLORES['peligro'],
            font=('Consolas', 9, 'bold')
        )
        self.estado_auto_label.pack()
        
        # Botones de control
        btn_frame = tk.Frame(main_frame, bg=COLORES['fondo'])
        btn_frame.pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="▶️ ACTIVAR AUTO-ESCANEO",
            command=self.activar_auto_escaneo,
            bg=COLORES['exito'],
            fg=COLORES['fondo'],
            font=('Consolas', 10, 'bold'),
            relief='flat',
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="⏸️ DESACTIVAR",
            command=self.desactivar_auto_escaneo,
            bg=COLORES['peligro'],
            fg=COLORES['fondo'],
            font=('Consolas', 10),
            relief='flat',
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="📧 PROBAR ENVÍO",
            command=self.probar_envio_email,
            bg=COLORES['alerta'],
            fg=COLORES['fondo'],
            font=('Consolas', 10),
            relief='flat',
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        # Programar escaneo único
        sched_frame = tk.LabelFrame(
            main_frame,
            text="PROGRAMAR ESCANEO ÚNICO",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 10, 'bold'),
            padx=10,
            pady=10
        )
        sched_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.fecha_escanear = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.hora_escanear = tk.StringVar(value="20:00")
        
        tk.Label(
            sched_frame,
            text="Fecha:",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=0, column=0, sticky='w', pady=5)
        
        tk.Entry(
            sched_frame,
            textvariable=self.fecha_escanear,
            bg='#222222',
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=0, column=1, sticky='w', pady=5, padx=5)
        
        tk.Label(
            sched_frame,
            text="Hora:",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).grid(row=0, column=2, sticky='w', pady=5, padx=(20, 5))
        
        tk.Entry(
            sched_frame,
            textvariable=self.hora_escanear,
            bg='#222222',
            fg=COLORES['texto'],
            font=('Consolas', 9),
            width=10
        ).grid(row=0, column=3, sticky='w', pady=5)
        
        tk.Button(
            sched_frame,
            text="📅 PROGRAMAR",
            command=self.programar_escaneo_unico,
            bg=COLORES['acento'],
            fg=COLORES['fondo'],
            font=('Consolas', 9),
            relief='flat',
            padx=15,
            pady=5
        ).grid(row=0, column=4, padx=10)
        
        # Historial de escaneos
        if os.path.exists("logs/escaneos.log"):
            tk.Button(
                sched_frame,
                text="📜 VER HISTORIAL",
                command=self.mostrar_historial_escaneos,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9),
                relief='flat',
                padx=15,
                pady=5
            ).grid(row=0, column=5, padx=10)
    
    def mostrar_escaneo_rapido(self):
        """Mostrar herramientas de escaneo rápido"""
        self.limpiar_contenido()
        self.titulo_label.config(text="⚡ ESCANEO RÁPIDO")
        
        main_frame = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        btn_container = tk.Frame(main_frame, bg=COLORES['fondo'])
        btn_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        escaneos = [
            ("🔍 Escaneo Antivirus", self.escanear_antivirus),
            ("🔥 Estado Firewall", self.verificar_firewall),
            ("📦 Software Instalado", self.inventario_software),
            ("🔐 Contraseñas Débiles", self.verificar_contrasenas),
            ("📡 Conexiones Activas", self.verificar_conexiones),
            ("⚙️ Configuración Sistema", self.verificar_configuracion)
        ]
        
        for i, (texto, comando) in enumerate(escaneos):
            btn = tk.Button(
                btn_container,
                text=texto,
                command=comando,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9),
                relief='flat',
                padx=10,
                pady=12,
                cursor='hand2',
                wraplength=150
            )
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORES['hover_verde']))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORES['panel']))
        
        btn_container.grid_columnconfigure(0, weight=1)
        btn_container.grid_columnconfigure(1, weight=1)
        btn_container.grid_rowconfigure(0, weight=1)
        btn_container.grid_rowconfigure(1, weight=1)
        btn_container.grid_rowconfigure(2, weight=1)
    
    def mostrar_informes(self):
        """Mostrar generación de informes"""
        self.limpiar_contenido()
        self.titulo_label.config(text="📋 GENERAR INFORMES")
        
        # Contenedor con scroll
        container = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        container.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(container, bg=COLORES['fondo'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORES['fondo'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        informes = [
            ("📄 INFORME TÉCNICO", "Detallado para técnicos", 
             lambda: self.reportes_manager.generar_informe_tecnico()),
            ("📊 INFORME EJECUTIVO", "Resumen para directivos",
             lambda: self.reportes_manager.generar_informe_ejecutivo()),
            ("⚖️ INFORME LEGAL", "Cumplimiento normativo",
             lambda: self.reportes_manager.generar_informe_legal()),
            ("📈 INFORME ESTADÍSTICO", "Métricas y estadísticas",
             lambda: self.reportes_manager.generar_informe_estadistico()),
            ("🔐 INFORME DE SEGURIDAD", "Estado de seguridad",
             lambda: self.reportes_manager.generar_informe_seguridad()),
            ("💾 EXPORTAR TODO", "Todos los informes (ZIP)",
             lambda: self.reportes_manager.exportar_todo())
        ]
        
        for texto, descripcion, comando in informes:
            frame = tk.Frame(scrollable_frame, bg=COLORES['panel'])
            frame.pack(fill=tk.X, pady=3, padx=5)
            
            btn = tk.Button(
                frame,
                text=texto,
                command=comando,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9, 'bold'),
                relief='flat',
                anchor='w',
                padx=15,
                pady=10,
                cursor='hand2',
                wraplength=300,
                justify=tk.LEFT
            )
            btn.pack(fill=tk.X)
            
            tk.Label(
                frame,
                text=descripcion,
                bg=COLORES['panel'],
                fg=COLORES['texto_secundario'],
                font=('Consolas', 8),
                anchor='w',
                padx=15,
                wraplength=300,
                justify=tk.LEFT
            ).pack(fill=tk.X, pady=(0, 5))
        
        # Configurar scroll con rueda
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def mostrar_proteccion(self):
        """Mostrar herramientas de protección"""
        self.limpiar_contenido()
        self.titulo_label.config(text="🛡️ HERRAMIENTAS DE PROTECCIÓN")
        
        main_frame = tk.Frame(self.contenido_frame, bg=COLORES['fondo'])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        btn_container = tk.Frame(main_frame, bg=COLORES['fondo'])
        btn_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        protecciones = [
            ("🔒 Cifrar Archivos", self.cifrar_archivos),
            ("🛡️ Configurar Firewall", self.configurar_firewall),
            ("📝 Políticas Seguridad", self.configurar_politicas),
            ("🚫 Bloquear Puertos", self.bloquear_puertos),
            ("👤 Gestión Usuarios", self.gestion_usuarios),
            ("💾 Backup Automático", self.configurar_backup)
        ]
        
        for i, (texto, comando) in enumerate(protecciones):
            btn = tk.Button(
                btn_container,
                text=texto,
                command=comando,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9),
                relief='flat',
                padx=10,
                pady=12,
                cursor='hand2',
                wraplength=150
            )
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORES['hover_verde']))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORES['panel']))
        
        btn_container.grid_columnconfigure(0, weight=1)
        btn_container.grid_columnconfigure(1, weight=1)
        btn_container.grid_rowconfigure(0, weight=1)
        btn_container.grid_rowconfigure(1, weight=1)
        btn_container.grid_rowconfigure(2, weight=1)
    
    def mostrar_configuracion(self):
        """Mostrar panel de configuración"""
        self.limpiar_contenido()
        self.titulo_label.config(text="⚙️ CONFIGURACIÓN")
        
        # Formulario de configuración
        form_frame = tk.Frame(
            self.contenido_frame,
            bg=COLORES['panel'],
            padx=15,
            pady=15,
            relief='flat',
            highlightbackground=COLORES['borde'],
            highlightthickness=1
        )
        form_frame.pack(fill=tk.X, pady=5)
        
        campos = [
            ("Empresa:", self.nombre_empresa),
            ("Departamento:", self.departamento),
            ("Responsable:", self.responsable),
            ("Cargo:", self.cargo)
        ]
        
        for label, var in campos:
            field_frame = tk.Frame(form_frame, bg=COLORES['panel'])
            field_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(
                field_frame,
                text=label,
                bg=COLORES['panel'],
                fg=COLORES['texto'],
                font=('Consolas', 9),
                width=12,
                anchor='w'
            ).pack(side=tk.LEFT)
            
            entry = tk.Entry(
                field_frame,
                textvariable=var,
                bg='#222222',
                fg=COLORES['texto'],
                font=('Consolas', 9),
                relief='flat',
                insertbackground=COLORES['acento']
            )
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Configuración avanzada
        adv_frame = tk.LabelFrame(
            form_frame,
            text="Configuración Avanzada",
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9, 'bold'),
            padx=10,
            pady=10
        )
        adv_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.inicio_windows = tk.BooleanVar(value=self.config.get('inicio_windows', False))
        
        tk.Checkbutton(
            adv_frame,
            text="Ejecutar con Windows",
            variable=self.inicio_windows,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            selectcolor=COLORES['panel'],
            activebackground=COLORES['panel'],
            activeforeground=COLORES['texto'],
            command=self.configurar_inicio_windows
        ).pack(anchor='w')
        
        # Botón guardar
        btn_guardar = tk.Button(
            form_frame,
            text="💾 GUARDAR CONFIGURACIÓN",
            command=self.guardar_configuracion,
            bg=COLORES['exito'],
            fg=COLORES['fondo'],
            font=('Consolas', 9, 'bold'),
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2'
        )
        btn_guardar.pack(pady=(15, 5))
        
        btn_guardar.bind("<Enter>", lambda e, b=btn_guardar: b.config(bg=COLORES['borde_claro']))
        btn_guardar.bind("<Leave>", lambda e, b=btn_guardar: b.config(bg=COLORES['exito']))
    
    def mostrar_ayuda(self):
        """Mostrar panel de ayuda"""
        self.limpiar_contenido()
        self.titulo_label.config(text="❓ AYUDA INTERACTIVA")
        
        # Crear notebook con pestañas
        notebook = ttk.Notebook(self.contenido_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Pestaña 1: Manual de Usuario
        manual_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self.crear_manual_usuario(manual_frame)
        notebook.add(manual_frame, text="📖 Manual")
        
        # Pestaña 2: Atajos de Teclado
        atajos_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self.crear_atajos_teclado(atajos_frame)
        notebook.add(atajos_frame, text="⌨️ Atajos")
        
        # Pestaña 3: Tutoriales
        tutoriales_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self.crear_tutoriales(tutoriales_frame)
        notebook.add(tutoriales_frame, text="🎬 Tutoriales")
        
        # Pestaña 4: Contacto
        contacto_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self.crear_info_contacto(contacto_frame)
        notebook.add(contacto_frame, text="📞 Contacto")
    
    def crear_manual_usuario(self, parent):
        """Crear el manual de usuario"""
        manual_text = """
        ⚡ CYSEC AUDITOR v3.0 - MANUAL DE USUARIO
        
        1. DASHBOARD INTERACTIVO
        • Muestra métricas del sistema en tiempo real
        • Gráficos de rendimiento (CPU, RAM)
        • Información detallada del sistema
        
        2. AUDITORÍA PROFESIONAL
        • Auditoría completa del sistema
        • Análisis de vulnerabilidades
        • Escaneo de red y puertos
        • Compliance (NIST, GDPR)
        
        3. ESCANEO DE RED AVANZADO
        • Escaneo por rango IP
        • Detección de hosts activos
        • Análisis de puertos abiertos
        • Detección de servicios
        
        4. AUTO-ESCANEO
        • Programación de escaneos automáticos
        • Envío de reportes por email
        • Escaneos únicos programados
        
        5. GENERACIÓN DE INFORMES
        • Informes técnicos detallados
        • Informes ejecutivos
        • Exportación múltiple (ZIP)
        
        6. HERRAMIENTAS DE PROTECCIÓN
        • Configuración de firewall
        • Políticas de seguridad
        • Gestión de usuarios
        • Cifrado de archivos
        
        ⚠️ IMPORTANTE:
        Esta herramienta debe ser utilizada únicamente
        en sistemas autorizados y para fines legítimos
        de auditoría de seguridad.
        """
        
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            wrap=tk.WORD,
            padx=15,
            pady=15
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', manual_text.strip())
        text_widget.config(state='disabled')
    
    def crear_atajos_teclado(self, parent):
        """Crear la sección de atajos de teclado"""
        atajos_text = """
        ATAAJOS DE TECLADO - CySec Auditor v3.0
        
        GENERAL:
        • Ctrl + S: Guardar configuración
        • Ctrl + E: Exportar informe actual
        • Ctrl + Q: Salir de la aplicación
        • F1: Mostrar ayuda interactiva
        • F5: Actualizar dashboard
        
        NAVEGACIÓN:
        • Alt + D: Ir al Dashboard
        • Alt + A: Ir a Auditoría
        • Alt + E: Ir a Escaneo
        • Alt + I: Ir a Informes
        • Alt + P: Ir a Protección
        • Alt + C: Ir a Configuración
        """
        
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            wrap=tk.WORD,
            padx=15,
            pady=15
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', atajos_text.strip())
        text_widget.config(state='disabled')
    
    def crear_tutoriales(self, parent):
        """Crear la sección de tutoriales"""
        tutoriales_text = """
        🎬 TUTORIALES INTERACTIVOS
        
        1. PRIMEROS PASOS:
        • Configurar información de empresa
        • Ejecutar auditoría completa inicial
        • Revisar dashboard de métricas
        
        2. ESCANEO DE RED:
        • Configurar rango IP
        • Ejecutar escaneo completo
        • Analizar resultados
        
        3. AUTO-ESCANEO:
        • Programar escaneos automáticos
        • Configurar envío de email
        • Revisar historial de escaneos
        
        4. GENERACIÓN DE INFORMES:
        • Crear diferentes tipos de informes
        • Exportar en múltiples formatos
        • Enviar por email automáticamente
        """
        
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            wrap=tk.WORD,
            padx=15,
            pady=15
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', tutoriales_text.strip())
        text_widget.config(state='disabled')
    
    def crear_info_contacto(self, parent):
        """Crear la sección de información de contacto"""
        contacto_text = """
        📞 SOPORTE Y CONTACTO
        
        DESARROLLADOR PRINCIPAL:
        • Nombre: Carlos Andrés Lorenzo Marro
        • Cargo: Responsable de Seguridad Informática
        • Especialidad: Ciberseguridad y Auditoría
        • Email: klorenzo29@nauta.cu
        
        SOPORTE TÉCNICO:
        • Horario: Lunes a Viernes 8:00-17:00
        • Respuesta: 24-48 horas hábiles
        
        LICENCIA Y TÉRMINOS:
        • Tipo: Software Profesional
        • Uso: Autorizado en sistemas propios
        
        ⚠️ AVISO LEGAL:
        Esta herramienta está diseñada para uso
        ético en auditorías de seguridad autorizadas.
        El uso indebido puede tener consecuencias
        legales. Use responsablemente.
        
        © 2026 Carlos Andrés Lorenzo Marro
        Todos los derechos reservados
        """
        
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            wrap=tk.WORD,
            padx=15,
            pady=15
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', contacto_text.strip())
        text_widget.config(state='disabled')
    
    def salir_app(self):
        """Salir de la aplicación"""
        if messagebox.askyesno("Salir", "¿Está seguro que desea salir?"):
            self.monitoreo_auto.detener()
            self.root.quit()
    
    # ===========================================
    # FUNCIONES DE ESCANEO
    # ===========================================
    
    def ejecutar_escaneo_red(self):
        """Ejecutar escaneo de red"""
        threading.Thread(target=self._ejecutar_escaneo_red_thread, daemon=True).start()
    
    def _ejecutar_escaneo_red_thread(self):
        """Hilo para ejecutar escaneo de red"""
        try:
            rango = self.rango_ip.get()
            self.estado_label.config(text="⏳ ESCANEANDO...", fg=COLORES['alerta'])
            self.result_text.config(state='normal')
            self.result_text.delete('1.0', tk.END)
            self.result_text.insert('1.0', f"Iniciando escaneo de {rango}...\n")
            
            # Ejecutar escaneo
            resultados = self.escaner_red.escaneo_completo(rango)
            
            # Mostrar resultados
            self.mostrar_resultados_en_texto(resultados)
            
            # Guardar resultados
            self.escaner_red.guardar_resultados(resultados)
            
            # Enviar alerta
            hosts = len(resultados.get("hosts", []))
            self.sistema_alertas.nueva_alerta('info', 
                f'Escaneo completado: {hosts} hosts encontrados en {rango}')
            
            self.estado_label.config(text="● ACTIVO", fg=COLORES['exito'])
            self.result_text.config(state='disabled')
            
        except Exception as e:
            error_msg = f"Error en escaneo: {str(e)}"
            self.result_text.insert(tk.END, f"\n{error_msg}")
            messagebox.showerror("Error", error_msg)
            self.estado_label.config(text="● ERROR", fg=COLORES['peligro'])
    
    def mostrar_resultados_en_texto(self, resultados):
        """Mostrar resultados en el área de texto"""
        self.result_text.insert(tk.END, "\n" + "="*50 + "\n")
        self.result_text.insert(tk.END, "RESULTADOS DEL ESCANEO\n")
        self.result_text.insert(tk.END, "="*50 + "\n\n")
        
        hosts = resultados.get('hosts', [])
        self.result_text.insert(tk.END, f"Hosts encontrados: {len(hosts)}\n\n")
        
        for host in hosts:
            self.result_text.insert(tk.END, f"IP: {host.get('ip', 'N/A')}\n")
            self.result_text.insert(tk.END, f"Hostname: {host.get('hostname', 'N/A')}\n")
            self.result_text.insert(tk.END, f"Sistema: {host.get('sistema', 'N/A')}\n")
            
            puertos = host.get('puertos_abiertos', [])
            if puertos:
                self.result_text.insert(tk.END, f"Puertos abiertos: {', '.join(map(str, puertos))}\n")
            else:
                self.result_text.insert(tk.END, "Puertos abiertos: Ninguno\n")
            
            self.result_text.insert(tk.END, f"Riesgo: {host.get('riesgo', 'Desconocido')}\n")
            self.result_text.insert(tk.END, "-"*30 + "\n")
    
    def mostrar_ultimo_escaneo(self):
        """Mostrar último escaneo guardado"""
        try:
            if os.path.exists("ultimo_escaneo.json"):
                with open("ultimo_escaneo.json", 'r') as f:
                    resultados = json.load(f)
                
                self.mostrar_resultados_escaneo_detallado(resultados)
            else:
                messagebox.showinfo("Información", "No hay escaneos previos guardados")
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando último escaneo: {str(e)}")
    
    def mostrar_resultados_escaneo_detallado(self, resultados):
        """Mostrar resultados detallados en ventana"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados Detallados")
        ventana.geometry("800x600")
        ventana.configure(bg=COLORES['fondo'])
        
        notebook = ttk.Notebook(ventana)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Pestaña de resumen
        resumen_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self._crear_resumen_escaneo(resumen_frame, resultados)
        notebook.add(resumen_frame, text="📊 Resumen")
        
        # Pestaña de hosts
        hosts_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self._crear_tabla_hosts(hosts_frame, resultados.get('hosts', []))
        notebook.add(hosts_frame, text="🖥️ Hosts")
        
        # Pestaña de vulnerabilidades
        vuln_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self._crear_tabla_vulnerabilidades(vuln_frame, resultados.get('vulnerabilidades', []))
        notebook.add(vuln_frame, text="💀 Vulnerabilidades")
        
        # Pestaña de recomendaciones
        rec_frame = tk.Frame(notebook, bg=COLORES['fondo'])
        self._crear_recomendaciones(rec_frame, resultados.get('recomendaciones', []))
        notebook.add(rec_frame, text="💡 Recomendaciones")
    
    def _crear_resumen_escaneo(self, parent, resultados):
        """Crear resumen del escaneo"""
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        resumen = f"""
        RESUMEN DEL ESCANEO
        {'='*50}
        
        Fecha: {resultados.get('fecha', 'N/A')}
        Rango escaneado: {resultados.get('rango', 'N/A')}
        Total de hosts: {len(resultados.get('hosts', []))}
        
        DISTRIBUCIÓN DE RIESGO:
        {'-'*30}
        """
        
        hosts = resultados.get('hosts', [])
        riesgo_alto = sum(1 for h in hosts if h.get('riesgo') == 'Alto')
        riesgo_medio = sum(1 for h in hosts if h.get('riesgo') == 'Medio')
        riesgo_bajo = sum(1 for h in hosts if h.get('riesgo') == 'Bajo')
        
        resumen += f"Alto: {riesgo_alto} hosts\n"
        resumen += f"Medio: {riesgo_medio} hosts\n"
        resumen += f"Bajo: {riesgo_bajo} hosts\n\n"
        
        resumen += f"Vulnerabilidades encontradas: {len(resultados.get('vulnerabilidades', []))}\n"
        
        text_widget.insert('1.0', resumen)
        text_widget.config(state='disabled')
    
    def _crear_tabla_hosts(self, parent, hosts):
        """Crear tabla de hosts"""
        # Treeview para mostrar hosts
        tree_frame = tk.Frame(parent, bg=COLORES['fondo'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('IP', 'Hostname', 'Sistema', 'Puertos', 'Riesgo')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Agregar datos
        for host in hosts:
            puertos = host.get('puertos_abiertos', [])
            puertos_str = ', '.join(map(str, puertos[:3]))
            if len(puertos) > 3:
                puertos_str += f" (+{len(puertos)-3})"
            
            tree.insert('', 'end', values=(
                host.get('ip', ''),
                host.get('hostname', ''),
                host.get('sistema', ''),
                puertos_str,
                host.get('riesgo', '')
            ))
    
    def _crear_tabla_vulnerabilidades(self, parent, vulnerabilidades):
        """Crear tabla de vulnerabilidades"""
        if not vulnerabilidades:
            tk.Label(
                parent,
                text="No se encontraron vulnerabilidades",
                bg=COLORES['fondo'],
                fg=COLORES['texto_secundario']
            ).pack(pady=50)
            return
        
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        for vuln in vulnerabilidades:
            text_widget.insert(tk.END, f"🔴 {vuln.get('nombre', 'Vulnerabilidad')}\n")
            text_widget.insert(tk.END, f"   Host: {vuln.get('host', 'N/A')}\n")
            text_widget.insert(tk.END, f"   Riesgo: {vuln.get('riesgo', 'Alto')}\n")
            text_widget.insert(tk.END, f"   Descripción: {vuln.get('descripcion', '')}\n")
            text_widget.insert(tk.END, f"   Recomendación: {vuln.get('recomendacion', '')}\n")
            text_widget.insert(tk.END, "-"*50 + "\n")
        
        text_widget.config(state='disabled')
    
    def _crear_recomendaciones(self, parent, recomendaciones):
        """Crear lista de recomendaciones"""
        text_widget = scrolledtext.ScrolledText(
            parent,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        if not recomendaciones:
            recomendaciones = [
                "1. Implementar firewall en todos los hosts",
                "2. Actualizar sistemas operativos y software",
                "3. Cambiar contraseñas por defecto",
                "4. Cerrar puertos innecesarios",
                "5. Implementar monitoreo de red"
            ]
        
        for i, rec in enumerate(recomendaciones, 1):
            text_widget.insert(tk.END, f"{i}. {rec}\n")
        
        text_widget.config(state='disabled')
    
    def mostrar_historial_escaneos(self):
        """Mostrar historial de escaneos"""
        try:
            if os.path.exists("logs/escaneos.log"):
                with open("logs/escaneos.log", 'r') as f:
                    historial = f.read()
                
                ventana = tk.Toplevel(self.root)
                ventana.title("Historial de Escaneos")
                ventana.geometry("600x400")
                ventana.configure(bg=COLORES['fondo'])
                
                text_widget = scrolledtext.ScrolledText(
                    ventana,
                    bg=COLORES['panel'],
                    fg=COLORES['texto'],
                    font=('Consolas', 9),
                    wrap=tk.WORD
                )
                text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                text_widget.insert('1.0', historial)
                text_widget.config(state='disabled')
                
            else:
                messagebox.showinfo("Información", "No hay historial de escaneos")
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando historial: {str(e)}")
    
    # ===========================================
    # FUNCIONES DE AUTO-ESCANEO
    # ===========================================
    
    def activar_auto_escaneo(self):
        """Activar escaneo automático"""
        try:
            self.guardar_config_escaneo()
            self.monitoreo_auto.activar_auto_escaneo(
                self.rango_ip.get(),
                self.hora_escaneo.get(),
                self.email_reporte.get()
            )
            self.estado_auto_label.config(text="Estado: ACTIVO", fg=COLORES['exito'])
            messagebox.showinfo("Éxito", "Auto-escaneo activado correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error activando auto-escaneo: {str(e)}")
    
    def desactivar_auto_escaneo(self):
        """Desactivar escaneo automático"""
        self.monitoreo_auto.desactivar_auto_escaneo()
        self.estado_auto_label.config(text="Estado: INACTIVO", fg=COLORES['peligro'])
        messagebox.showinfo("Éxito", "Auto-escaneo desactivado")
    
    def programar_escaneo_unico(self):
        """Programar escaneo único"""
        try:
            fecha_hora = f"{self.fecha_escanear.get()} {self.hora_escanear.get()}"
            self.monitoreo_auto.programar_escaneo_unico(
                fecha_hora,
                self.rango_ip.get(),
                self.email_reporte.get()
            )
            messagebox.showinfo("Éxito", f"Escaneo programado para {fecha_hora}")
        except Exception as e:
            messagebox.showerror("Error", f"Error programando escaneo: {str(e)}")
    
    def probar_envio_email(self):
        """Probar envío de email"""
        try:
            email = self.email_reporte.get()
            if not email:
                messagebox.showwarning("Advertencia", "Ingrese un email primero")
                return
            
            self.reportes_manager.enviar_email_prueba(email)
            messagebox.showinfo("Éxito", "Email de prueba enviado")
        except Exception as e:
            messagebox.showerror("Error", f"Error enviando email: {str(e)}")
    
    # ===========================================
    # FUNCIONES DE CONFIGURACIÓN
    # ===========================================
    
    def guardar_config_escaneo(self):
        """Guardar configuración de escaneo"""
        try:
            self.config['rango_ip'] = self.rango_ip.get()
            self.config['hora_escaneo'] = self.hora_escaneo.get()
            self.config['email_reporte'] = self.email_reporte.get()
            
            self.config_manager.guardar_config()
            
            messagebox.showinfo("Éxito", "Configuración guardada")
            self.estado_label.config(text="● CONFIGURADO", fg=COLORES['exito'])
            
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando: {str(e)}")
    
    def guardar_configuracion(self):
        """Guardar configuración general"""
        try:
            self.config['empresa'] = self.nombre_empresa.get()
            self.config['departamento'] = self.departamento.get()
            self.config['responsable'] = self.responsable.get()
            self.config['cargo'] = self.cargo.get()
            self.config['inicio_windows'] = self.inicio_windows.get()
            
            self.config_manager.guardar_config()
            
            messagebox.showinfo("Éxito", "✅ Configuración guardada")
            self.estado_label.config(text="● CONFIGURADO", fg=COLORES['exito'])
            
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando: {str(e)}")
    
    def configurar_inicio_windows(self):
        """Configurar inicio automático con Windows"""
        try:
            if self.inicio_windows.get():
                self.config_manager.set_startup_enabled(True)
                messagebox.showinfo("Éxito", "Aplicación configurada para iniciar con Windows")
            else:
                self.config_manager.set_startup_enabled(False)
                messagebox.showinfo("Éxito", "Inicio automático desactivado")
        except Exception as e:
            messagebox.showerror("Error", f"Error configurando inicio: {str(e)}")
    
    # ===========================================
    # FUNCIONES DE ESCANEO RÁPIDO
    # ===========================================
    
    def escanear_antivirus(self):
        """Escaneo de antivirus"""
        contenido = self.escaner_red.escanear_antivirus()
        self.mostrar_resultado("🔍 ESCANEO ANTIVIRUS", contenido)
    
    def verificar_firewall(self):
        """Verificar firewall"""
        contenido = self.escaner_red.verificar_firewall()
        self.mostrar_resultado("🔥 ESTADO FIREWALL", contenido)
    
    def inventario_software(self):
        """Inventario de software"""
        contenido = self.escaner_red.inventario_software()
        self.mostrar_resultado("📦 SOFTWARE INSTALADO", contenido)
    
    def verificar_contrasenas(self):
        """Verificar contraseñas"""
        contenido = self.escaner_red.verificar_contrasenas()
        self.mostrar_resultado("🔐 CONTRASEÑAS DÉBILES", contenido)
    
    def verificar_conexiones(self):
        """Verificar conexiones"""
        contenido = self.escaner_red.verificar_conexiones()
        self.mostrar_resultado("📡 CONEXIONES ACTIVAS", contenido)
    
    def verificar_configuracion(self):
        """Verificar configuración"""
        contenido = self.escaner_red.verificar_configuracion()
        self.mostrar_resultado("⚙️ CONFIGURACIÓN SISTEMA", contenido)
    
    # ===========================================
    # FUNCIONES DE PROTECCIÓN
    # ===========================================
    
    def cifrar_archivos(self):
        """Cifrar archivos"""
        contenido = [
            "="*70,
            "🔒 CIFRADO DE ARCHIVOS",
            "="*70,
            "",
            "OPCIONES DISPONIBLES:",
            "-"*40,
            "1. Cifrado AES-256 (Recomendado)",
            "2. Cifrado de carpetas específicas",
            "3. Cifrado de disco completo",
            "",
            "RECOMENDACIONES:",
            "-"*40,
            "• Usar AES-256 para datos sensibles",
            "• Realizar backup antes de cifrar",
            "• Documentar procedimientos de recuperación"
        ]
        self.mostrar_resultado("🔒 CIFRAR ARCHIVOS", contenido)
    
    def configurar_firewall(self):
        """Configurar firewall"""
        contenido = [
            "="*70,
            "🛡️ CONFIGURACIÓN DE FIREWALL",
            "="*70,
            "",
            "CONFIGURACIONES RECOMENDADAS:",
            "-"*40,
            "1. Bloquear todos los puertos excepto los esenciales",
            "2. Habilitar registro de eventos de firewall",
            "3. Configurar reglas por aplicación",
            "4. Monitoreo en tiempo real"
        ]
        self.mostrar_resultado("🛡️ CONFIGURAR FIREWALL", contenido)
    
    def configurar_politicas(self):
        """Configurar políticas"""
        contenido = [
            "="*70,
            "📝 POLÍTICAS DE SEGURIDAD",
            "="*70,
            "",
            "POLÍTICAS RECOMENDADAS:",
            "-"*40,
            "1. Política de Contraseñas:",
            "   • Longitud mínima: 12 caracteres",
            "   • Complejidad requerida",
            "   • Cambio cada 90 días",
            "",
            "2. Política de Acceso:",
            "   • Principio de mínimo privilegio",
            "   • Autenticación de dos factores",
            "   • Registro de accesos"
        ]
        self.mostrar_resultado("📝 POLÍTICAS SEGURIDAD", contenido)
    
    def bloquear_puertos(self):
        """Bloquear puertos"""
        contenido = [
            "="*70,
            "🚫 BLOQUEO DE PUERTOS",
            "="*70,
            "",
            "PUERTOS PELIGROSOS A BLOQUEAR:",
            "-"*40,
            "🔴 Puerto 135 (RPC) - Vulnerabilidades conocidas",
            "🔴 Puerto 139 (NetBIOS) - Obsoleto e inseguro",
            "🔴 Puerto 445 (SMB) - Ataques de ransomware",
            "🔴 Puerto 23 (Telnet) - Sin cifrado"
        ]
        self.mostrar_resultado("🚫 BLOQUEAR PUERTOS", contenido)
    
    def gestion_usuarios(self):
        """Gestión de usuarios"""
        contenido = [
            "="*70,
            "👤 GESTIÓN DE USUARIOS",
            "="*70,
            "",
            "BUENAS PRÁCTICAS:",
            "-"*40,
            "1. Crear cuentas con privilegios mínimos",
            "2. Deshabilitar cuentas por defecto",
            "3. Implementar grupos de seguridad",
            "4. Revisar periódicamente miembros de grupos",
            "5. Eliminar cuentas de empleados que salen"
        ]
        self.mostrar_resultado("👤 GESTIÓN USUARIOS", contenido)
    
    def configurar_backup(self):
        """Configurar backup"""
        contenido = [
            "="*70,
            "💾 BACKUP AUTOMÁTICO",
            "="*70,
            "",
            "ESTRATEGIA DE BACKUP 3-2-1:",
            "-"*40,
            "• 3 copias de los datos",
            "• 2 tipos de almacenamiento diferentes",
            "• 1 copia fuera del sitio",
            "",
            "PROGRAMACIÓN RECOMENDADA:",
            "-"*40,
            "• Diario: Datos críticos (incremental)",
            "• Semanal: Datos importantes (completo)",
            "• Mensual: Todo el sistema (completo)"
        ]
        self.mostrar_resultado("💾 BACKUP AUTOMÁTICO", contenido)
    
    # ===========================================
    # FUNCIONES DE UTILIDAD
    # ===========================================
    
    def obtener_ip(self):
        """Obtener dirección IP"""
        try:
            hostname = socket.gethostname()
            return socket.gethostbyname(hostname)
        except:
            return "No disponible"
    
    def verificar_alertas_iniciales(self):
        """Verificar alertas iniciales"""
        threading.Thread(target=self._verificar_alertas_iniciales_thread, daemon=True).start()
    
    def _verificar_alertas_iniciales_thread(self):
        """Hilo para verificar alertas iniciales"""
        try:
            # Verificar puertos peligrosos
            puertos_peligrosos = [135, 139, 445, 3389]
            
            for puerto in puertos_peligrosos:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                resultado = sock.connect_ex(('127.0.0.1', puerto))
                sock.close()
                
                if resultado == 0:
                    self.sistema_alertas.nueva_alerta(
                        'danger',
                        f'Puerto peligroso {puerto} está abierto'
                    )
            
            # Verificar firewall
            try:
                import subprocess
                result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                      capture_output=True, text=True, shell=True)
                if "OFF" in result.stdout:
                    self.sistema_alertas.nueva_alerta(
                        'warning',
                        'Firewall de Windows está desactivado'
                    )
            except:
                pass
            
            # Verificar actualizaciones
            if platform.system() == "Windows":
                try:
                    import subprocess
                    result = subprocess.run(['wmic', 'qfe', 'list', 'brief'], 
                                          capture_output=True, text=True, shell=True)
                    if "Security Update" in result.stdout:
                        self.sistema_alertas.nueva_alerta(
                            'warning',
                            'Actualizaciones de seguridad pendientes'
                        )
                except:
                    pass
                    
        except Exception as e:
            print(f"Error verificando alertas: {e}")
    
    def actualizar_sistema(self):
        """Actualizar información del sistema"""
        try:
            # Actualizar métricas si estamos en dashboard
            if self.titulo_label.cget("text") == "📊 DASHBOARD INTERACTIVO":
                if self.metric_vars:
                    cpu_percent = psutil.cpu_percent(interval=0.1)
                    if 'cpu' in self.metric_vars:
                        self.metric_vars['cpu'].set(f"{cpu_percent:.0f}%")
                    
                    mem = psutil.virtual_memory()
                    if 'ram' in self.metric_vars:
                        self.metric_vars['ram'].set(f"{mem.percent:.0f}%")
                    
                    try:
                        if platform.system() == "Windows":
                            disk = psutil.disk_usage('C:\\')
                        else:
                            disk = psutil.disk_usage('/')
                        
                        if 'disk' in self.metric_vars:
                            self.metric_vars['disk'].set(f"{disk.percent:.0f}%")
                    except:
                        if 'disk' in self.metric_vars:
                            self.metric_vars['disk'].set("N/A")
                    
                    net_io = psutil.net_io_counters()
                    upload = net_io.bytes_sent // 1024
                    download = net_io.bytes_recv // 1024
                    if 'net' in self.metric_vars:
                        self.metric_vars['net'].set(f"↑{upload}K ↓{download}K")
                    
                    # Actualizar barras de progreso
                    if hasattr(self, 'progress_bars'):
                        for key, bar in self.progress_bars.items():
                            try:
                                if bar and bar.winfo_exists():
                                    if key == 'cpu':
                                        width = max(1, int(120 * cpu_percent / 100))
                                    elif key == 'ram':
                                        width = max(1, int(120 * mem.percent / 100))
                                    elif key == 'disk':
                                        try:
                                            if platform.system() == "Windows":
                                                disk = psutil.disk_usage('C:\\')
                                            else:
                                                disk = psutil.disk_usage('/')
                                            width = max(1, int(120 * disk.percent / 100))
                                        except:
                                            width = 30
                                    else:
                                        width = 30
                                    
                                    bar.config(width=width)
                            except:
                                pass
                    
                    # Actualizar gráficos
                    self.actualizar_graficos()
            
            # Actualizar hora
            if hasattr(self, 'hora_label'):
                self.hora_label.config(text=datetime.now().strftime("%H:%M:%S"))
            
        except Exception as e:
            print(f"Error en actualización: {e}")
        
        # Programar próxima actualización
        self.root.after(2000, self.actualizar_sistema)
    
    def mostrar_resultado(self, titulo, contenido):
        """Mostrar resultados en ventana emergente"""
        ventana = tk.Toplevel(self.root)
        ventana.title(titulo)
        ventana.geometry("600x500")
        ventana.configure(bg=COLORES['fondo'])
        
        main_frame = tk.Frame(ventana, bg=COLORES['fondo'], padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(
            main_frame,
            text=titulo,
            bg=COLORES['fondo'],
            fg=COLORES['acento'],
            font=('Consolas', 14, 'bold')
        ).pack(pady=(0, 10))
        
        text_frame = tk.Frame(main_frame, bg=COLORES['panel'])
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=10
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        for linea in contenido:
            text_widget.insert(tk.END, linea + "\n")
        
        text_widget.config(state='disabled')
        
        # Botones
        btn_frame = tk.Frame(main_frame, bg=COLORES['fondo'], pady=10)
        btn_frame.pack(fill=tk.X)
        
        tk.Button(
            btn_frame,
            text="💾 GUARDAR",
            command=lambda: self.guardar_resultado(titulo, contenido),
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=15,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="📧 ENVIAR",
            command=lambda: self.enviar_resultado(titulo, contenido),
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=15,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="❌ CERRAR",
            command=ventana.destroy,
            bg=COLORES['peligro'],
            fg=COLORES['fondo'],
            font=('Consolas', 9, 'bold'),
            relief='flat',
            padx=15,
            pady=8
        ).pack(side=tk.RIGHT, padx=5)
    
    def guardar_resultado(self, titulo, contenido):
        """Guardar resultado como archivo"""
        try:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre = f"{titulo.replace(' ', '_')}_{fecha}.txt"
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=nombre
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    for linea in contenido:
                        f.write(linea + "\n")
                
                messagebox.showinfo("Éxito", f"✅ Guardado en:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando: {str(e)}")
    
    def enviar_resultado(self, titulo, contenido):
        """Enviar resultado por email"""
        try:
            email = self.email_reporte.get()
            if not email:
                messagebox.showwarning("Advertencia", "Configure un email en Auto-Escaneo primero")
                return
            
            # Crear archivo temporal
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_file = f"temp_{titulo}_{fecha}.txt"
            
            with open(temp_file, 'w', encoding='utf-8') as f:
                for linea in contenido:
                    f.write(linea + "\n")
            
            # Enviar email
            self.reportes_manager.enviar_archivo_email(temp_file, email, titulo)
            
            # Eliminar temporal
            os.remove(temp_file)
            
            messagebox.showinfo("Éxito", f"Informe enviado a {email}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error enviando: {str(e)}")