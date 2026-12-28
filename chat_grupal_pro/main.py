# main.py
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import queue
from datetime import datetime
import os
import sys

# Importar módulos del core
from core.personajes import PERSONAJES, PERSONAJES_DEFAULT
from core.motor_ia import MotorIA
from core.memoria import MemoriaChat

# Configuración de apariencia
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
import cpuinfo
info = cpuinfo.get_cpu_info()
print(f"CPU: {info['brand_raw']}")
print(f"AVX: {info.get('flags', [])}")
print(f"AVX2: {'avx2' in info.get('flags', [])}")

class MensajeChat(ctk.CTkFrame):
    """Widget para mostrar un mensaje individual"""
    
    def __init__(self, master, personaje, contenido, es_usuario=False, **kwargs):
        super().__init__(master, **kwargs)
        
        self.es_usuario = es_usuario
        self.personaje = personaje
        
        # Configurar colores
        if es_usuario:
            bg_color = "#2C3E50"
            text_color = "#ECF0F1"
        else:
            info = PERSONAJES.get(personaje, {"color": "#3498DB", "emoji": "🤖"})
            bg_color = info["color"]
            text_color = "#FFFFFF"
        
        self.configure(fg_color=bg_color, corner_radius=15)
        
        # Label del personaje
        if not es_usuario:
            emoji = PERSONAJES.get(personaje, {"emoji": "🤖"})["emoji"]
            self.label_personaje = ctk.CTkLabel(
                self, 
                text=f"{emoji} {personaje}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#FFFFFF"
            )
            self.label_personaje.pack(anchor="w", padx=10, pady=(5, 0))
        
        # Contenido del mensaje
        self.label_contenido = ctk.CTkLabel(
            self,
            text=contenido,
            font=ctk.CTkFont(size=13),
            text_color=text_color,
            wraplength=450,
            justify="left"
        )
        self.label_contenido.pack(anchor="w", padx=10, pady=5)
        
        # Timestamp
        timestamp = datetime.now().strftime("%H:%M")
        self.label_time = ctk.CTkLabel(
            self,
            text=timestamp,
            font=ctk.CTkFont(size=10),
            text_color="#BDC3C7"
        )
        self.label_time.pack(anchor="e" if es_usuario else "w", padx=10, pady=(0, 5))


