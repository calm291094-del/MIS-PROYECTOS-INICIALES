#!/usr/bin/env python3
"""
ANIA GGUF - Asistente Inteligente Avanzado
Versión 5.0 - Android/PC con Modelo GGUF y API en línea
Carga JSON desde múltiples rutas
"""

# ==============================================
# CONFIGURACIÓN INICIAL PARA ANDROID
# ==============================================

import os
import sys
import json
import threading
import time
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Any, Tuple
import hashlib
import subprocess

# Configuración para Android (solución del error de Kivy)
try:
    os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'
    os.environ['KIVY_WINDOW'] = 'sdl2'
except:
    pass

# ==============================================
# IMPORTACIONES DE KIVY
# ==============================================

# Configuración antes de importar Kivy
from kivy.config import Config
Config.set('graphics', 'multisamples', '0')
Config.set('graphics', 'width', '400')
Config.set('graphics', 'height', '700')
Config.set('graphics', 'resizable', '0')
Config.set('input', 'mouse', 'mouse,multitouch_on_demand')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.core.window import Window
from kivy.clock import Clock, mainthread
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.graphics import Color, Rectangle
from kivy.uix.image import Image
from kivy.core.audio import SoundLoader
from kivy.logger import Logger
from kivy.metrics import dp

# ==============================================
# BÚSQUEDA DE ARCHIVO JSON EN MÚLTIPLES RUTAS
# ==============================================

def buscar_archivo_json(nombre_archivo="config.json"):
    """
    Busca el archivo JSON en múltiples rutas:
    1. Raíz del programa
    2. Carpeta knowledge_base
    3. Ruta personalizable (variable de entorno ANIA_CONFIG_PATH)
    """
    rutas_busqueda = []
    
    # 1. Raíz del programa
    rutas_busqueda.append(Path.cwd() / nombre_archivo)
    
    # 2. Carpeta knowledge_base
    rutas_busqueda.append(Path.cwd() / "knowledge_base" / nombre_archivo)
    
    # 3. Directorio del script actual
    if getattr(sys, 'frozen', False):
        script_dir = Path(sys.executable).parent
    else:
        script_dir = Path(__file__).parent
    
    rutas_busqueda.append(script_dir / nombre_archivo)
    rutas_busqueda.append(script_dir / "knowledge_base" / nombre_archivo)
    
    # 4. Ruta personalizable desde variable de entorno
    ruta_personalizada = os.environ.get('ANIA_CONFIG_PATH')
    if ruta_personalizada:
        rutas_busqueda.append(Path(ruta_personalizada) / nombre_archivo)
    
    # 5. Rutas comunes en Android
    rutas_busqueda.append(Path("/storage/emulated/0") / nombre_archivo)
    rutas_busqueda.append(Path("/storage/emulated/0") / "Documents" / nombre_archivo)
    
    # Buscar archivo en las rutas
    for ruta in rutas_busqueda:
        if ruta.exists():
            print(f"📁 Archivo JSON encontrado en: {ruta}")
            return ruta
    
    # Si no se encuentra, crear uno en la ruta actual
    ruta_default = Path.cwd() / nombre_archivo
    config_default = {
        "nombre": "Ania",
        "version": "5.0",
        "modelo_local": "tinyllama-1.1b-chat-v1.0.Q2_K.gguf",
        "api_online": "openai",
        "api_key": "",
        "recordatorios": [],
        "tareas": [],
        "configuraciones": {
            "sonido": True,
            "notificaciones": True,
            "tema": "oscuro"
        }
    }
    
    try:
        with open(ruta_default, 'w', encoding='utf-8') as f:
            json.dump(config_default, f, indent=2, ensure_ascii=False)
        print(f"📄 Archivo JSON creado en: {ruta_default}")
        return ruta_default
    except Exception as e:
        print(f"❌ Error al crear archivo JSON: {e}")
        return None

