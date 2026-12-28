#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANIA v5.0 π - HUMANA COMPLETA
Sistema de Chat Integral con Personalidad, IA Local y Entrenamiento Documental
Creado por: Carlos Lorenzo Marros
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import os
import sys
import threading
from datetime import datetime
from pathlib import Path

# Importar sistemas
from enhanced_ania import EnhancedAniaChat, AniaDemoMode
from chat_system import ChatSystem
from chat_window import ChatWindow
from document_trainer import DocumentTrainer

class AniaV5Application:
    """Aplicación principal de Ania v5.0"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🤖 Ania v5.0 π - HUMANA COMPLETA")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1a1a2e')
        
        # Sistemas
        self.chat_system = None
        self.ania_assistant = None
        self.document_trainer = None
        self.chat_window = None
        
        # Estado
        self.json_loaded = False
        self.model_loaded = False
        self.documents_trained = 0
        
        # Configuración
        self.config_path = Path("ania_config.json")
        self.data_path = Path("ania_data.json")
        
        # Inicializar
        self.setup_ui()
        self.load_systems()
        
    def setup_ui(self):
        """Configurar interfaz principal"""
        # Header con personalidad
        self.create_header()
        
        # Panel principal
        main_panel = tk.Frame(self.root, bg='#1a1a2e')
        main_panel.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Panel izquierdo - Estado y Personalidad
        self.create_left_panel(main_panel)
        
        # Panel derecho - Chat y Acciones
        self.create_right_panel(main_panel)
        
        # Barra de estado inferior
        self.create_status_bar()
        
    def create_header(self):
        """Crear header con personalidad de Ania"""
        header = tk.Frame(self.root, bg='#16213e', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Logo/Título
        title_label = tk.Label(
            header,
            text="🤖 Ania v5.0 π",
            font=("Arial", 24, "bold"),
            fg='#e94560',
            bg='#16213e'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        # Subtítulo
        subtitle = tk.Label(
            header,
            text="HUMANA COMPLETA | 312+ Intenciones | Entrenamiento Documental",
            font=("Arial", 10),
            fg='#0f3460',
            bg='#16213e'
        )
        subtitle.pack(side=tk.LEFT, pady=35)
        
        # Botones rápidos
        btn_frame = tk.Frame(header, bg='#16213e')
        btn_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Button(
            btn_frame, text="📊 Stats", command=self.show_stats,
            bg='#e94560', fg='white', font=("Arial", 9, "bold")
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame, text="💬 Chat", command=self.open_chat_window,
            bg='#0f3460', fg='white', font=("Arial", 9, "bold")
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame, text="⚙️ Config", command=self.show_config,
            bg='#16213e', fg='white', font=("Arial", 9, "bold"),
            relief=tk.RAISED
        ).pack(side=tk.LEFT, padx=5)
        
    def create_left_panel(self, parent):
        """Panel izquierdo - Estado y Personalidad"""
        left_panel = tk.Frame(parent, bg='#16213e', width=350)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Sección: Estado del Sistema
        status_frame = tk.LabelFrame(
            left_panel, text="📊 Estado del Sistema",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#16213e', padx=10, pady=10
        )
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.status_labels = {}
        statuses = [
            ("JSON Cargado", "json_status"),
            ("Modelo IA", "model_status"),
            ("Documentos", "doc_status"),
            ("Usuario", "user_status")
        ]
        
        for label_text, key in statuses:
            frame = tk.Frame(status_frame, bg='#16213e')
            frame.pack(fill=tk.X, pady=3)
            
            tk.Label(
                frame, text=f"{label_text}:",
                font=("Arial", 9), fg='#a0a0a0', bg='#16213e'
            ).pack(side=tk.LEFT)
            
            self.status_labels[key] = tk.Label(
                frame, text="❌ No",
                font=("Arial", 9, "bold"), fg='#e94560', bg='#16213e'
            )
            self.status_labels[key].pack(side=tk.RIGHT)
        
        # Sección: Personalidad de Ania
        personality_frame = tk.LabelFrame(
            left_panel, text="👤 Personalidad de Ania",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#16213e', padx=10, pady=10
        )
        personality_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        personality_info = [
            ("Nombre:", "Ania"),
            ("Edad:", "20 años"),
            ("MBTI:", "ENFP-T"),
            ("Intereses:", "Anime, Café, Zombies"),
            ("Frase:", "¡Waku waku!")
        ]
        
        for label, value in personality_info:
            frame = tk.Frame(personality_frame, bg='#16213e')
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(
                frame, text=label,
                font=("Arial", 9, "bold"), fg='#0f3460', bg='#16213e'
            ).pack(side=tk.LEFT)
            
            tk.Label(
                frame, text=value,
                font=("Arial", 9), fg='#e94560', bg='#16213e'
            ).pack(side=tk.LEFT)
        
        # Sección: Acciones Rápidas
        actions_frame = tk.LabelFrame(
            left_panel, text="⚡ Acciones Rápidas",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#16213e', padx=10, pady=10
        )
        actions_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(
            actions_frame, text="📂 Cargar JSON",
            command=self.load_json_config,
            bg='#0f3460', fg='white', font=("Arial", 10),
            width=20, pady=5
        ).pack(pady=5)
        
        tk.Button(
            actions_frame, text="🤖 Cargar Modelo GGUF",
            command=self.load_gguf_model,
            bg='#e94560', fg='white', font=("Arial", 10),
            width=20, pady=5
        ).pack(pady=5)
        
        tk.Button(
            actions_frame, text="📚 Entrenar Documentos",
            command=self.train_documents,
            bg='#16213e', fg='white', font=("Arial", 10),
            width=20, pady=5, relief=tk.RAISED
        ).pack(pady=5)
        
    def create_right_panel(self, parent):
        """Panel derecho - Chat y Vista Previa"""
        right_panel = tk.Frame(parent, bg='#1a1a2e')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Pestañas
        notebook = ttk.Notebook(right_panel)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Pestaña 1: Chat en Vivo
        chat_tab = tk.Frame(notebook, bg='#1a1a2e')
        notebook.add(chat_tab, text="💬 Chat en Vivo")
        self.create_chat_preview(chat_tab)
        
        # Pestaña 2: Documentos Entrenados
        docs_tab = tk.Frame(notebook, bg='#1a1a2e')
        notebook.add(docs_tab, text="📚 Documentos")
        self.create_documents_view(docs_tab)
        
        # Pestaña 3: Estadísticas
        stats_tab = tk.Frame(notebook, bg='#1a1a2e')
        notebook.add(stats_tab, text="📈 Estadísticas")
        self.create_stats_view(stats_tab)
        
    def create_chat_preview(self, parent):
        """Vista previa del chat"""
        preview_frame = tk.LabelFrame(
            parent, text="💬 Vista Previa del Chat",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#1a1a2e', padx=10, pady=10
        )
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Área de mensajes
        self.chat_preview = tk.Text(
            preview_frame,
            height=20,
            font=("Arial", 10),
            bg='#16213e',
            fg='#ecf0f1',
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.chat_preview.pack(fill=tk.BOTH, expand=True)
        
        # Entrada rápida
        input_frame = tk.Frame(preview_frame, bg='#1a1a2e')
        input_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.quick_input = tk.Entry(
            input_frame,
            font=("Arial", 10),
            bg='#16213e',
            fg='#ecf0f1',
            insertbackground='white'
        )
        self.quick_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.quick_input.bind("<Return>", lambda e: self.send_quick_message())
        
        tk.Button(
            input_frame, text="Enviar",
            command=self.send_quick_message,
            bg='#e94560', fg='white', font=("Arial", 10, "bold")
        ).pack(side=tk.RIGHT)
        
    def create_documents_view(self, parent):
        """Vista de documentos entrenados"""
        docs_frame = tk.LabelFrame(
            parent, text="📚 Documentos Entrenados",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#1a1a2e', padx=10, pady=10
        )
        docs_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Lista de documentos
        self.doc_listbox = tk.Listbox(
            docs_frame,
            font=("Arial", 10),
            bg='#16213e',
            fg='#ecf0f1',
            selectbackground='#e94560',
            selectforeground='white'
        )
        self.doc_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Botones
        btn_frame = tk.Frame(docs_frame, bg='#1a1a2e')
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(
            btn_frame, text="➕ Agregar",
            command=self.train_documents,
            bg='#0f3460', fg='white', font=("Arial", 10)
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame, text="🗑️ Eliminar",
            command=self.remove_document,
            bg='#e94560', fg='white', font=("Arial", 10)
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame, text="📊 Ver Datos",
            command=self.view_document_data,
            bg='#16213e', fg='white', font=("Arial", 10),
            relief=tk.RAISED
        ).pack(side=tk.LEFT, padx=5)
        
    def create_stats_view(self, parent):
        """Vista de estadísticas"""
        stats_frame = tk.LabelFrame(
            parent, text="📈 Estadísticas del Sistema",
            font=("Arial", 11, "bold"), fg='#e94560',
            bg='#1a1a2e', padx=10, pady=10
        )
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas para gráficos simples
        self.stats_canvas = tk.Canvas(
            stats_frame,
            bg='#16213e',
            height=300
        )
        self.stats_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Texto de estadísticas
        self.stats_text = tk.Text(
            stats_frame,
            height=10,
            font=("Arial", 9),
            bg='#16213e',
            fg='#ecf0f1',
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.stats_text.pack(fill=tk.X, pady=(10, 0))
        
    def create_status_bar(self):
        """Barra de estado inferior"""
        status_bar = tk.Frame(self.root, bg='#0f3460', height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)
        
        self.status_message = tk.Label(
            status_bar,
            text="🟢 Sistema listo | JSON: No cargado | Modelo: No cargado",
            font=("Arial", 9),
            fg='#ecf0f1',
            bg='#0f3460',
            anchor='w'
        )
        self.status_message.pack(fill=tk.X, padx=10)
        
    def load_systems(self):
        """Cargar todos los sistemas"""
        self.update_status("🔄 Inicializando sistemas...")
        
        # Cargar ChatSystem con JSON
        try:
            self.chat_system = ChatSystem(str(self.data_path))
            self.json_loaded = True
            self.update_status_label("json_status", "✅ Sí", "#27ae60")
            self.update_status("✅ Sistema de chat cargado")
        except Exception as e:
            self.update_status(f"⚠️ Error cargando chat: {e}")
        
        # Inicializar DocumentTrainer
        try:
            self.document_trainer = DocumentTrainer()
            self.update_status_label("doc_status", "✅ Listo", "#27ae60")
        except Exception as e:
            self.update_status(f"⚠️ Error con trainer: {e}")
            
    def load_json_config(self):
        """Cargar configuración JSON"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar JSON de Configuración",
            filetypes=[("Archivos JSON", "*.json"), ("Todos", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # Validar estructura
                if 'metadata' in config and 'entrenamiento' in config:
                    self.config_path = Path(file_path)
                    self.update_status_label("json_status", "✅ Cargado", "#27ae60")
                    self.update_status(f"✅ JSON cargado: {config['metadata'].get('version', 'N/A')}")
                    
                    # Actualizar stats
                    self.update_stats_view(config)
                else:
                    messagebox.showerror("Error", "JSON inválido. Falta estructura requerida.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar el JSON: {e}")
                
    def load_gguf_model(self):
        """Cargar modelo GGUF"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar Modelo GGUF",
            filetypes=[("Modelos GGUF", "*.gguf"), ("Todos", "*.*")]
        )
        
        if file_path:
            def load_thread():
                try:
                    self.update_status("🔄 Cargando modelo GGUF...")
                    self.ania_assistant = EnhancedAniaChat(file_path)
                    
                    if self.ania_assistant.llm:
                        self.model_loaded = True
                        self.root.after(0, lambda: self.update_status_label("model_status", "✅ Cargado", "#27ae60"))
                        self.root.after(0, lambda: self.update_status("✅ Modelo GGUF cargado exitosamente"))
                    else:
                        self.root.after(0, lambda: self.update_status_label("model_status", "❌ Error", "#e94560"))
                        self.root.after(0, lambda: self.update_status("❌ Error cargando modelo"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(f"❌ Error: {e}"))
            
            threading.Thread(target=load_thread, daemon=True).start()
            
    def train_documents(self):
        """Entrenar desde documentos"""
        file_types = [
            ("Documentos PDF", "*.pdf"),
            ("Documentos Word", "*.doc *.docx"),
            ("Excel", "*.xls *.xlsx"),
            ("Todos", "*.pdf *.doc *.docx *.xls *.xlsx")
        ]
        
        files = filedialog.askopenfilenames(
            title="Seleccionar Documentos para Entrenar",
            filetypes=file_types
        )
        
        if files:
            def train_thread():
                try:
                    self.update_status("🔄 Procesando documentos...")
                    
                    for file_path in files:
                        result = self.document_trainer.process_document(file_path)
                        
                        if result['success']:
                            self.documents_trained += 1
                            self.root.after(0, lambda fp=file_path: self.doc_listbox.insert(
                                tk.END, f"✅ {os.path.basename(fp)}"
                            ))
                    
                    # Extraer patrones y respuestas
                    patterns = self.document_trainer.extract_patterns()
                    
                    if patterns:
                        # Añadir al chat_system
                        for pattern_data in patterns:
                            self.chat_system.add_custom_response(
                                pattern_data['tag'],
                                pattern_data['patterns'],
                                pattern_data['responses']
                            )
                    
                    self.root.after(0, lambda: self.update_status(
                        f"✅ {len(files)} documentos procesados. {len(patterns)} patrones extraídos."
                    ))
                    
                except Exception as e:
                    self.root.after(0, lambda: self.update_status(f"❌ Error: {e}"))
            
            threading.Thread(target=train_thread, daemon=True).start()
            
    def send_quick_message(self):
        """Enviar mensaje rápido desde vista previa"""
        message = self.quick_input.get().strip()
        
        if not message:
            return
        
        # Limpiar entrada
        self.quick_input.delete(0, tk.END)
        
        # Mostrar mensaje usuario
        self.chat_preview.config(state=tk.NORMAL)
        self.chat_preview.insert(tk.END, f"\n👤 Tú: {message}\n")
        
        # Generar respuesta
        def response_thread():
            try:
                if self.model_loaded and self.ania_assistant:
                    response = self.ania_assistant.generate_response(message)
                else:
                    response = self.chat_system.buscar_respuesta(message)
                
                self.root.after(0, lambda: self.chat_preview.insert(tk.END, f"🤖 Ania: {response}\n"))
                self.root.after(0, lambda: self.chat_preview.see(tk.END))
            except Exception as e:
                self.root.after(0, lambda: self.chat_preview.insert(tk.END, f"⚠️ Error: {e}\n"))
            
            self.root.after(0, lambda: self.chat_preview.config(state=tk.DISABLED))
        
        threading.Thread(target=response_thread, daemon=True).start()
        
    def open_chat_window(self):
        """Abrir ventana de chat completa"""
        if self.chat_window is None or not self.chat_window.window.winfo_exists():
            self.chat_window = ChatWindow(
                self.root,
                self.chat_system,
                level_system=None,
                diary_system=None
            )
            
            # Si hay modelo cargado, conectar
            if self.model_loaded and self.ania_assistant:
                self.chat_window.ania_assistant = self.ania_assistant
                self.chat_window.gguf_model = self.ania_assistant.model_path
                self.chat_window.is_model_loaded = True
                
    def show_stats(self):
        """Mostrar estadísticas completas"""
        if self.chat_system:
            stats = self.chat_system.get_statistics()
            
            stats_window = tk.Toplevel(self.root)
            stats_window.title("📊 Estadísticas Completas")
            stats_window.geometry("600x500")
            stats_window.configure(bg='#1a1a2e')
            
            text = tk.Text(
                stats_window,
                font=("Arial", 10),
                bg='#16213e',
                fg='#ecf0f1',
                wrap=tk.WORD
            )
            text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            stats_content = f"""
            ════════════════════════════════════════
            📊 ESTADÍSTICAS DEL SISTEMA ANIA v5.0
            ════════════════════════════════════════
            
            🔹 Total Intenciones: {stats['total_intenciones']}
            🔹 Total Respuestas: {stats['total_respuestas']}
            🔹 Total Patrones: {stats['total_patrones']}
            🔹 Mensajes en Historial: {stats['historial_mensajes']}
            🔹 Usuario: {stats['nombre_usuario'] or 'No registrado'}
            🔹 Última Interacción: {stats['ultima_interaccion']}
            
            🔸 Temas Recientes: {', '.join(stats['temas_recientes'])}
            
            ════════════════════════════════════════
            📚 DOCUMENTOS ENTRENADOS: {self.documents_trained}
            🤖 MODELO IA: {'Cargado' if self.model_loaded else 'No cargado'}
            ════════════════════════════════════════
            """
            
            text.insert(tk.END, stats_content)
            text.config(state=tk.DISABLED)
            
    def update_status(self, message):
        """Actualizar mensaje de estado"""
        self.status_message.config(text=message)
        
    def update_status_label(self, key, text, color):
        """Actualizar etiqueta de estado específica"""
        if key in self.status_labels:
            self.status_labels[key].config(text=text, fg=color)
            
    def update_stats_view(self, config):
        """Actualizar vista de estadísticas con config JSON"""
        if 'metadata' in config and 'contadores' in config['metadata']:
            counters = config['metadata']['contadores']
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            
            stats_content = f"""
📊 ESTADÍSTICAS DEL JSON CARGADO

✅ Total Respuestas: {counters.get('total_respuestas', 0)}
✅ Patrones Totales: {counters.get('patrones_totales', 0)}
✅ Intentos Entrenados: {counters.get('intentos_totales', 0)}
✅ Archivos Cargados: {counters.get('archivos_cargados', 0)}

📝 Versión: {config['metadata'].get('version', 'N/A')}
📅 Actualización: {config['metadata'].get('fecha_actualizacion', 'N/A')}
👤 Creado por: {config['metadata'].get('creado_por', 'N/A')}
            """
            
            self.stats_text.insert(tk.END, stats_content)
            self.stats_text.config(state=tk.DISABLED)
            
    def remove_document(self):
        """Eliminar documento seleccionado"""
        selection = self.doc_listbox.curselection()
        if selection:
            self.doc_listbox.delete(selection)
            self.documents_trained -= 1
            
    def view_document_data(self):
        """Ver datos extraídos de documentos"""
        if self.document_trainer:
            data = self.document_trainer.get_training_data()
            
            data_window = tk.Toplevel(self.root)
            data_window.title("📚 Datos Extraídos de Documentos")
            data_window.geometry("700x500")
            data_window.configure(bg='#1a1a2e')
            
            text = tk.Text(
                data_window,
                font=("Arial", 10),
                bg='#16213e',
                fg='#ecf0f1',
                wrap=tk.WORD
            )
            text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            text.insert(tk.END, json.dumps(data, indent=2, ensure_ascii=False))
            text.config(state=tk.DISABLED)
            
    def show_config(self):
        """Mostrar configuración"""
        messagebox.showinfo(
            "⚙️ Configuración",
            "Configuración del sistema:\n\n"
            "• JSON: ania_data.json\n"
            "• Modelo: Carpeta models/\n"
            "• Documentos: Carpeta documents/\n\n"
            "Para cambiar configuración, edita los archivos directamente."
        )
        
    def run(self):
        """Ejecutar aplicación"""
        self.root.mainloop()


# Punto de entrada principal
if __name__ == "__main__":
    app = AniaV5Application()
    app.run()