class ChatGrupalGUI(ctk.CTk):
    """Ventana principal del chat grupal"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de ventana
        self.title("🤖 Chat Grupal Pro - Carlos Virtual (GGUF)")
        self.geometry("1200x700")
        self.minsize(900, 600)
        
        # Variables
        self.personajes_activos = {}
        self.historial_grupo = []
        self.sesion_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.cola_mensajes = queue.Queue()
        self.respuestas_pendientes = 0
        
        # Inicializar componentes
        self.memoria = MemoriaChat()
        self.motor_ia = MotorIA()
        
        # Configurar UI
        self._configurar_ui()
        
        # Activar personajes por defecto
        for pid in PERSONAJES_DEFAULT:
            self.activar_personaje(pid)
        
        # Iniciar procesamiento de cola
        self._procesar_cola_mensajes()
        
        # Verificar modelo
        self._verificar_modelo()
    
    def _configurar_ui(self):
        """Configurar la interfaz de usuario"""
        
        # Grid configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # === PANEL LATERAL IZQUIERDO (Personajes) ===
        self.panel_lateral = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.panel_lateral.grid(row=0, column=0, sticky="ns")
        self.panel_lateral.grid_propagate(False)
        
        # Título
        self.label_titulo = ctk.CTkLabel(
            self.panel_lateral,
            text="🎭 PERSONAJES",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.label_titulo.pack(pady=15)
        
        # Scrollable frame para personajes
        self.scroll_personajes = ctk.CTkScrollableFrame(self.panel_lateral, width=230)
        self.scroll_personajes.pack(fill="both", expand=True, padx=10)
        
        # Botones de personajes
        self._crear_botones_personajes()
        
        # Panel de estadísticas
        self.panel_stats = ctk.CTkFrame(self.panel_lateral, corner_radius=10)
        self.panel_stats.pack(fill="x", padx=10, pady=10)
        
        self.label_stats = ctk.CTkLabel(
            self.panel_stats,
            text="📊 Estadísticas",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_stats.pack(pady=5)
        
        self.label_stats_valor = ctk.CTkLabel(
            self.panel_stats,
            text="0 mensajes",
            font=ctk.CTkFont(size=12)
        )
        self.label_stats_valor.pack(pady=5)
        
        # Botón actualizar stats
        self.btn_actualizar_stats = ctk.CTkButton(
            self.panel_stats,
            text="Actualizar",
            command=self._actualizar_estadisticas,
            width=150
        )
        self.btn_actualizar_stats.pack(pady=5)
        
        # === PANEL CENTRAL (Chat) ===
        self.panel_central = ctk.CTkFrame(self, corner_radius=0)
        self.panel_central.grid(row=0, column=1, sticky="nsew")
        self.panel_central.grid_columnconfigure(0, weight=1)
        self.panel_central.grid_rowconfigure(0, weight=1)
        
        # Área de chat (scrollable)
        self.scroll_chat = ctk.CTkScrollableFrame(self.panel_central, corner_radius=0)
        self.scroll_chat.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # === PANEL INFERIOR (Input) ===
        self.panel_input = ctk.CTkFrame(self.panel_central, height=80, corner_radius=0)
        self.panel_input.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        self.panel_input.grid_propagate(False)
        
        # Selector de personaje
        self.selector_personaje = ctk.CTkComboBox(
            self.panel_input,
            values=["📢 Todos"] + [f"@{p}" for p in self.personajes_activos.keys()],
            width=150,
            command=self._cambiar_personaje_selector
        )
        self.selector_personaje.set("📢 Todos")
        self.selector_personaje.pack(side="left", padx=5, pady=10)
        
        # Campo de texto
        self.entry_mensaje = ctk.CTkEntry(
            self.panel_input,
            placeholder_text="Escribe tu mensaje aquí...",
            height=40
        )
        self.entry_mensaje.pack(side="left", fill="x", expand=True, padx=5, pady=10)
        self.entry_mensaje.bind("<Return>", lambda e: self._enviar_mensaje())
        
        # Botón enviar
        self.btn_enviar = ctk.CTkButton(
            self.panel_input,
            text="📤 Enviar",
            command=self._enviar_mensaje,
            width=100,
            height=40
        )
        self.btn_enviar.pack(side="left", padx=5, pady=10)
        
        # === PANEL LATERAL DERECHO (Acciones) ===
        self.panel_derecho = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.panel_derecho.grid(row=0, column=2, sticky="ns")
        self.panel_derecho.grid_propagate(False)
        
        # Título
        self.label_acciones = ctk.CTkLabel(
            self.panel_derecho,
            text="⚙️ ACCIONES",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.label_acciones.pack(pady=15)
        
        # Botones de acción
        self.btn_exportar = ctk.CTkButton(
            self.panel_derecho,
            text="💾 Exportar",
            command=self._exportar_historial,
            width=180
        )
        self.btn_exportar.pack(pady=5)
        
        self.btn_limpiar = ctk.CTkButton(
            self.panel_derecho,
            text="🗑️ Limpiar Chat",
            command=self._limpiar_chat,
            width=180,
            fg_color="#E74C3C"
        )
        self.btn_limpiar.pack(pady=5)
        
        self.btn_estadisticas = ctk.CTkButton(
            self.panel_derecho,
            text="📈 Ver Stats",
            command=self._mostrar_estadisticas,
            width=180
        )
        self.btn_estadisticas.pack(pady=5)
        
        self.btn_modelo = ctk.CTkButton(
            self.panel_derecho,
            text="🤖 Info Modelo",
            command=self._mostrar_info_modelo,
            width=180
        )
        self.btn_modelo.pack(pady=5)
        
        # Separador
        ctk.CTkLabel(self.panel_derecho, text="─" * 20).pack(pady=10)
        
        # Estado del modelo
        self.label_estado = ctk.CTkLabel(
            self.panel_derecho,
            text="🟡 Verificando...",
            font=ctk.CTkFont(size=11)
        )
        self.label_estado.pack(pady=5)
        
        # Modelo actual
        self.label_modelo = ctk.CTkLabel(
            self.panel_derecho,
            text=f"Modelo: {self.motor_ia.modelo_path}",
            font=ctk.CTkFont(size=10),
            wraplength=180
        )
        self.label_modelo.pack(pady=5)
    
    def _crear_botones_personajes(self):
        """Crear botones para cada personaje"""
        # Limpiar primero
        for widget in self.scroll_personajes.winfo_children():
            widget.destroy()
        
        for pid, info in PERSONAJES.items():
            frame = ctk.CTkFrame(self.scroll_personajes, corner_radius=8)
            frame.pack(fill="x", pady=3, padx=5)
            
            # Checkbox de activación
            checkbox_var = tk.BooleanVar(value=pid in self.personajes_activos)
            checkbox = ctk.CTkCheckBox(
                frame,
                text=f"{info['emoji']} {info['nombre']}",
                variable=checkbox_var,
                command=lambda p=pid: self._toggle_personaje(p),
                onvalue=True,
                offvalue=False
            )
            checkbox.pack(anchor="w", padx=5, pady=5)
            
            # Descripción pequeña
            label_desc = ctk.CTkLabel(
                frame,
                text=info["descripcion"][:40] + "...",
                font=ctk.CTkFont(size=10),
                text_color="#95A5A6"
            )
            label_desc.pack(anchor="w", padx=5, pady=(0, 5))
    
    def _toggle_personaje(self, personaje_id):
        """Activar/desactivar personaje"""
        if personaje_id in self.personajes_activos:
            self.desactivar_personaje(personaje_id)
        else:
            self.activar_personaje(personaje_id)
        
        # Actualizar selector
        valores = ["📢 Todos"] + [f"@{p}" for p in self.personajes_activos.keys()]
        self.selector_personaje.configure(values=valores)
        
        # Actualizar botones
        self._crear_botones_personajes()
    
    def activar_personaje(self, personaje_id: str):
        """Activar un personaje"""
        if personaje_id not in PERSONAJES:
            return
        
        if personaje_id in self.personajes_activos:
            return
        
        self.personajes_activos[personaje_id] = {
            "historial": [],
            "contexto": self.memoria.obtener_contexto_personaje(personaje_id)
        }
        
        # Mensaje de bienvenida
        self._agregar_mensaje_chat(
            personaje_id,
            f"¡{PERSONAJES[personaje_id]['emoji']} {PERSONAJES[personaje_id]['nombre']} activado!",
            es_usuario=False
        )
    
    def desactivar_personaje(self, personaje_id: str):
        """Desactivar un personaje"""
        if personaje_id not in self.personajes_activos:
            return
        
        del self.personajes_activos[personaje_id]
        
        self._agregar_mensaje_chat(
            personaje_id,
            f"🔻 {PERSONAJES[personaje_id]['nombre']} desactivado",
            es_usuario=False
        )
    
    def _agregar_mensaje_chat(self, personaje, contenido, es_usuario=False):
        """Agregar mensaje al área de chat"""
        mensaje_widget = MensajeChat(
            self.scroll_chat,
            personaje=personaje,
            contenido=contenido,
            es_usuario=es_usuario
        )
        mensaje_widget.pack(fill="x", padx=5, pady=3)
        
        # Auto-scroll al final
        self.scroll_chat._scrollbar.set(1.0, 1.0)
        
        # Guardar en historial
        self.historial_grupo.append({
            "personaje": personaje,
            "contenido": contenido,
            "timestamp": datetime.now().isoformat(),
            "tipo": "usuario" if es_usuario else "personaje"
        })
        
        # Guardar en memoria
        self.memoria.guardar_mensaje(
            personaje,
            contenido,
            "usuario" if es_usuario else "personaje",
            self.sesion_id
        )
    
    def _enviar_mensaje(self):
        """Enviar mensaje del usuario"""
        mensaje = self.entry_mensaje.get().strip()
        
        if not mensaje:
            return
        
        # Verificar modelo cargado
        if not self.motor_ia.modelo_cargado:
            messagebox.showerror(
                "Modelo No Cargado",
                "El modelo IA no está cargado.\n\n"
                "1. Descarga un modelo GGUF\n"
                "2. Guárdalo en la carpeta 'modelos/'\n"
                "3. Reinicia la aplicación"
            )
            return
        
        # Mostrar mensaje del usuario
        self._agregar_mensaje_chat("Tú", mensaje, es_usuario=True)
        
        # Limpiar entrada
        self.entry_mensaje.delete(0, "end")
        
        # Obtener personaje seleccionado
        seleccion = self.selector_personaje.get()
        
        # Contar respuestas pendientes
        if seleccion == "📢 Todos":
            self.respuestas_pendientes = len(self.personajes_activos)
        else:
            self.respuestas_pendientes = 1
        
        # Deshabilitar botón mientras procesa
        self.btn_enviar.configure(state="disabled", text="⏳...")
        
        if seleccion == "📢 Todos":
            # Todos los personajes activos responden
            for pid in self.personajes_activos.keys():
                self.cola_mensajes.put((pid, mensaje))
        else:
            # Personaje específico
            pid = seleccion.replace("@", "")
            if pid in self.personajes_activos:
                self.cola_mensajes.put((pid, mensaje))
            else:
                self._agregar_mensaje_chat("Sistema", f"⚠️ {pid} no está activo")
                self.btn_enviar.configure(state="normal", text="📤 Enviar")
    
    def _procesar_cola_mensajes(self):
        """Procesar mensajes en segundo plano"""
        try:
            while True:
                pid, mensaje = self.cola_mensajes.get_nowait()
                
                # Procesar en thread separado
                thread = threading.Thread(
                    target=self._generar_respuesta,
                    args=(pid, mensaje)
                )
                thread.daemon = True
                thread.start()
                
        except queue.Empty:
            pass
        
        # Reintentar en 100ms
        self.after(100, self._procesar_cola_mensajes)
    
    def _generar_respuesta(self, personaje_id: str, mensaje_usuario: str):
        """Generar respuesta de IA (en thread separado)"""
        info = PERSONAJES[personaje_id]
        historial = self.personajes_activos[personaje_id]["historial"]
        
        # Generar respuesta
        respuesta = self.motor_ia.generar_respuesta(
            prompt_sistema=info["prompt_sistema"],
            historial=historial,
            mensaje_usuario=mensaje_usuario,
            contexto_grupo=self.historial_grupo[-10:] if len(self.personajes_activos) > 1 else None
        )
        
        # Actualizar historial local
        historial.append({"role": "user", "content": mensaje_usuario})
        historial.append({"role": "assistant", "content": respuesta})
        
        # Mantener historial limitado
        if len(historial) > 20:
            historial = historial[-20:]
        
        # Poner respuesta en cola para UI
        self.cola_mensajes_ui.put((personaje_id, respuesta))
    
    def _procesar_respuestas_ui(self):
        """Mostrar respuestas en la UI"""
        try:
            while True:
                pid, respuesta = self.cola_mensajes_ui.get_nowait()
                self._agregar_mensaje_chat(pid, respuesta, es_usuario=False)
                
                self.respuestas_pendientes -= 1
                if self.respuestas_pendientes <= 0:
                    self.btn_enviar.configure(state="normal", text="📤 Enviar")
        except queue.Empty:
            pass
        
        self.after(100, self._procesar_respuestas_ui)
    
    def _verificar_modelo(self):
        """Verificar si el modelo está disponible"""
        if self.motor_ia.modelo_cargado:
            self.label_estado.configure(text="🟢 Modelo Cargado", text_color="#2ECC71")
            info = self.motor_ia.info_modelo()
            self.label_modelo.configure(text=f"Tamaño: {info.get('tamaño', 'N/A')}")
        else:
            self.label_estado.configure(text="🔴 Modelo No Cargado", text_color="#E74C3C")
            
            # Mostrar mensaje de ayuda solo una vez
            self.after(1000, self._mostrar_ayuda_modelo)
    
    def _mostrar_ayuda_modelo(self):
        """Mostrar ayuda para descargar modelo"""
        ayuda_text = """