# ==============================================
# GESTIÓN DE MODELOS - GGUF LOCAL Y API EN LÍNEA
# ==============================================

class GestorModelos:
    def __init__(self):
        self.modelo_local = None
        self.modelo_online = None
        self.usar_online = False
        self.internet_disponible = False
        
    def verificar_internet(self):
        """Verifica si hay conexión a internet"""
        try:
            requests.get("https://www.google.com", timeout=3)
            self.internet_disponible = True
            return True
        except:
            self.internet_disponible = False
            return False
    
    def cargar_modelo_local(self, ruta_modelo):
        """Carga el modelo GGUF local"""
        try:
            # Intenta importar llama-cpp-python
            try:
                from llama_cpp import Llama
                
                # Verificar si el archivo existe
                if not Path(ruta_modelo).exists():
                    print(f"❌ Modelo no encontrado: {ruta_modelo}")
                    return None
                
                print(f"🚀 Cargando modelo GGUF: {ruta_modelo}")
                
                # Configuración optimizada para Android/móviles
                self.modelo_local = Llama(
                    model_path=ruta_modelo,
                    n_ctx=512,  # Contexto reducido para móviles
                    n_threads=2,  # Menos hilos para Android
                    n_gpu_layers=0,  # 0 para CPU en Android
                    verbose=False
                )
                print("✅ Modelo GGUF cargado exitosamente")
                return self.modelo_local
                
            except ImportError:
                print("⚠️  llama-cpp-python no está instalado. Usando modo simulado.")
                # Modo simulado para desarrollo
                self.modelo_local = "modo_simulado"
                return self.modelo_local
                
        except Exception as e:
            print(f"❌ Error al cargar modelo GGUF: {e}")
            return None
    
    def usar_api_online(self, api_type="openai", api_key="", mensaje=""):
        """Usa API en línea cuando hay internet disponible"""
        if not self.verificar_internet():
            return "❌ Sin conexión a internet. Usando modelo local..."
        
        try:
            if api_type == "openai":
                return self._openai_api(api_key, mensaje)
            elif api_type == "ollama":
                return self._ollama_api(mensaje)
            elif api_type == "openhermes":
                return self._openhermes_api(mensaje)
            else:
                return "⚠️  Tipo de API no soportado"
                
        except Exception as e:
            return f"❌ Error en API: {str(e)}"
    
    def _openai_api(self, api_key, mensaje):
        """API de OpenAI (necesita API key)"""
        if not api_key:
            return "❌ Se necesita API key para OpenAI"
        
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": mensaje}],
                "max_tokens": 150
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                return f"❌ Error API: {response.status_code}"
                
        except Exception as e:
            return f"❌ Error conexión: {str(e)}"
    
    def _ollama_api(self, mensaje):
        """API local de Ollama (gratuita)"""
        try:
            data = {
                "model": "llama2",
                "prompt": mensaje,
                "stream": False
            }
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"❌ Ollama no disponible. Código: {response.status_code}"
                
        except:
            return "❌ Ollama no está corriendo en localhost:11434"
    
    def _openhermes_api(self, mensaje):
        """API de OpenHermes (alternativa gratuita)"""
        try:
            # Usando Hugging Face Inference API (gratuita con límites)
            API_URL = "https://api-inference.huggingface.co/models/teknium/OpenHermes-2.5-Mistral-7B"
            headers = {"Authorization": "Bearer hf_xxxxxxxxxxxxxxxxxxxx"}  # Necesitas token
            
            payload = {
                "inputs": mensaje,
                "parameters": {"max_new_tokens": 100}
            }
            
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                return response.json()[0]['generated_text']
            else:
                return f"❌ Error OpenHermes: {response.status_code}"
                
        except Exception as e:
            return f"❌ Error OpenHermes: {str(e)}"
    
    def generar_respuesta(self, mensaje, usar_online=None, config=None):
        """Genera respuesta usando modelo local o API online"""
        if usar_online is None:
            usar_online = self.usar_online
        
        # Si se solicita online y hay internet
        if usar_online and self.verificar_internet():
            if config and 'api_key' in config:
                return self.usar_api_online(
                    config.get('api_online', 'openai'),
                    config.get('api_key', ''),
                    mensaje
                )
        
        # Usar modelo local
        if self.modelo_local:
            try:
                if self.modelo_local == "modo_simulado":
                    # Respuesta simulada para desarrollo
                    respuestas_simuladas = [
                        f"Entendí: {mensaje}. Como modelo local, te recomiendo...",
                        f"Has dicho: '{mensaje}'. Basándome en mis conocimientos...",
                        f"Interesante pregunta sobre '{mensaje}'. Desde mi perspectiva..."
                    ]
                    return respuestas_simuladas[hash(mensaje) % 3]
                
                # Modelo GGUF real
                output = self.modelo_local(
                    f"Pregunta: {mensaje}\nRespuesta:",
                    max_tokens=100,
                    temperature=0.7,
                    stop=["\n", "Pregunta:", "Usuario:"]
                )
                
                return output['choices'][0]['text'].strip()
                
            except Exception as e:
                return f"❌ Error en modelo local: {str(e)}"
        
        return "⚠️  No hay modelo disponible. Configura uno local o activa internet para usar API."

# ==============================================
# INTERFAZ GRÁFICA MEJORADA
# ==============================================

# Colores en formato hexadecimal (compatible con Android)
COLORS = {
    'bg': '#1e1e2e',
    'fg': '#cdd6f4',
    'primary': '#89b4fa',
    'secondary': '#cba6f7',
    'accent': '#f38ba8',
    'green': '#a6e3a1',
    'yellow': '#f9e2af',
    'red': '#f38ba8'
}

def get_color_from_hex(hex_color):
    """Convierte color hexadecimal a valores RGBA para Kivy"""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 8:  # Incluye alpha
        return tuple(int(hex_color[i:i+2], 16)/255.0 for i in (0, 2, 4, 6))
    else:  # Sin alpha, asumimos 100% opaco
        return tuple(int(hex_color[i:i+2], 16)/255.0 for i in (0, 2, 4)) + (1.0,)

class AniaChatLabel(Label):
    """Label personalizado para mensajes del chat"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = get_color_from_hex(COLORS['fg'])
        self.font_size = dp(14)
        self.size_hint_y = None
        self.height = dp(40)
        self.padding = (dp(10), dp(5))
        self.valign = 'middle'
        self.halign = 'left'
        self.markup = True
        self.text_size = (Window.width - dp(40), None)

class AniaGGUFApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.config_data = None
        self.gestor_modelos = GestorModelos()
        self.ruta_json = None
        self.cargar_configuracion()
        
    def cargar_configuracion(self):
        """Carga la configuración desde JSON"""
        self.ruta_json = buscar_archivo_json()
        
        if self.ruta_json and self.ruta_json.exists():
            try:
                with open(self.ruta_json, 'r', encoding='utf-8') as f:
                    self.config_data = json.load(f)
                print("✅ Configuración cargada exitosamente")
                
                # Cargar modelo local si está configurado
                if 'modelo_local' in self.config_data:
                    ruta_modelo = Path("models") / self.config_data['modelo_local']
                    self.gestor_modelos.cargar_modelo_local(str(ruta_modelo))
                    
            except Exception as e:
                print(f"❌ Error al cargar configuración: {e}")
                self.config_data = {}
        else:
            self.config_data = {}
    
    def guardar_configuracion(self):
        """Guarda la configuración en JSON"""
        if self.ruta_json:
            try:
                with open(self.ruta_json, 'w', encoding='utf-8') as f:
                    json.dump(self.config_data, f, indent=2, ensure_ascii=False)
                print("✅ Configuración guardada")
                return True
            except Exception as e:
                print(f"❌ Error al guardar configuración: {e}")
                return False
        return False
    
    def build(self):
        """Construye la interfaz gráfica - SOLUCIÓN PARA ERROR ANDROID"""
        # SOLUCIÓN: No usar Window.clearcolor aquí
        # Se configurará después de que la ventana esté creada
        
        # Layout principal
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Fondo personalizado
        with layout.canvas.before:
            Color(*get_color_from_hex(COLORS['bg']))
            self.rect = Rectangle(size=layout.size, pos=layout.pos)
        
        def update_rect(instance, value):
            self.rect.size = instance.size
            self.rect.pos = instance.pos
        
        layout.bind(size=update_rect, pos=update_rect)
        
        # Barra superior
        top_bar = BoxLayout(size_hint=(1, 0.1))
        title = Label(
            text='[b]🧠 ANIA GGUF v5.0[/b]',
            markup=True,
            color=get_color_from_hex(COLORS['primary']),
            font_size=dp(18)
        )
        top_bar.add_widget(title)
        
        # Botón de estado de conexión
        self.btn_conexion = Button(
            text='🌐 Offline',
            size_hint=(0.3, 1),
            background_color=get_color_from_hex(COLORS['red']),
            color=get_color_from_hex(COLORS['fg'])
        )
        self.btn_conexion.bind(on_press=self.verificar_conexion)
        top_bar.add_widget(self.btn_conexion)
        
        layout.add_widget(top_bar)
        
        # Área de chat
        self.chat_scroll = ScrollView(size_hint=(1, 0.7))
        self.chat_layout = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.chat_layout.bind(minimum_height=self.chat_layout.setter('height'))
        self.chat_scroll.add_widget(self.chat_layout)
        layout.add_widget(self.chat_scroll)
        
        # Área de entrada
        input_layout = BoxLayout(size_hint=(1, 0.15), spacing=10)
        
        self.input_text = TextInput(
            hint_text='Escribe tu mensaje aquí...',
            multiline=False,
            size_hint=(0.7, 1),
            background_color=get_color_from_hex('#313244'),
            foreground_color=get_color_from_hex(COLORS['fg']),
            cursor_color=get_color_from_hex(COLORS['primary']),
            font_size=dp(14),
            padding=(dp(10), dp(10))
        )
        self.input_text.bind(on_text_validate=self.enviar_mensaje)
        
        btn_enviar = Button(
            text='➤',
            size_hint=(0.15, 1),
            background_color=get_color_from_hex(COLORS['primary']),
            color=get_color_from_hex(COLORS['bg'])
        )
        btn_enviar.bind(on_press=lambda x: self.enviar_mensaje())
        
        btn_config = Button(
            text='⚙',
            size_hint=(0.15, 1),
            background_color=get_color_from_hex(COLORS['secondary']),
            color=get_color_from_hex(COLORS['bg'])
        )
        btn_config.bind(on_press=self.mostrar_configuracion)
        
        input_layout.add_widget(self.input_text)
        input_layout.add_widget(btn_enviar)
        input_layout.add_widget(btn_config)
        
        layout.add_widget(input_layout)
        
        # Barra de comandos
        cmd_layout = GridLayout(cols=3, size_hint=(1, 0.05), spacing=5)
        
        comandos = [
            ('/ayuda', COLORS['primary']),
            ('/modelo', COLORS['secondary']),
            ('/recordatorio', COLORS['accent']),
            ('/tarea', COLORS['green']),
            ('/limpiar', COLORS['yellow']),
            ('/info', COLORS['red'])
        ]
        
        for cmd, color in comandos:
            btn = Button(
                text=cmd,
                size_hint=(1, 1),
                background_color=get_color_from_hex(color),
                color=get_color_from_hex(COLORS['bg']),
                font_size=dp(10)
            )
            btn.bind(on_press=lambda instance, cmd=cmd: self.ejecutar_comando(cmd))
            cmd_layout.add_widget(btn)
        
        layout.add_widget(cmd_layout)
        
        # Mensaje inicial
        Clock.schedule_once(lambda dt: self.mostrar_mensaje_inicial(), 0.5)
        
        # Verificar conexión inicial
        Clock.schedule_once(lambda dt: self.actualizar_estado_conexion(), 1)
        
        return layout
    
    def on_start(self):
        """Se ejecuta cuando la app inicia - SOLUCIÓN PARA ERROR ANDROID"""
        # SOLUCIÓN: Configurar Window.clearcolor aquí, después de que la ventana esté creada
        try:
            if Window:
                Window.clearcolor = get_color_from_hex(COLORS['bg'])
        except:
            pass
    
    @mainthread
    def mostrar_mensaje(self, texto, tipo="sistema"):
        """Muestra un mensaje en el chat"""
        if tipo == "sistema":
            color = COLORS['yellow']
            prefijo = "[b]🤖 Sistema:[/b] "
        elif tipo == "usuario":
            color = COLORS['green']
            prefijo = "[b]👤 Tú:[/b] "
        elif tipo == "ania":
            color = COLORS['primary']
            prefijo = "[b]🧠 Ania:[/b] "
        else:
            color = COLORS['fg']
            prefijo = ""
        
        label = AniaChatLabel(text=f"{prefijo}{texto}")
        label.color = get_color_from_hex(color)
        self.chat_layout.add_widget(label)
        
        # Scroll automático
        Clock.schedule_once(lambda dt: setattr(self.chat_scroll, 'scroll_y', 0), 0.1)
    
    def mostrar_mensaje_inicial(self):
        """Muestra el mensaje de bienvenida"""
        self.mostrar_mensaje("=" * 40, "sistema")
        self.mostrar_mensaje("🧠 ANIA GGUF - ASISTENTE INTELIGENTE", "sistema")
        self.mostrar_mensaje("Versión 5.0 - Android/PC", "sistema")
        self.mostrar_mensaje("=" * 40, "sistema")
        self.mostrar_mensaje("¡Hola! Soy Ania, tu asistente personal.", "ania")
        self.mostrar_mensaje("Escribe /ayuda para ver los comandos disponibles.", "ania")
        
        # Mostrar ruta del JSON cargado
        if self.ruta_json:
            self.mostrar_mensaje(f"📁 Configuración cargada de: {self.ruta_json}", "sistema")
    
    def verificar_conexion(self, instance=None):
        """Verifica y muestra estado de conexión"""
        if self.gestor_modelos.verificar_internet():
            self.btn_conexion.text = '🌐 Online'
            self.btn_conexion.background_color = get_color_from_hex(COLORS['green'])
            self.mostrar_mensaje("✅ Conexión a internet disponible", "sistema")
        else:
            self.btn_conexion.text = '🌐 Offline'
            self.btn_conexion.background_color = get_color_from_hex(COLORS['red'])
            self.mostrar_mensaje("⚠️  Sin conexión a internet", "sistema")
    
    def actualizar_estado_conexion(self):
        """Actualiza el estado de conexión periódicamente"""
        self.verificar_conexion()
        # Programar próxima verificación
        Clock.schedule_once(lambda dt: self.actualizar_estado_conexion(), 30)
    
    def enviar_mensaje(self, instance=None):
        """Envía el mensaje del usuario"""
        texto = self.input_text.text.strip()
        if not texto:
            return
        
        self.input_text.text = ""
        self.mostrar_mensaje(texto, "usuario")
        
        # Verificar si es comando
        if texto.startswith('/'):
            self.procesar_comando(texto)
        else:
            # Generar respuesta
            self.generar_respuesta_ania(texto)
    
    def generar_respuesta_ania(self, mensaje):
        """Genera respuesta de Ania"""
        # Mostrar indicador de "pensando"
        thinking_label = AniaChatLabel(text="[b]🧠 Ania:[/b] Pensando...")
        thinking_label.color = get_color_from_hex(COLORS['yellow'])
        self.chat_layout.add_widget(thinking_label)
        
        # Generar en segundo plano
        def generar_en_background():
            respuesta = self.gestor_modelos.generar_respuesta(
                mensaje, 
                self.gestor_modelos.usar_online,
                self.config_data
            )
            
            # Actualizar interfaz en hilo principal
            Clock.schedule_once(lambda dt: self.mostrar_respuesta(respuesta, thinking_label), 0)
        
        threading.Thread(target=generar_en_background, daemon=True).start()
    
    @mainthread
    def mostrar_respuesta(self, respuesta, thinking_label):
        """Muestra la respuesta generada"""
        # Remover label de "pensando"
        self.chat_layout.remove_widget(thinking_label)
        
        # Mostrar respuesta
        self.mostrar_mensaje(respuesta, "ania")
    
    def procesar_comando(self, comando):
        """Procesa comandos especiales"""
        partes = comando.split(' ', 1)
        cmd = partes[0].lower()
        args = partes[1] if len(partes) > 1 else ""
        
        if cmd == '/ayuda':
            self.mostrar_ayuda()
        elif cmd == '/modelo':
            self.cambiar_modelo(args)
        elif cmd == '/recordatorio':
            self.agregar_recordatorio(args)
        elif cmd == '/tarea':
            self.agregar_tarea(args)
        elif cmd == '/limpiar':
            self.limpiar_chat()
        elif cmd == '/info':
            self.mostrar_info()
        elif cmd == '/config':
            self.mostrar_configuracion()
        else:
            self.mostrar_mensaje(f"Comando desconocido: {cmd}", "sistema")
    
    def mostrar_ayuda(self):
        """Muestra ayuda de comandos"""
        ayuda = """