╔═══════════════════════════════════════════════════════════╗
║  💡 CÓMO DESCARGAR EL MODELO GGUF                         ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  Opción 1 (Recomendado - Phi-3 Mini):                    ║
║  https://huggingface.co/bartowski/Phi-3-mini-4k-instruct-GGUF/resolve/main/Phi-3-mini-4k-instruct.Q4_K_M.gguf
║                                                           ║
║  Opción 2 (Llama-3.2-3B):                                ║
║  https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/llama-3.2-3b.Q4_K_M.gguf
║                                                           ║
║  PASOS:                                                   ║
║  1. Copia el enlace en tu navegador                      ║
║  2. Descarga el archivo .gguf (2-4 GB)                   ║
║  3. Guárdalo en: d:\\Karlos\\Python\\chat_grupal\\V-2\\modelos\\
║  4. Reinicia esta aplicación                             ║
║                                                           ║
║  💡 Si no tienes HuggingFace, usa:                       ║
║  https://gghuggingface.app/                              ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """
        print(ayuda_text)
    
    def _actualizar_estadisticas(self):
        """Actualizar estadísticas"""
        stats = self.memoria.obtener_estadisticas()
        self.label_stats_valor.configure(text=f"{stats['total_mensajes']} mensajes")
    
    def _mostrar_estadisticas(self):
        """Mostrar ventana de estadísticas"""
        stats = self.memoria.obtener_estadisticas()
        
        ventana = ctk.CTkToplevel(self)
        ventana.title("📈 Estadísticas")
        ventana.geometry("400x300")
        
        texto_stats = (
            f"📊 ESTADÍSTICAS DE USO\n\n"
            f"Total Mensajes: {stats['total_mensajes']}\n\n"
            f"Última Actividad: {stats['ultima_actividad'] or 'N/A'}\n\n"
            f"📋 Por Personaje:\n" + 
            "\n".join([f"  • {k}: {v}" for k, v in stats['por_personaje'].items()])
        )
        
        label = ctk.CTkLabel(
            ventana,
            text=texto_stats,
            justify="left",
            font=ctk.CTkFont(size=12)
        )
        label.pack(pady=20, padx=20)
    
    def _mostrar_info_modelo(self):
        """Mostrar información del modelo"""
        info = self.motor_ia.info_modelo()
        
        ventana = ctk.CTkToplevel(self)
        ventana.title("🤖 Información del Modelo")
        ventana.geometry("450x250")
        
        texto_info = (
            f"🤖 INFORMACIÓN DEL MODELO\n\n"
            f"Estado: {info['estado']}\n"
            f"Ubicación: {info['path']}\n"
            f"Tamaño: {info.get('tamaño', 'N/A')}\n\n"
            f"💡 Para cambiar de modelo:\n"
            f"   1. Descarga otro .gguf\n"
            f"   2. Edita core/motor_ia.py\n"
            f"   3. Cambia: modelo_path='modelos/tu_modelo.gguf'"
        )
        
        label = ctk.CTkLabel(
            ventana,
            text=texto_info,
            justify="left",
            font=ctk.CTkFont(size=11)
        )
        label.pack(pady=20, padx=20)
    
    def _exportar_historial(self):
        """Exportar historial a JSON"""
        archivo = self.memoria.exportar_historial_json()
        messagebox.showinfo("Exportado", f"Historial guardado en:\n{archivo}")
    
    def _limpiar_chat(self):
        """Limpiar chat actual"""
        if messagebox.askyesno("Confirmar", "¿Limpiar todo el historial de esta sesión?"):
            self.memoria.limpiar_historial(self.sesion_id)
            
            # Limpiar UI
            for widget in self.scroll_chat.winfo_children():
                widget.destroy()
            
            self.historial_grupo = []
            
            for pid in self.personajes_activos.keys():
                self.personajes_activos[pid]["historial"] = []
            
            self._agregar_mensaje_chat("Sistema", "🗑️ Chat limpiado")
    
    def _cambiar_personaje_selector(self, valor):
        """Cambiar personaje del selector"""
        pass
    
    def run(self):
        """Iniciar aplicación"""
        self.cola_mensajes_ui = queue.Queue()
        self._procesar_respuestas_ui()
        self.mainloop()


# === PUNTO DE ENTRADA ===
if __name__ == "__main__":
    app = ChatGrupalGUI()
    app.run()