[b]COMANDOS DISPONIBLES:[/b]

[b]/ayuda[/b] - Muestra esta ayuda
[b]/modelo [local/online][/b] - Cambia entre modelo local y online
[b]/recordatorio [texto] [hora][/b] - Agrega un recordatorio
[b]/tarea [texto][/b] - Agrega una tarea pendiente
[b]/limpiar[/b] - Limpia el historial del chat
[b]/info[/b] - Muestra información del sistema
[b]/config[/b] - Abre configuración

[b]EJEMPLOS:[/b]
/modelo online - Usar API cuando hay internet
/recordatorio Reunión 15:00 - Recordatorio a las 3 PM
/tarea Comprar leche - Agregar tarea pendiente
"""
        self.mostrar_mensaje(ayuda, "sistema")
    
    def cambiar_modelo(self, modo):
        """Cambia entre modelo local y online"""
        modo = modo.lower().strip()
        
        if modo == 'online':
            self.gestor_modelos.usar_online = True
            self.mostrar_mensaje("✅ Modo online activado (usará API con internet)", "sistema")
        elif modo == 'local':
            self.gestor_modelos.usar_online = False
            self.mostrar_mensaje("✅ Modo local activado (usará GGUF)", "sistema")
        else:
            estado = "online" if self.gestor_modelos.usar_online else "local"
            self.mostrar_mensaje(f"Modo actual: {estado}. Usa /modelo [local/online]", "sistema")
    
    def agregar_recordatorio(self, args):
        """Agrega un recordatorio"""
        if not args:
            self.mostrar_mensaje("Uso: /recordatorio [texto] [hora]", "sistema")
            return
        
        if 'recordatorios' not in self.config_data:
            self.config_data['recordatorios'] = []
        
        self.config_data['recordatorios'].append({
            'texto': args,
            'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        self.guardar_configuracion()
        self.mostrar_mensaje(f"✅ Recordatorio agregado: {args}", "sistema")
    
    def agregar_tarea(self, args):
        """Agrega una tarea"""
        if not args:
            self.mostrar_mensaje("Uso: /tarea [texto]", "sistema")
            return
        
        if 'tareas' not in self.config_data:
            self.config_data['tareas'] = []
        
        self.config_data['tareas'].append({
            'texto': args,
            'completada': False,
            'fecha': datetime.now().strftime("%Y-%m-%d")
        })
        
        self.guardar_configuracion()
        self.mostrar_mensaje(f"✅ Tarea agregada: {args}", "sistema")
    
    def limpiar_chat(self):
        """Limpia el historial del chat"""
        self.chat_layout.clear_widgets()
        self.mostrar_mensaje("🧹 Chat limpiado", "sistema")
    
    def mostrar_info(self):
        """Muestra información del sistema"""
        import platform
        info = f"""
[b]INFORMACIÓN DEL SISTEMA:[/b]

[b]Sistema:[/b] {platform.system()} {platform.release()}
[b]Python:[/b] {platform.python_version()}
[b]Kivy:[/b] {self.get_kivy_version()}
[b]Modelo:[/b] {'Online' if self.gestor_modelos.usar_online else 'Local'}
[b]Internet:[/b] {'✅ Disponible' if self.gestor_modelos.internet_disponible else '❌ No disponible'}
[b]JSON:[/b] {self.ruta_json or 'No encontrado'}
"""
        self.mostrar_mensaje(info, "sistema")
    
    def get_kivy_version(self):
        """Obtiene versión de Kivy"""
        try:
            import kivy
            return kivy.__version__
        except:
            return "Desconocida"
    
    def ejecutar_comando(self, comando):
        """Ejecuta comando desde botón"""
        self.input_text.text = comando + " "
        self.input_text.focus = True
    
    def mostrar_configuracion(self, instance=None):
        """Muestra ventana de configuración"""
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Campo para API key
        lbl_api = Label(text="API Key (OpenAI):", size_hint=(1, 0.2))
        input_api = TextInput(
            text=self.config_data.get('api_key', ''),
            size_hint=(1, 0.2),
            password=True
        )
        
        # Campo para modelo local
        lbl_modelo = Label(text="Modelo GGUF:", size_hint=(1, 0.2))
        input_modelo = TextInput(
            text=self.config_data.get('modelo_local', ''),
            size_hint=(1, 0.2)
        )
        
        # Botones
        btn_guardar = Button(text="Guardar", size_hint=(1, 0.2))
        btn_cancelar = Button(text="Cancelar", size_hint=(1, 0.2))
        
        def guardar_config(instance):
            self.config_data['api_key'] = input_api.text
            self.config_data['modelo_local'] = input_modelo.text
            self.guardar_configuracion()
            popup.dismiss()
            self.mostrar_mensaje("✅ Configuración guardada", "sistema")
        
        btn_guardar.bind(on_press=guardar_config)
        btn_cancelar.bind(on_press=lambda x: popup.dismiss())
        
        content.add_widget(lbl_api)
        content.add_widget(input_api)
        content.add_widget(lbl_modelo)
        content.add_widget(input_modelo)
        content.add_widget(btn_guardar)
        content.add_widget(btn_cancelar)
        
        popup = Popup(
            title="Configuración",
            content=content,
            size_hint=(0.8, 0.6),
            auto_dismiss=False
        )
        
        popup.open()

# ==============================================
# EJECUCIÓN PRINCIPAL
# ==============================================

if __name__ == '__main__':
    print("=" * 50)
    print("🧠 ANIA GGUF - ASISTENTE ANDROID v5.0")
    print("⚡ Con búsqueda múltiple de JSON y modelos GGUF/API")
    print("📱 Optimizado para Android (Pydroid 3)")
    print("=" * 50)
    
    try:
        app = AniaGGUFApp()
        app.run()
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        import traceback
        traceback.print_exc()
        
        # Crear archivo de log en caso de error
        try:
            with open("ania_error.log", "w") as f:
                f.write(f"Error: {str(e)}\n")
                f.write(traceback.format_exc())
            print("📄 Error guardado en ania_error.log")
        except:
            pass