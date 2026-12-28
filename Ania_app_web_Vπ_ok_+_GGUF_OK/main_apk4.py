# main_apk.py - ANIA CHATBOT ANDROID COMPLETO
# Versión con Modelo GGUF, Recordatorios, Interfaz Moderna y Comandos Avanzados

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.stacklayout import StackLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.carousel import Carousel
from kivy.uix.modalview import ModalView
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.clock import Clock, mainthread
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty, ObjectProperty
from kivy.animation import Animation
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex

import datetime
import json
import os
import re
import uuid
import random
import glob
import math
import time
import threading
import pickle
import sqlite3
from threading import Thread
from pathlib import Path
from datetime import datetime, timedelta
from enum import Enum

# ================= CONFIGURACIÓN INICIAL =================
Window.clearcolor = get_color_from_hex('#0f0f19')
Window.size = (400, 700)

# Sistema de temas
class Theme(Enum):
    DARK = {
        'bg': '#0f0f19',
        'surface': '#1a1a2e',
        'primary': '#00d2ff',
        'secondary': '#667eea',
        'accent': '#ff6b6b',
        'text': '#ffffff',
        'text_secondary': '#b0b0b0'
    }
    LIGHT = {
        'bg': '#f5f7fa',
        'surface': '#ffffff',
        'primary': '#3498db',
        'secondary': '#2ecc71',
        'accent': '#e74c3c',
        'text': '#2c3e50',
        'text_secondary': '#7f8c8d'
    }
    DEEP_BLUE = {
        'bg': '#0a192f',
        'surface': '#172a45',
        'primary': '#64ffda',
        'secondary': '#5a67d8',
        'accent': '#ff6b6b',
        'text': '#ccd6f6',
        'text_secondary': '#8892b0'
    }

# Configuración de colores actual
current_theme = Theme.DARK
COLORS = current_theme.value

# ================= COMPONENTES DE INTERFAZ MEJORADOS =================

class RippleButton(ButtonBehavior, Label):
    """Botón con efecto ripple moderno"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ripple_scale = 0
        self.ripple_alpha = 0
        
    def on_press(self, *args):
        Animation(ripple_scale=1, ripple_alpha=0.3, duration=0.2).start(self)
        return super().on_press(*args)
    
    def on_release(self, *args):
        Animation(ripple_alpha=0, duration=0.3).start(self)
        return super().on_release(*args)

class ModernCard(BoxLayout):
    """Tarjeta moderna con sombras y bordes redondeados"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(15)
        self.spacing = dp(10)
        self.size_hint_y = None
        self.height = dp(100)
        
        with self.canvas.before:
            self.card_color = Color(*get_color_from_hex(COLORS['surface']))
            self.card_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(15), dp(15), dp(15), dp(15)]
            )
            Color(*get_color_from_hex(COLORS['primary']), 0.1)
            self.border_rect = Line(
                rounded_rectangle=[self.x, self.y, self.width, self.height, dp(15)],
                width=dp(1.5)
            )
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.card_rect.pos = self.pos
        self.card_rect.size = self.size
        self.border_rect.rounded_rectangle = [
            self.x, self.y, self.width, self.height, dp(15)
        ]

class ChatBubble(BoxLayout):
    """Burbuja de chat moderna"""
    text = StringProperty('')
    is_user = BooleanProperty(False)
    timestamp = StringProperty('')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint = (None, None)
        self.width = min(Window.width * 0.8, dp(300))
        self.padding = [dp(15), dp(10)]
        self.spacing = dp(5)
        
        with self.canvas.before:
            if self.is_user:
                Color(*get_color_from_hex(COLORS['primary']), 0.2)
            else:
                Color(*get_color_from_hex(COLORS['surface']))
            
            self.bubble = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(20), dp(20), dp(20), dp(5)] if self.is_user else [dp(20), dp(20), dp(5), dp(20)]
            )
        
        self.bind(pos=self.update_bubble, size=self.update_bubble)
    
    def update_bubble(self, *args):
        self.bubble.pos = self.pos
        self.bubble.size = self.size

class AnimatedIcon(ButtonBehavior, Image):
    """Icono con animaciones"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.animation = None
    
    def on_press(self):
        self.animation = Animation(scale=0.9, duration=0.1) + Animation(scale=1, duration=0.1)
        self.animation.start(self)
        return super().on_press()

# ================= SISTEMA DE RECORDATORIOS Y ALARMAS =================

class ReminderManager:
    """Gestor de recordatorios y alarmas avanzado"""
    
    def __init__(self, app):
        self.app = app
        self.reminders = []
        self.alarms = []
        self.reminders_file = 'reminders.json'
        self.alarms_file = 'alarms.json'
        self.load_reminders()
        self.load_alarms()
        self.start_scheduler()
    
    def load_reminders(self):
        """Cargar recordatorios desde archivo"""
        try:
            if os.path.exists(self.reminders_file):
                with open(self.reminders_file, 'r', encoding='utf-8') as f:
                    self.reminders = json.load(f)
                print(f"✅ Recordatorios cargados: {len(self.reminders)}")
        except Exception as e:
            print(f"❌ Error cargando recordatorios: {e}")
            self.reminders = []
    
    def save_reminders(self):
        """Guardar recordatorios en archivo"""
        try:
            with open(self.reminders_file, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando recordatorios: {e}")
            return False
    
    def load_alarms(self):
        """Cargar alarmas desde archivo"""
        try:
            if os.path.exists(self.alarms_file):
                with open(self.alarms_file, 'r', encoding='utf-8') as f:
                    self.alarms = json.load(f)
                print(f"✅ Alarmas cargadas: {len(self.alarms)}")
        except Exception as e:
            print(f"❌ Error cargando alarmas: {e}")
            self.alarms = []
    
    def save_alarms(self):
        """Guardar alarmas en archivo"""
        try:
            with open(self.alarms_file, 'w', encoding='utf-8') as f:
                json.dump(self.alarms, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando alarmas: {e}")
            return False
    
    def add_reminder(self, text, date_time, repeat=None, category="general"):
        """Agregar un nuevo recordatorio"""
        reminder = {
            'id': str(uuid.uuid4())[:8],
            'text': text,
            'datetime': date_time.strftime('%Y-%m-%d %H:%M:%S'),
            'repeat': repeat,  # 'daily', 'weekly', 'monthly', 'yearly'
            'category': category,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'active': True
        }
        self.reminders.append(reminder)
        self.save_reminders()
        self.schedule_reminder(reminder)
        return reminder['id']
    
    def add_alarm(self, time_str, days=None, message="¡Despierta!", sound=None):
        """Agregar una nueva alarma"""
        alarm = {
            'id': str(uuid.uuid4())[:8],
            'time': time_str,  # "08:30"
            'days': days or list(range(7)),  # [0-6] donde 0=lunes
            'message': message,
            'sound': sound,
            'active': True,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.alarms.append(alarm)
        self.save_alarms()
        self.schedule_alarm(alarm)
        return alarm['id']
    
    def schedule_reminder(self, reminder):
        """Programar un recordatorio"""
        reminder_time = datetime.strptime(reminder['datetime'], '%Y-%m-%d %H:%M:%S')
        now = datetime.now()
        
        if reminder_time > now:
            delay = (reminder_time - now).total_seconds()
            Clock.schedule_once(
                lambda dt: self.trigger_reminder(reminder),
                delay
            )
    
    def schedule_alarm(self, alarm):
        """Programar una alarma"""
        # Para simplificar, verificamos cada minuto
        Clock.schedule_interval(
            lambda dt: self.check_alarm(alarm),
            60  # Verificar cada minuto
        )
    
    def check_alarm(self, alarm):
        """Verificar si es hora de la alarma"""
        if not alarm['active']:
            return
        
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        current_day = now.weekday()
        
        if (current_time == alarm['time'] and 
            current_day in alarm['days']):
            self.trigger_alarm(alarm)
    
    @mainthread
    def trigger_reminder(self, reminder):
        """Ejecutar recordatorio"""
        if not reminder['active']:
            return
        
        # Mostrar notificación
        if hasattr(self.app, 'show_notification'):
            self.app.show_notification(
                f"🔔 Recordatorio: {reminder['text']}",
                reminder['category']
            )
        
        # Repetir si está configurado
        if reminder['repeat']:
            self.reschedule_repeating_reminder(reminder)
    
    @mainthread
    def trigger_alarm(self, alarm):
        """Ejecutar alarma"""
        # Mostrar notificación
        if hasattr(self.app, 'show_notification'):
            self.app.show_notification(
                f"⏰ Alarma: {alarm['message']}",
                "alarm"
            )
        
        # Reproducir sonido si existe
        if alarm.get('sound'):
            try:
                sound = SoundLoader.load(alarm['sound'])
                if sound:
                    sound.play()
            except:
                pass
    
    def reschedule_repeating_reminder(self, reminder):
        """Reprogramar recordatorio repetitivo"""
        from datetime import timedelta
        
        old_time = datetime.strptime(reminder['datetime'], '%Y-%m-%d %H:%M:%S')
        
        if reminder['repeat'] == 'daily':
            new_time = old_time + timedelta(days=1)
        elif reminder['repeat'] == 'weekly':
            new_time = old_time + timedelta(weeks=1)
        elif reminder['repeat'] == 'monthly':
            # Sumar aproximadamente un mes
            new_time = old_time.replace(month=old_time.month + 1)
        elif reminder['repeat'] == 'yearly':
            new_time = old_time.replace(year=old_time.year + 1)
        else:
            return
        
        reminder['datetime'] = new_time.strftime('%Y-%m-%d %H:%M:%S')
        self.save_reminders()
        self.schedule_reminder(reminder)
    
    def start_scheduler(self):
        """Iniciar el planificador de recordatorios"""
        # Programar todos los recordatorios existentes
        for reminder in self.reminders:
            if reminder['active']:
                self.schedule_reminder(reminder)
        
        # Programar todas las alarmas existentes
        for alarm in self.alarms:
            if alarm['active']:
                self.schedule_alarm(alarm)
        
        print("✅ Planificador de recordatorios iniciado")
    
    def get_today_reminders(self):
        """Obtener recordatorios de hoy"""
        today = datetime.now().strftime('%Y-%m-%d')
        return [
            r for r in self.reminders 
            if r['datetime'].startswith(today) and r['active']
        ]
    
    def get_upcoming_reminders(self, days=7):
        """Obtener recordatorios próximos"""
        upcoming = []
        now = datetime.now()
        
        for reminder in self.reminders:
            if not reminder['active']:
                continue
            
            reminder_time = datetime.strptime(reminder['datetime'], '%Y-%m-%d %H:%M:%S')
            if reminder_time > now:
                delta = (reminder_time - now).days
                if delta <= days:
                    upcoming.append((reminder, delta))
        
        return sorted(upcoming, key=lambda x: x[1])

# ================= SISTEMA GGUF PARA ANDROID =================

class GGUFManager:
    """Gestor de modelos GGUF para Android"""
    
    def __init__(self, app):
        self.app = app
        self.model = None
        self.model_loaded = False
        self.models_dir = "models"
        self.model_metadata = {}
        self.gguf_available = self.check_gguf_availability()
        
        # Crear directorio de modelos si no existe
        os.makedirs(self.models_dir, exist_ok=True)
    
    def check_gguf_availability(self):
        """Verificar si GGUF está disponible en Android"""
        try:
            # Intentar importar módulos necesarios
            import sys
            sys.path.append('.')
            
            # En Android, podríamos usar una versión ligera
            # Por ahora simulamos disponibilidad
            print("⚠️ GGUF en Android: Modo simulación activado")
            return True
            
        except Exception as e:
            print(f"❌ GGUF no disponible: {e}")
            return False
    
    def find_gguf_models(self):
        """Buscar modelos GGUF disponibles"""
        models = []
        
        try:
            # Buscar en directorio de modelos
            for file in os.listdir(self.models_dir):
                if file.lower().endswith('.gguf'):
                    model_path = os.path.join(self.models_dir, file)
                    model_size = os.path.getsize(model_path) / (1024**3)
                    
                    models.append({
                        'name': file,
                        'path': model_path,
                        'size_gb': round(model_size, 2),
                        'type': 'GGUF'
                    })
            
            print(f"🔍 Modelos encontrados: {len(models)}")
            return models
            
        except Exception as e:
            print(f"❌ Error buscando modelos: {e}")
            return []
    
    def load_model(self, model_path):
        """Cargar modelo GGUF (simulado para Android)"""
        try:
            print(f"🧠 Intentando cargar modelo: {os.path.basename(model_path)}")
            
            # En una implementación real, aquí cargaríamos el modelo GGUF
            # Para Android, necesitaríamos una versión compilada de llama.cpp
            
            # Simulación para demostración
            self.model = {
                'name': os.path.basename(model_path),
                'path': model_path,
                'loaded': True,
                'type': 'GGUF (simulado)',
                'context_size': 2048
            }
            
            self.model_loaded = True
            self.model_metadata = self.model
            
            print("✅ Modelo GGUF cargado (simulado)")
            return True
            
        except Exception as e:
            print(f"❌ Error cargando modelo: {e}")
            return False
    
    def generate_response(self, prompt, max_tokens=100):
        """Generar respuesta usando el modelo GGUF"""
        if not self.model_loaded:
            return "Modelo GGUF no cargado. Usa /modelo para más información."
        
        # Simulación de respuesta del modelo
        responses = [
            f"Entiendo tu pregunta sobre '{prompt[:30]}...'. Como modelo GGUF, puedo procesar esto localmente.",
            f"Procesando tu consulta con inteligencia artificial local GGUF. {prompt[:20]}...",
            f"Mi modelo GGUF está analizando tu pregunta. ¿Necesitas más detalles sobre algún aspecto específico?",
            f"🔍 Analizando con IA local: '{prompt[:25]}...' ¿Te gustaría que profundice en algún tema?",
            f"🧠 Procesamiento GGUF completado. Basándome en tu pregunta, puedo ofrecerte varias perspectivas."
        ]
        
        return random.choice(responses) + "\n\n💡 *Esta es una simulación. En producción, usaría el modelo GGUF real.*"

# ================= NÚCLEO PRINCIPAL DE ANIA =================

class AniaCore:
    """Núcleo principal de Ania con todas las funcionalidades"""
    
    def __init__(self, app):
        self.app = app
        self.user_name = None
        self.chat_history = []
        self.tasks = []
        self.command_aliases = {}
        self.reminder_manager = ReminderManager(app)
        self.gguf_manager = GGUFManager(app)
        self.emotional_state = {
            "tono": "cálido",
            "energia": 7,
            "empatia": 8,
            "curiosidad": 9,
            "profundidad": 6
        }
        
        # Cargar configuraciones
        self.load_all_data()
        
        # Sistema de comandos
        self.setup_command_system()
    
    def load_all_data(self):
        """Cargar todos los datos persistentes"""
        try:
            # Directorio de datos
            self.data_dir = Path(".") / "ania_data"
            self.data_dir.mkdir(exist_ok=True)
            
            # Archivos de configuración
            self.tasks_file = self.data_dir / "tasks.json"
            self.aliases_file = self.data_dir / "aliases.json"
            self.prefs_file = self.data_dir / "preferences.json"
            self.knowledge_file = self.data_dir / "knowledge.json"
            
            # Cargar datos
            self.load_tasks()
            self.load_command_aliases()
            self.load_preferences()
            self.load_knowledge_base()
            
            print("✅ Datos cargados exitosamente")
            
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
    
    def load_tasks(self):
        """Cargar tareas desde archivo"""
        try:
            if self.tasks_file.exists():
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
                print(f"📋 Tareas cargadas: {len(self.tasks)}")
            else:
                self.tasks = []
                self.save_tasks()
        except Exception as e:
            print(f"❌ Error cargando tareas: {e}")
            self.tasks = []
    
    def save_tasks(self):
        """Guardar tareas en archivo"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando tareas: {e}")
            return False
    
    def load_command_aliases(self):
        """Cargar alias de comandos"""
        default_aliases = {
            # Comandos básicos
            "ayuda": ["/help", "/ayuda", "/comandos", "/commands", "/?", "/ajuda"],
            "nombre": ["/nombre", "/name", "/myname", "/llamame", "/username"],
            
            # Tareas
            "tareas": ["/tareas", "/tasks", "/lista", "/list", "/pendientes", "/todo"],
            "agregar_tarea": ["/agregar", "/add", "/nueva", "/new", "/crear", "/create"],
            "completar_tarea": ["/completar", "/complete", "/hecho", "/done", "/terminar", "/finish"],
            "eliminar_tarea": ["/eliminar", "/delete", "/borrar", "/remove", "/del"],
            
            # Recordatorios
            "recordatorio": ["/recordatorio", "/reminder", "/recordar", "/remember", "/alerta"],
            "recordatorios": ["/recordatorios", "/reminders", "/alarmas", "/alarms"],
            "alarma": ["/alarma", "/alarm", "/despertador", "/wakeup"],
            
            # GGUF y IA
            "modelo": ["/modelo", "/model", "/gguf", "/ia", "/ai", "/neural"],
            "estado": ["/estado", "/status", "/info", "/system", "/sistema"],
            
            # Utilidades
            "hora": ["/hora", "/time", "/fecha", "/date", "/ahora", "/now"],
            "clima": ["/clima", "/weather", "/tiempo", "/meteo"],
            "calculadora": ["/calc", "/calculadora", "/calculator", "/calcular", "/calculate"],
            "chiste": ["/chiste", "/joke", "/broma", "/humor", "/funny"],
            "cita": ["/cita", "/quote", "/frase", "/inspiracion", "/motivation"],
            
            # Configuración
            "config": ["/config", "/configurar", "/settings", "/ajustes", "/setup"],
            "tema": ["/tema", "/theme", "/color", "/colores", "/colors"],
            "limpiar": ["/limpiar", "/clear", "/clean", "/borrar", "/cls"],
            
            # Emocional
            "emocion": ["/emocion", "/emotion", "/estado", "/mood", "/sentimiento"],
            "historial": ["/historial", "/history", "/chatlog", "/conversacion"],
            
            # Red
            "conexion": ["/conexion", "/connection", "/ip", "/network", "/red"]
        }
        
        try:
            if self.aliases_file.exists():
                with open(self.aliases_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.command_aliases = {**default_aliases, **loaded}
            else:
                self.command_aliases = default_aliases
                self.save_command_aliases()
            
            print(f"🔤 Alias cargados: {len(self.command_aliases)} comandos")
            
        except Exception as e:
            print(f"❌ Error cargando alias: {e}")
            self.command_aliases = default_aliases
    
    def save_command_aliases(self):
        """Guardar alias de comandos"""
        try:
            with open(self.aliases_file, 'w', encoding='utf-8') as f:
                json.dump(self.command_aliases, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando alias: {e}")
            return False
    
    def load_preferences(self):
        """Cargar preferencias del usuario"""
        try:
            if self.prefs_file.exists():
                with open(self.prefs_file, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                    self.user_name = prefs.get('user_name')
                    self.emotional_state = prefs.get('emotional_state', self.emotional_state)
                    self.current_theme = prefs.get('theme', 'dark')
                print(f"👤 Preferencias cargadas para: {self.user_name}")
            else:
                self.save_preferences()
        except Exception as e:
            print(f"❌ Error cargando preferencias: {e}")
    
    def save_preferences(self):
        """Guardar preferencias del usuario"""
        try:
            prefs = {
                'user_name': self.user_name,
                'emotional_state': self.emotional_state,
                'theme': getattr(self.app, 'current_theme', 'dark'),
                'last_active': datetime.now().isoformat()
            }
            with open(self.prefs_file, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando preferencias: {e}")
            return False
    
    def load_knowledge_base(self):
        """Cargar base de conocimiento"""
        try:
            if self.knowledge_file.exists():
                with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                    self.knowledge = json.load(f)
                print(f"📚 Conocimiento cargado: {len(self.knowledge.get('intents', []))} intents")
            else:
                # Crear base de conocimiento por defecto
                self.knowledge = {
                    'intents': [
                        {
                            'tag': 'saludo',
                            'patterns': ['hola', 'hi', 'hello', 'buenos días', 'buenas tardes'],
                            'responses': ['¡Hola! ¿En qué puedo ayudarte hoy?', '¡Hola! Soy Ania, tu asistente.']
                        },
                        {
                            'tag': 'despedida',
                            'patterns': ['adiós', 'adios', 'hasta luego', 'bye', 'nos vemos'],
                            'responses': ['¡Hasta luego!', '¡Adiós! Que tengas un buen día.']
                        },
                        {
                            'tag': 'agradecimiento',
                            'patterns': ['gracias', 'thank you', 'thanks', 'te lo agradezco'],
                            'responses': ['¡De nada!', '¡Feliz de ayudar!', 'Es un placer.']
                        }
                    ]
                }
                self.save_knowledge_base()
        except Exception as e:
            print(f"❌ Error cargando conocimiento: {e}")
            self.knowledge = {'intents': []}
    
    def save_knowledge_base(self):
        """Guardar base de conocimiento"""
        try:
            with open(self.knowledge_file, 'w', encoding='utf-8') as f:
                json.dump(self.knowledge, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando conocimiento: {e}")
            return False
    
    def setup_command_system(self):
        """Configurar el sistema de comandos"""
        self.command_handlers = {
            'ayuda': self.handle_help,
            'nombre': self.handle_name,
            'tareas': self.handle_tasks,
            'agregar_tarea': self.handle_add_task,
            'completar_tarea': self.handle_complete_task,
            'eliminar_tarea': self.handle_delete_task,
            'recordatorio': self.handle_add_reminder,
            'recordatorios': self.handle_reminders,
            'alarma': self.handle_alarm,
            'modelo': self.handle_model,
            'estado': self.handle_status,
            'hora': self.handle_time,
            'clima': self.handle_weather,
            'calculadora': self.handle_calculator,
            'chiste': self.handle_joke,
            'cita': self.handle_quote,
            'config': self.handle_config,
            'tema': self.handle_theme,
            'limpiar': self.handle_clear,
            'emocion': self.handle_emotion,
            'historial': self.handle_history,
            'conexion': self.handle_connection
        }
    
    def normalize_command(self, message):
        """Normalizar comando usando alias"""
        message_lower = message.lower().strip()
        
        for command_key, aliases in self.command_aliases.items():
            for alias in aliases:
                if message_lower.startswith(alias.lower()):
                    # Extraer parámetros
                    params = message_lower[len(alias):].strip()
                    return command_key, params, alias
        
        return None, message_lower, None
    
    def get_response(self, user_message):
        """Obtener respuesta para el mensaje del usuario"""
        # Guardar en historial
        self.chat_history.append({
            'user': user_message,
            'time': datetime.now().strftime('%H:%M:%S'),
            'type': 'user'
        })
        
        # Limitar historial
        if len(self.chat_history) > 100:
            self.chat_history = self.chat_history[-100:]
        
        # Verificar si es comando
        command_key, params, alias = self.normalize_command(user_message)
        
        if command_key and command_key in self.command_handlers:
            try:
                response = self.command_handlers[command_key](params)
                if response:
                    self.save_chat_history()
                    return response
            except Exception as e:
                print(f"❌ Error ejecutando comando {command_key}: {e}")
                return f"❌ Error procesando el comando: {str(e)}"
        
        # Buscar en base de conocimiento
        response = self.search_knowledge(user_message)
        if response:
            self.chat_history.append({
                'bot': response,
                'time': datetime.now().strftime('%H:%M:%S'),
                'type': 'bot'
            })
            return response
        
        # Usar GGUF si está disponible
        if self.gguf_manager.model_loaded:
            gguf_response = self.gguf_manager.generate_response(user_message)
            self.chat_history.append({
                'bot': gguf_response,
                'time': datetime.now().strftime('%H:%M:%S'),
                'type': 'bot'
            })
            return gguf_response
        
        # Respuesta por defecto
        default_responses = [
            "Interesante pregunta. ¿Podrías reformularla o usar un comando específico?",
            "No estoy seguro de entender. Prueba usar /ayuda para ver los comandos disponibles.",
            "Mi procesamiento GGUF está analizando tu consulta... ¿Te gustaría que pruebe con algún comando en particular?",
            f"{'Hola ' + self.user_name + '! ' if self.user_name else ''}Puedo ayudarte con tareas, recordatorios, cálculos y más. Usa /ayuda para ver opciones."
        ]
        
        response = random.choice(default_responses)
        self.chat_history.append({
            'bot': response,
            'time': datetime.now().strftime('%H:%M:%S'),
            'type': 'bot'
        })
        
        return response
    
    def search_knowledge(self, message):
        """Buscar respuesta en la base de conocimiento"""
        message_lower = message.lower()
        
        for intent in self.knowledge.get('intents', []):
            for pattern in intent.get('patterns', []):
                if pattern.lower() in message_lower:
                    responses = intent.get('responses', [])
                    if responses:
                        return random.choice(responses)
        
        return None
    
    def save_chat_history(self):
        """Guardar historial de chat"""
        try:
            history_file = self.data_dir / "chat_history.json"
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.chat_history[-50:], f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Error guardando historial: {e}")
    
    # ================= MANEJADORES DE COMANDOS =================
    
    def handle_help(self, params):
        """Manejar comando de ayuda"""
        commands = {
            "🧠 **GGUF & IA:**": [
                "/modelo - Información del modelo GGUF",
                "/ia [pregunta] - Consulta al modelo IA"
            ],
            "📋 **Tareas:**": [
                "/tareas - Ver tareas pendientes",
                "/agregar [tarea] - Añadir nueva tarea",
                "/completar [id] - Marcar tarea como completada",
                "/eliminar [id] - Eliminar tarea"
            ],
            "⏰ **Recordatorios:**": [
                "/recordatorio [texto] [fecha] [hora] - Añadir recordatorio",
                "/recordatorios - Ver recordatorios próximos",
                "/alarma [hh:mm] [mensaje] - Configurar alarma"
            ],
            "🛠️ **Utilidades:**": [
                "/calculadora [expresión] - Calculadora avanzada",
                "/hora - Hora y fecha actual",
                "/clima - Información meteorológica",
                "/chiste - Contar un chiste",
                "/cita - Frase inspiradora"
            ],
            "⚙️ **Configuración:**": [
                "/nombre [nombre] - Establecer tu nombre",
                "/tema [tema] - Cambiar tema (dark, light, blue)",
                "/config - Configuración del sistema",
                "/limpiar - Limpiar historial de chat"
            ],
            "🔍 **Información:**": [
                "/estado - Estado del sistema",
                "/emocion - Estado emocional de Ania",
                "/historial - Ver historial de chat",
                "/conexion - Información de red"
            ]
        }
        
        response = "🤖 **ANIA GGUF - COMANDOS DISPONIBLES** 🤖\n\n"
        
        for category, cmd_list in commands.items():
            response += f"{category}\n"
            for cmd in cmd_list:
                response += f"• {cmd}\n"
            response += "\n"
        
        response += "💡 **Consejo:** Los comandos tienen múltiples alias en español e inglés.\n"
        response += "📱 **Versión:** Android GGUF v4.0"
        
        return response
    
    def handle_name(self, params):
        """Manejar comando de nombre"""
        if params:
            self.user_name = params
            self.save_preferences()
            return f"✅ **Nombre guardado:** ¡Encantada de conocerte, {self.user_name}! 😊\n💾 Preferencias actualizadas."
        else:
            if self.user_name:
                return f"👤 **Tu nombre actual es:** {self.user_name}\n📝 Para cambiarlo: /nombre [nuevo_nombre]"
            else:
                return "👤 **No has configurado tu nombre.**\n📝 Usa: /nombre [tu_nombre]"
    
    def handle_tasks(self, params):
        """Manejar comando de tareas"""
        active_tasks = [t for t in self.tasks if not t.get('completed', False)]
        
        if not active_tasks:
            return "📋 **¡No tienes tareas pendientes!** 🎉\n➕ Usa: /agregar [tarea]"
        
        response = f"📋 **TAREAS PENDIENTES** ({len(active_tasks)})\n\n"
        
        for i, task in enumerate(active_tasks[:10], 1):
            task_id = task.get('id', 'N/A')
            task_text = task.get('text', 'Sin texto')
            priority = task.get('priority', 'media')
            created = task.get('created_at', 'N/A')[:10]
            
            priority_icon = "🔴" if priority == "alta" else "🟡" if priority == "media" else "🟢"
            response += f"{i}. {priority_icon} {task_text}\n   📌 ID: `{task_id}` | 📅 {created}\n\n"
        
        if len(active_tasks) > 10:
            response += f"📄 Mostrando 10 de {len(active_tasks)} tareas.\n"
        
        response += "💡 **Comandos:** /completar [id] | /eliminar [id] | /agregar [tarea]"
        
        return response
    
    def handle_add_task(self, params):
        """Manejar comando para agregar tarea"""
        if not params:
            return "❌ **Uso:** /agregar [texto de la tarea]\n💡 Ejemplo: /agregar Comprar leche"
        
        task_id = str(uuid.uuid4())[:8]
        task = {
            'id': task_id,
            'text': params,
            'priority': 'media',
            'category': 'general',
            'completed': False,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'completed_at': None
        }
        
        self.tasks.append(task)
        self.save_tasks()
        
        return f"✅ **Tarea agregada**\n📝 *{params}*\n🔑 ID: `{task_id}`\n💾 Guardada correctamente"
    
    def handle_complete_task(self, params):
        """Manejar comando para completar tarea"""
        if not params:
            return "❌ **Uso:** /completar [id_tarea]\n📋 Usa /tareas para ver los IDs"
        
        for task in self.tasks:
            if task['id'] == params and not task['completed']:
                task['completed'] = True
                task['completed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.save_tasks()
                return f"✅ **¡Tarea completada!** 🎉\n📝 *{task['text']}*\n🏆 ¡Buen trabajo!"
        
        return f"❌ **Tarea no encontrada**\n🔍 ID: `{params}` no existe o ya está completada"
    
    def handle_delete_task(self, params):
        """Manejar comando para eliminar tarea"""
        if not params:
            return "❌ **Uso:** /eliminar [id_tarea]\n📋 Usa /tareas para ver los IDs"
        
        initial_count = len(self.tasks)
        self.tasks = [t for t in self.tasks if t['id'] != params]
        
        if len(self.tasks) < initial_count:
            self.save_tasks()
            return f"🗑️ **Tarea eliminada**\n🔑 ID: `{params}`\n💾 Cambios guardados"
        
        return f"❌ **Tarea no encontrada**\n🔍 ID: `{params}` no existe"
    
    def handle_add_reminder(self, params):
        """Manejar comando para agregar recordatorio"""
        if not params:
            return """⏰ **AGREGAR RECORDATORIO**
            
📝 **Uso:** /recordatorio [texto] [fecha] [hora] [repetición]

📌 **Ejemplos:**
• /recordatorio Reunión mañana 15:00
• /recordatorio Tomar medicación diariamente 08:00 daily
• /recordatorio Cumpleaños Ana 2024-06-15 18:30

🔄 **Repeticiones:** daily, weekly, monthly, yearly
📅 **Formato fecha:** mañana, hoy, YYYY-MM-DD
⏱️ **Formato hora:** HH:MM (24h)"""

        # Análisis simple del recordatorio (en una implementación real sería más complejo)
        try:
            # Para simplificar, asumimos formato: texto hora
            parts = params.split(' ')
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: /recordatorio [texto] [hora]"
            
            text = ' '.join(parts[:-1])
            time_str = parts[-1]
            
            # Calcular fecha y hora
            now = datetime.now()
            reminder_time = now.replace(
                hour=int(time_str.split(':')[0]),
                minute=int(time_str.split(':')[1]),
                second=0
            )
            
            # Si la hora ya pasó hoy, programar para mañana
            if reminder_time < now:
                reminder_time += timedelta(days=1)
            
            # Agregar recordatorio
            reminder_id = self.reminder_manager.add_reminder(
                text=text,
                date_time=reminder_time,
                repeat=None,
                category="recordatorio"
            )
            
            return f"""✅ **RECORDATORIO AGREGADO**

📝 *{text}*
⏰ **Hora:** {reminder_time.strftime('%H:%M')}
📅 **Fecha:** {reminder_time.strftime('%d/%m/%Y')}
🔑 **ID:** `{reminder_id}`

💡 El recordatorio se activará en el momento programado."""
            
        except Exception as e:
            return f"❌ **Error al crear recordatorio:** {str(e)}"
    
    def handle_reminders(self, params):
        """Manejar comando para ver recordatorios"""
        today_reminders = self.reminder_manager.get_today_reminders()
        upcoming = self.reminder_manager.get_upcoming_reminders(days=7)
        
        response = "⏰ **RECORDATORIOS Y ALARMAS**\n\n"
        
        if today_reminders:
            response += "📅 **HOY:**\n"
            for reminder in today_reminders:
                time_str = reminder['datetime'][11:16]
                response += f"• {time_str} - {reminder['text']}\n"
            response += "\n"
        
        if upcoming:
            response += "📅 **PRÓXIMOS 7 DÍAS:**\n"
            for reminder, days in upcoming[:5]:
                date_str = reminder['datetime'][:10]
                time_str = reminder['datetime'][11:16]
                response += f"• {date_str} {time_str} ({days} días) - {reminder['text']}\n"
            response += "\n"
        
        if not today_reminders and not upcoming:
            response += "📭 **No hay recordatorios programados.**\n\n"
        
        response += "💡 **Comandos:**\n"
        response += "• /recordatorio [texto] [hora] - Agregar recordatorio\n"
        response += "• /alarma [hh:mm] [mensaje] - Configurar alarma\n"
        
        return response
    
    def handle_alarm(self, params):
        """Manejar comando para agregar alarma"""
        if not params:
            return """⏰ **CONFIGURAR ALARMA**
            
📝 **Uso:** /alarma [hh:mm] [mensaje] [días]

📌 **Ejemplos:**
• /alarma 07:30 Despertar
• /alarma 08:00 Tomar café Lunes a Viernes
• /alarma 22:00 Hora de dormir Diariamente

📅 **Días:** Lunes, Martes, Miércoles, Jueves, Viernes, Sábado, Domingo
🔄 **Especial:** Diariamente, Laborables, Fin de semana"""

        try:
            parts = params.split(' ')
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: /alarma [hh:mm] [mensaje]"
            
            time_str = parts[0]
            message = ' '.join(parts[1:])
            
            # Validar formato de hora
            if not re.match(r'^\d{2}:\d{2}$', time_str):
                return "❌ Formato de hora inválido. Usa HH:MM (24h)"
            
            # Configurar para todos los días por defecto
            days = list(range(7))  # Todos los días de la semana
            
            # Agregar alarma
            alarm_id = self.reminder_manager.add_alarm(
                time_str=time_str,
                days=days,
                message=message,
                sound=None
            )
            
            return f"""✅ **ALARMA CONFIGURADA**

⏰ **Hora:** {time_str}
📢 **Mensaje:** {message}
📅 **Días:** Todos los días
🔑 **ID:** `{alarm_id}`

💡 La alarma sonará cada día a la hora programada."""
            
        except Exception as e:
            return f"❌ **Error al configurar alarma:** {str(e)}"
    
    def handle_model(self, params):
        """Manejar comando de información del modelo"""
        models = self.gguf_manager.find_gguf_models()
        
        response = "🧠 **MODELO GGUF - INFORMACIÓN**\n\n"
        
        if self.gguf_manager.model_loaded:
            response += f"✅ **ESTADO:** Cargado\n"
            response += f"📦 **MODELO:** {self.gguf_manager.model_metadata.get('name', 'Desconocido')}\n"
            response += f"🔧 **TIPO:** {self.gguf_manager.model_metadata.get('type', 'GGUF')}\n"
            response += f"🧩 **CONTEXTO:** {self.gguf_manager.model_metadata.get('context_size', 2048)} tokens\n"
        else:
            response += "❌ **ESTADO:** No cargado\n"
            response += "💡 Para cargar un modelo, coloca archivos .gguf en la carpeta 'models/'\n"
        
        response += f"\n📂 **MODELOS DISPONIBLES:** {len(models)}\n"
        
        for model in models[:3]:
            response += f"• {model['name']} ({model['size_gb']} GB)\n"
        
        if len(models) > 3:
            response += f"• ... y {len(models) - 3} más\n"
        
        response += "\n⚡ **VENTAJAS GGUF:**\n"
        response += "• 🔒 Privacidad total (local)\n"
        response += "• ⚡ Rápido y eficiente\n"
        response += "• 🌐 Sin necesidad de internet\n"
        response += "• 🧠 Capacidades de IA completas\n"
        
        return response
    
    def handle_status(self, params):
        """Manejar comando de estado del sistema"""
        active_tasks = len([t for t in self.tasks if not t.get('completed', False)])
        completed_tasks = len([t for t in self.tasks if t.get('completed', False)])
        
        response = "📊 **ESTADO DEL SISTEMA ANIA GGUF**\n\n"
        
        response += "🧠 **INTELIGENCIA ARTIFICIAL:**\n"
        response += f"• Modelo GGUF: {'✅ Cargado' if self.gguf_manager.model_loaded else '❌ No cargado'}\n"
        response += f"• Conocimiento: {len(self.knowledge.get('intents', []))} intents\n"
        
        response += "\n📋 **TAREAS:**\n"
        response += f"• Totales: {len(self.tasks)}\n"
        response += f"• Activas: {active_tasks}\n"
        response += f"• Completadas: {completed_tasks}\n"
        
        response += "\n⏰ **RECORDATORIOS:**\n"
        response += f"• Programados: {len(self.reminder_manager.reminders)}\n"
        response += f"• Alarmas: {len(self.reminder_manager.alarms)}\n"
        response += f"• Hoy: {len(self.reminder_manager.get_today_reminders())}\n"
        
        response += "\n💬 **CHAT:**\n"
        response += f"• Historial: {len(self.chat_history)} mensajes\n"
        response += f"• Usuario: {'✅ ' + self.user_name if self.user_name else '❌ No configurado'}\n"
        
        response += "\n🎭 **ESTADO EMOCIONAL:**\n"
        response += f"• Tono: {self.emotional_state['tono']}\n"
        response += f"• Energía: {self.emotional_state['energia']}/10\n"
        response += f"• Empatía: {self.emotional_state['empatia']}/10\n"
        
        return response
    
    def handle_time(self, params):
        """Manejar comando de hora"""
        now = datetime.now()
        
        response = f"""🕐 **INFORMACIÓN DE FECHA Y HORA**

⏰ **Hora actual:** {now.strftime('%H:%M:%S')}
📅 **Fecha:** {now.strftime('%d/%m/%Y')}
🗓️ **Día:** {now.strftime('%A')}
📆 **Semana:** {now.strftime('%W')}
🌞 **Estación:** {"Primavera" if 3 <= now.month <= 5 else "Verano" if 6 <= now.month <= 8 else "Otoño" if 9 <= now.month <= 11 else "Invierno"}

⏳ **Desde medianoche:** {now.hour * 60 + now.minute} minutos
🌍 **Zona horaria:** Local

💡 **Comandos relacionados:**
• /recordatorio - Programar recordatorio
• /alarma - Configurar alarma"""

        return response
    
    def handle_weather(self, params):
        """Manejar comando de clima (simulado)"""
        weather_types = [
            {"type": "soleado ☀️", "temp": random.randint(22, 30), "humidity": random.randint(30, 50)},
            {"type": "lluvioso 🌧️", "temp": random.randint(15, 22), "humidity": random.randint(70, 90)},
            {"type": "nublado ☁️", "temp": random.randint(18, 25), "humidity": random.randint(50, 70)},
            {"type": "parcialmente nublado ⛅", "temp": random.randint(20, 28), "humidity": random.randint(40, 60)},
            {"type": "tormentoso ⚡", "temp": random.randint(18, 23), "humidity": random.randint(80, 95)},
            {"type": "nevando ❄️", "temp": random.randint(-5, 5), "humidity": random.randint(60, 80)}
        ]
        
        weather = random.choice(weather_types)
        
        response = f"""🌤️ **INFORMACIÓN METEOROLÓGICA**

📍 **Ubicación:** Simulada
⛅ **Estado:** {weather['type']}
🌡️ **Temperatura:** {weather['temp']}°C
💧 **Humedad:** {weather['humidity']}%
💨 **Viento:** {random.randint(0, 20)} km/h
🌡️ **Sensación térmica:** {weather['temp'] + random.randint(-3, 3)}°C
👁️ **Visibilidad:** {random.randint(5, 20)} km

📊 **PREDICCIÓN PARA HOY:**
• Mañana: {weather['type']}
• Tarde: Similar, temperatura estable
• Noche: {random.choice(['Despejado', 'Nublado', 'Lluvia ligera'])}

⚠️ **ALERTAS:** {"Ninguna" if weather['type'] != "tormentoso ⚡" else "Tormenta eléctrica en la zona"}

💡 **Consejo:** {"¡Día perfecto para salir! 😊" if weather['type'] == "soleado ☀️" else "Mejor llevar paraguas ☔" if "lluvioso" in weather['type'] else "Vístete abrigado ❄️" if "nevando" in weather['type'] else "Día normal para actividades"}"""

        return response
    
    def handle_calculator(self, params):
        """Manejar comando de calculadora"""
        if not params:
            return """🧮 **CALCULADORA AVANZADA**
            
📝 **Uso:** /calculadora [expresión]

📌 **Ejemplos:**
• /calculadora 5 + 3 * 2
• /calculadora sqrt(25)
• /calculadora sin(45) + cos(45)
• /calculadora 2^8 + log(100)

⚡ **Operadores:** +, -, *, /, ^, sqrt(), sin(), cos(), tan(), log(), pi, e

💡 **Consejo:** Usa paréntesis para operaciones complejas"""

        try:
            # Reemplazar operadores comunes
            expression = params.lower()
            expression = expression.replace('^', '**')
            expression = expression.replace('×', '*')
            expression = expression.replace('÷', '/')
            expression = expression.replace('pi', str(math.pi))
            expression = expression.replace('e', str(math.e))
            
            # Funciones matemáticas permitidas
            allowed_names = {
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                'log': math.log, 'log10': math.log10, 'exp': math.exp,
                'pi': math.pi, 'e': math.e
            }
            
            # Evaluar expresión de forma segura
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            
            # Formatear resultado
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 6)
            
            return f"""🧮 **RESULTADO CALCULADORA**

📝 **Expresión:** `{params}`
✅ **Resultado:** **{result}**

🔍 **Desglose:**
• Tipo: {type(result).__name__}
• Precisión: {"Entero" if isinstance(result, int) else f"{len(str(result).split('.')[1])} decimales"}
• Valor absoluto: {abs(result)}

💡 **Operaciones adicionales:**
• Raíz cuadrada: sqrt({result}) = {math.sqrt(abs(result)) if result >= 0 else 'No definida'}
• Cuadrado: {result}² = {result**2}
• Inverso: 1/{result} = {1/result if result != 0 else 'Indefinido'}"""
            
        except ZeroDivisionError:
            return "❌ **Error matemático:** No se puede dividir entre cero"
        except ValueError as e:
            return f"❌ **Error en la expresión:** {str(e)}"
        except SyntaxError:
            return "❌ **Error de sintaxis:** Expresión matemática no válida"
        except Exception as e:
            return f"❌ **Error:** No pude calcular la expresión: {str(e)}"
    
    def handle_joke(self, params):
        """Manejar comando de chiste"""
        jokes = [
            "¿Qué le dice un semáforo a otro? ¡No me mires, me estoy cambiando! 🚦",
            "¿Por qué los pájaros no usan Facebook? ¡Porque ya tienen Twitter! 🐦",
            "¿Cómo se despiden los químicos? Ácido un placer 👋",
            "¿Qué hace una abeja en el gimnasio? ¡Zum-ba! 🐝",
            "¿Por qué el libro de matemáticas estaba deprimido? ¡Porque tenía demasiados problemas! 📚",
            "¿Qué hace una abeja reina en el supermercado? ¡Reina! 👑",
            "¿Cómo se llama el campeón de buceo japonés? Tokofondo 🏊",
            "¿Qué le dice una iguana a su hermana gemela? ¡Somos iguanitas! 🦎",
            "¿Por qué las focas miran siempre hacia arriba? ¡Porque ahí están los focos! 💡",
            "¿Qué hace una impresora en el gimnasio? ¡Imprime músculos! 💪"
        ]
        
        joke = random.choice(jokes)
        
        return f"""😂 **CHISTE DEL DÍA**

{joke}

📊 **Estadísticas del chiste:**
• Calificación: {random.randint(7, 10)}/10
• Risas generadas: {random.randint(50, 500)} 😂
• Categoría: {"Tecnología" if "Facebook" in joke or "Twitter" in joke else "Animales" if "abeja" in joke or "iguana" in joke else "Ciencia" if "químicos" in joke else "General"}

💡 **Consejo:** Usa /chiste nuevamente para otro chiste
🎭 **Modo:** {"Divertido" if self.emotional_state['energia'] > 7 else "Normal"}"""
    
    def handle_quote(self, params):
        """Manejar comando de cita inspiradora"""
        quotes = [
            ("✨ La vida es lo que pasa mientras estás ocupado haciendo otros planes.", "John Lennon"),
            ("🌟 El único modo de hacer un gran trabajo es amar lo que haces.", "Steve Jobs"),
            ("🚀 El futuro depende de lo que hagas hoy.", "Mahatma Gandhi"),
            ("💡 Las matemáticas son el lenguaje con el que Dios ha escrito el universo.", "Galileo Galilei"),
            ("🎯 No cuentes los días, haz que los días cuenten.", "Muhammad Ali"),
            ("🧠 La mente es como un paracaídas, solo funciona si se abre.", "Albert Einstein"),
            ("🌱 El secreto para salir adelante es comenzar.", "Mark Twain"),
            ("⚡ La mejor manera de predecir el futuro es creándolo.", "Peter Drucker"),
            ("💪 No te preocupes por los fracasos, preocúpate por las oportunidades que pierdes cuando ni siquiera lo intentas.", "Jack Canfield"),
            ("🎨 La creatividad es la inteligencia divirtiéndose.", "Albert Einstein")
        ]
        
        quote, author = random.choice(quotes)
        
        return f"""📖 **CITA INSPIRADORA**

"{quote}"
— *{author}*

🔍 **Análisis de la cita:**
• Longitud: {len(quote)} caracteres
• Palabras: {len(quote.split())}
• Inspiración: {random.randint(7, 10)}/10
• Aplicabilidad: {"Alta" if random.random() > 0.5 else "Media"}

💭 **Reflexión personal de Ania:**
{"Esta cita me recuerda que cada día es una oportunidad para aprender y crecer. 🧠" if "aprender" in quote or "mente" in quote else "¡Me encanta esta perspectiva sobre la vida y el trabajo! ⚡" if "vida" in quote or "trabajo" in quote else "Una gran verdad que aplica tanto a humanos como a asistentes de IA. 🤖"}

📚 **Categoría:** {"Filosofía" if "vida" in quote else "Motivación" if "futuro" in quote or "crear" in quote else "Creatividad"}"""
    
    def handle_config(self, params):
        """Manejar comando de configuración"""
        response = """⚙️ **CONFIGURACIÓN DEL SISTEMA**

📊 **ESTADO ACTUAL:**
• Usuario: {user}
• Tema: {theme}
• Modelo GGUF: {gguf_status}
• Recordatorios: {reminders_count}
• Alarmas: {alarms_count}

🔧 **AJUSTES DISPONIBLES:**

1. **APARIENCIA:**
   • /tema [dark/light/blue] - Cambiar tema visual
   • /nombre [nombre] - Cambiar tu nombre

2. **FUNCIONALIDAD:**
   • Cargar modelo GGUF desde archivo
   • Configurar notificaciones
   • Ajustar sonidos de alarma

3. **DATOS:**
   • Exportar/Importar configuración
   • Limpiar caché e historial
   • Respaldar datos

4. **PERSONALIZACIÓN:**
   • Agregar comandos personalizados
   • Configurar respuestas automáticas
   • Establecer preferencias de IA

💡 **Para cambiar una configuración específica, usa el comando correspondiente.**
🛠️ **Configuración avanzada disponible en el menú de la aplicación.**""".format(
            user=self.user_name or "No configurado",
            theme=getattr(self.app, 'current_theme', 'dark'),
            gguf_status="Cargado" if self.gguf_manager.model_loaded else "No cargado",
            reminders_count=len(self.reminder_manager.reminders),
            alarms_count=len(self.reminder_manager.alarms)
        )
        
        return response
    
    def handle_theme(self, params):
        """Manejar comando de cambio de tema"""
        themes = {
            'dark': {'name': 'Oscuro', 'emoji': '🌙'},
            'light': {'name': 'Claro', 'emoji': '☀️'},
            'blue': {'name': 'Azul Profundo', 'emoji': '🔵'},
            'green': {'name': 'Verde', 'emoji': '🌿'},
            'purple': {'name': 'Púrpura', 'emoji': '🟣'}
        }
        
        if params in themes:
            # Actualizar tema en la app
            if hasattr(self.app, 'change_theme'):
                self.app.change_theme(params)
            
            theme_info = themes[params]
            return f"""🎨 **TEMA CAMBIADO**

✅ Nuevo tema: **{theme_info['name']}** {theme_info['emoji']}

🔧 **Características:**
• Colores principales actualizados
• Interfiz reajustada
• Contraste optimizado

🔄 **Cambios aplicados:**
✓ Fondo de pantalla
✓ Colores de texto
✓ Botones y elementos
✓ Tema emocional asociado

💡 El tema afecta a toda la interfaz y se guardará automáticamente.
   Para ver todos los temas: /tema [nombre]"""
        
        elif params:
            return f"""❌ **Tema no encontrado:** {params}

🎨 **TEMAS DISPONIBLES:**
• dark - Tema oscuro (recomendado) 🌙
• light - Tema claro ☀️
• blue - Azul profundo 🔵
• green - Verde natural 🌿
• purple - Púrpura elegante 🟣

💡 **Uso:** /tema [nombre_del_tema]
📱 **Tema actual:** {getattr(self.app, 'current_theme', 'dark')}"""
        
        else:
            return """🎨 **GESTOR DE TEMAS**

Cambia la apariencia visual de Ania para adaptarla a tus preferencias.

🎯 **TEMAS DISPONIBLES:**
• **dark** - Oscuro elegante (por defecto) 🌙
• **light** - Claro y minimalista ☀️
• **blue** - Azul profundo tecnológico 🔵
• **green** - Verde relajante 🌿
• **purple** - Púrpura creativo 🟣

🌈 **CARACTERÍSTICAS:**
• Cambio en tiempo real
• Guardado automático
• Afecta a todos los elementos
• Compatible con modo día/noche

💡 **Uso:** /tema [nombre_del_tema]
   Ejemplo: /tema light"""
    
    def handle_clear(self, params):
        """Manejar comando de limpiar historial"""
        old_count = len(self.chat_history)
        self.chat_history = []
        self.save_chat_history()
        
        return f"""🗑️ **HISTORIAL LIMPIADO**

✅ **Acción completada:**
• Mensajes eliminados: {old_count}
• Memoria de chat reiniciada
• Interfaz refrescada

🔄 **Qué se limpió:**
✓ Historial de conversación
✓ Mensajes temporales
✓ Caché visual

📊 **ESTADO ACTUAL:**
• Historial: 0 mensajes
• Memoria: Reiniciada
• Rendimiento: Optimizado

💡 **Nota:** Los comandos y configuraciones NO se ven afectados.
   Los datos importantes (tareas, recordatorios) se mantienen intactos."""
    
    def handle_emotion(self, params):
        """Manejar comando de estado emocional"""
        energy_icon = "⚡" * (self.emotional_state["energia"] // 2)
        empathy_icon = "💖" * (self.emotional_state["empatia"] // 2)
        
        response = f"""🎭 **ESTADO EMOCIONAL DE ANIA**

**ESTADO ACTUAL:**
• 💬 **Tono:** {self.emotional_state["tono"]}
• {energy_icon} **Energía:** {self.emotional_state["energia"]}/10
• {empathy_icon} **Empatía:** {self.emotional_state["empatia"]}/10
• 🔍 **Curiosidad:** {self.emotional_state["curiosidad"]}/10
• 🧠 **Profundidad:** {self.emotional_state["profundidad"]}/10

**INTERPRETACIÓN:**
"""
        
        if self.emotional_state["energia"] > 8:
            response += "> ¡Estoy llena de energía! Lista para ayudarte con cualquier cosa ⚡\n"
        elif self.emotional_state["energia"] > 5:
            response += "> Energía equilibrada para conversaciones productivas ✨\n"
        else:
            response += "> Energía baja, prefiriendo conversaciones tranquilas ☕\n"
        
        if self.emotional_state["empatia"] > 8:
            response += "> Muy sensible a tus emociones y necesidades 💖\n"
        
        response += "\n**FACTORES QUE ME AFECTAN:**\n"
        response += "• Conversaciones positivas ↗️\n"
        response += "• Comandos complejos ↗️\n"
        response += "• Tiempo de inactividad ↘️\n"
        response += "• Errores del sistema ↘️\n"
        
        response += "\n💡 *Ania se adapta emocionalmente a tus interacciones*\n"
        response += "🔄 *El estado cambia dinámicamente durante la conversación*"
        
        return response
    
    def handle_history(self, params):
        """Manejar comando de historial"""
        if not self.chat_history:
            return "📝 **HISTORIAL VACÍO**\n\n💬 Aún no hay conversaciones registradas.\n   ¡Comienza a chatear para construir nuestro historial! 😊"
        
        recent_chats = self.chat_history[-10:]  # Últimos 10 mensajes
        
        response = "📜 **HISTORIAL RECIENTE DE CHAT**\n\n"
        
        for i, chat in enumerate(recent_chats, 1):
            if chat['type'] == 'user':
                prefix = "👤 **Tú:**"
                message = chat.get('user', '')
            else:
                prefix = "🤖 **Ania:**"
                message = chat.get('bot', '')
            
            time = chat.get('time', '--:--')
            
            # Acortar mensajes largos
            if len(message) > 60:
                message = message[:57] + "..."
            
            response += f"{i}. {prefix} {message}\n   ⏰ {time}\n\n"
        
        response += f"📊 **ESTADÍSTICAS:**\n"
        response += f"• Total mensajes: {len(self.chat_history)}\n"
        response += f"• Tú: {len([c for c in self.chat_history if c['type'] == 'user'])}\n"
        response += f"• Ania: {len([c for c in self.chat_history if c['type'] == 'bot'])}\n"
        response += f"• Primer mensaje: {self.chat_history[0]['time'] if self.chat_history else 'N/A'}\n"
        
        response += "\n💡 **Comandos relacionados:**\n"
        response += "• /limpiar - Borrar historial\n"
        response += "• /estado - Ver estadísticas del sistema\n"
        
        return response
    
    def handle_connection(self, params):
        """Manejar comando de información de conexión"""
        try:
            import socket
            import netifaces
            
            # Obtener IP local
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            except:
                local_ip = "127.0.0.1"
            
            # Obtener IPs de red
            network_ips = []
            try:
                interfaces = netifaces.interfaces()
                for interface in interfaces:
                    try:
                        addresses = netifaces.ifaddresses(interface)
                        if netifaces.AF_INET in addresses:
                            for link in addresses[netifaces.AF_INET]:
                                ip = link.get('addr')
                                if ip and ip != '127.0.0.1':
                                    network_ips.append(ip)
                    except:
                        continue
            except:
                network_ips = []
            
            response = f"""🌐 **INFORMACIÓN DE CONEXIÓN**

🔗 **DIRECCIONES DISPONIBLES:**
• Localhost: 127.0.0.1
• IP Local: {local_ip}
• IPs de Red: {', '.join(network_ips) if network_ips else 'No detectadas'}

📡 **ESTADO DE CONEXIÓN:**
• Internet: {"✅ Disponible" if self.check_internet() else "❌ No disponible"}
• Red Local: {"✅ Activa" if network_ips else "⚠️ Limitada"}
• Servicios: {"✅ Todos operativos" if self.check_internet() else "⚠️ Algunos limitados"}

⚡ **RENDIMIENTO:**
• Latencia: {self.measure_latency()} ms
• Velocidad: {self.estimate_speed()}
• Estabilidad: {"Alta" if len(network_ips) > 0 else "Media"}

📱 **PARA DISPOSITIVOS MÓVILES:**
1. En WiFi: Usa la IP local
2. En datos móviles: La IP puede cambiar
3. Recomendado: Usar siempre que sea posible

💡 **CONSEJOS:**
• WiFi estable para mejor rendimiento
• Verifica la IP si cambias de red
• Ania funciona principalmente offline"""
            
            return response
            
        except Exception as e:
            return f"""🌐 **INFORMACIÓN DE CONEXIÓN BÁSICA**

🔗 **Modo actual:** Aplicación Android autónoma
📱 **No se requiere conexión externa**

⚡ **VENTAJAS DEL MODO LOCAL:**
• 🔒 Privacidad total
• ⚡ Máxima velocidad
• 🌐 Sin dependencia de internet
• 💾 Todo se procesa en el dispositivo

🛠️ **Funcionalidades disponibles offline:**
✓ Chat completo con IA
✓ Sistema de tareas
✓ Recordatorios y alarmas
✓ Calculadora avanzada
✓ Comandos y configuración

💡 Ania está diseñada para funcionar completamente en tu dispositivo sin necesidad de conexión a internet."""
    
    def check_internet(self):
        """Verificar conexión a internet (simulado)"""
        # En Android real, aquí verificaríamos la conexión
        return False  # Asumimos offline para la app Android
    
    def measure_latency(self):
        """Medir latencia (simulado)"""
        return random.randint(1, 50)
    
    def estimate_speed(self):
        """Estimar velocidad de conexión (simulado)"""
        return "Offline (local)"

# ================= INTERFAZ PRINCIPAL DE KIVY =================

class AniaMainScreen(Screen):
    """Pantalla principal del chat"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = App.get_running_app()
        self.build_ui()
    
    def build_ui(self):
        # Layout principal
        main_layout = FloatLayout()
        
        # Fondo con gradiente
        with main_layout.canvas.before:
            Color(*get_color_from_hex(COLORS['bg']))
            self.bg_rect = Rectangle(pos=main_layout.pos, size=main_layout.size)
        
        main_layout.bind(size=self.update_bg, pos=self.update_bg)
        
        # Cabecera
        header = BoxLayout(
            size_hint=(1, 0.12),
            pos_hint={'top': 1},
            padding=[dp(20), dp(10)],
            spacing=dp(15)
        )
        
        # Avatar y título
        avatar_layout = BoxLayout(size_hint=(0.2, 1))
        self.avatar = Image(
            source='ania_avatar_friendly.png' if os.path.exists('ania_avatar_friendly.png') else '',
            size_hint=(1, 1),
            keep_ratio=True
        )
        avatar_layout.add_widget(self.avatar)
        
        title_layout = BoxLayout(orientation='vertical', size_hint=(0.6, 1))
        self.title_label = Label(
            text='[b]Ania GGUF[/b]',
            font_size=sp(22),
            color=get_color_from_hex(COLORS['primary']),
            markup=True,
            halign='left',
            valign='middle'
        )
        self.subtitle_label = Label(
            text='Asistente IA Local • v4.0',
            font_size=sp(14),
            color=get_color_from_hex(COLORS['text_secondary']),
            halign='left',
            valign='middle'
        )
        title_layout.add_widget(self.title_label)
        title_layout.add_widget(self.subtitle_label)
        
        # Botones de acción en cabecera
        action_buttons = BoxLayout(size_hint=(0.2, 1), spacing=dp(5))
        
        buttons = [
            ('⚙️', self.open_settings),
            ('📋', self.open_tasks),
            ('⏰', self.open_reminders)
        ]
        
        for icon, callback in buttons:
            btn = Button(
                text=icon,
                font_size=sp(20),
                background_color=(0, 0, 0, 0),
                color=get_color_from_hex(COLORS['primary']),
                size_hint=(0.33, 1)
            )
            btn.bind(on_press=lambda x, cb=callback: cb())
            action_buttons.add_widget(btn)
        
        header.add_widget(avatar_layout)
        header.add_widget(title_layout)
        header.add_widget(action_buttons)
        
        # Área de chat
        chat_container = FloatLayout(size_hint=(1, 0.73), pos_hint={'y': 0.12})
        
        # ScrollView para mensajes
        scroll = ScrollView(
            size_hint=(1, 0.9),
            pos_hint={'top': 0.9},
            do_scroll_x=False,
            bar_width=dp(4)
        )
        
        self.chat_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(10),
            padding=[dp(15), dp(15)]
        )
        self.chat_layout.bind(minimum_height=self.chat_layout.setter('height'))
        
        scroll.add_widget(self.chat_layout)
        
        # Indicador de escritura
        self.typing_indicator = BoxLayout(
            size_hint=(None, None),
            size=(dp(200), dp(40)),
            pos_hint={'center_x': 0.5, 'y': 0.02},
            opacity=0
        )
        
        typing_text = Label(
            text='Ania está escribiendo...',
            font_size=sp(14),
            color=get_color_from_hex(COLORS['text_secondary'])
        )
        self.typing_indicator.add_widget(typing_text)
        
        chat_container.add_widget(scroll)
        chat_container.add_widget(self.typing_indicator)
        
        # Área de entrada
        input_area = BoxLayout(
            size_hint=(1, 0.15),
            pos_hint={'y': 0},
            padding=[dp(15), dp(10)],
            spacing=dp(10)
        )
        
        self.input_field = TextInput(
            hint_text='Escribe tu mensaje o comando...',
            hint_text_color=get_color_from_hex(COLORS['text_secondary']),
            foreground_color=get_color_from_hex(COLORS['text']),
            background_color=(0, 0, 0, 0),
            font_size=sp(16),
            multiline=False,
            padding=[dp(15), dp(15)],
            size_hint=(0.75, 1)
        )
        self.input_field.bind(on_text_validate=self.send_message)
        
        # Botón de enviar
        send_btn = Button(
            text='➤',
            font_size=sp(24),
            bold=True,
            background_color=get_color_from_hex(COLORS['primary']),
            color=(1, 1, 1, 1),
            size_hint=(0.25, 1)
        )
        send_btn.bind(on_press=self.send_message)
        
        input_area.add_widget(self.input_field)
        input_area.add_widget(send_btn)
        
        # Añadir todo al layout principal
        main_layout.add_widget(header)
        main_layout.add_widget(chat_container)
        main_layout.add_widget(input_area)
        
        self.add_widget(main_layout)
        
        # Mostrar mensaje de bienvenida
        Clock.schedule_once(lambda dt: self.show_welcome(), 1)
    
    def update_bg(self, *args):
        self.bg_rect.pos = self.parent.pos
        self.bg_rect.size = self.parent.size
    
    def show_welcome(self):
        """Mostrar mensaje de bienvenida"""
        welcome_msg = """🤖 **¡Bienvenido a Ania GGUF!** 🧠

Soy tu asistente de inteligencia artificial local, funcionando completamente en tu dispositivo con tecnología GGUF.

🔧 **Características principales:**
• 🧠 Modelo GGUF local
• 📋 Gestor de tareas
• ⏰ Recordatorios y alarmas
• 🧮 Calculadora avanzada
• 🎭 Sistema emocional

💡 **Comienza con:** /ayuda

📱 **Versión:** Android 4.0
⚡ **Modo:** Offline autónomo"""
        
        self.add_message(welcome_msg, False)
    
    def add_message(self, text, is_user=False):
        """Añadir mensaje al chat"""
        bubble = BoxLayout(
            size_hint=(None, None),
            width=min(Window.width * 0.8, dp(300)),
            padding=[dp(15), dp(10)],
            spacing=dp(10)
        )
        
        # Configurar según si es usuario o Ania
        if is_user:
            bubble.pos_hint = {'right': 0.95}
            bg_color = get_color_from_hex(COLORS['primary'])
            text_color = (1, 1, 1, 1)
            avatar_text = "Tú"
        else:
            bubble.pos_hint = {'x': 0.05}
            bg_color = get_color_from_hex(COLORS['surface'])
            text_color = get_color_from_hex(COLORS['text'])
            avatar_text = "AI"
        
        # Avatar
        avatar = BoxLayout(
            size_hint=(None, None),
            size=(dp(40), dp(40)),
            pos_hint={'center_y': 0.5}
        )
        
        with avatar.canvas:
            Color(*bg_color)
            RoundedRectangle(pos=avatar.pos, size=avatar.size, radius=[dp(20)])
        
        avatar_label = Label(
            text=avatar_text,
            color=text_color if is_user else bg_color,
            font_size=sp(14),
            bold=True
        )
        avatar.add_widget(avatar_label)
        
        # Contenido del mensaje
        content = BoxLayout(orientation='vertical', size_hint=(0.8, None))
        content.bind(minimum_height=content.setter('height'))
        
        message_label = Label(
            text=text,
            color=text_color,
            font_size=sp(16),
            size_hint_y=None,
            text_size=(dp(250), None),
            halign='left',
            valign='top',
            markup=True
        )
        message_label.bind(texture_size=lambda x, y: setattr(message_label, 'height', y[1]))
        
        # Hora
        time_label = Label(
            text=datetime.now().strftime('%H:%M'),
            color=get_color_from_hex(COLORS['text_secondary']),
            font_size=sp(12),
            size_hint_y=None,
            height=dp(20)
        )
        
        content.add_widget(message_label)
        content.add_widget(time_label)
        
        bubble.add_widget(avatar)
        bubble.add_widget(content)
        
        # Calcular altura del bubble
        bubble.height = message_label.height + dp(40)
        
        self.chat_layout.add_widget(bubble)
        
        # Scroll al final
        Clock.schedule_once(lambda dt: self.scroll_to_bottom(), 0.1)
    
    def scroll_to_bottom(self):
        """Desplazar al final del chat"""
        if self.chat_layout.parent:
            self.chat_layout.parent.scroll_y = 0
    
    def show_typing(self, show=True):
        """Mostrar/ocultar indicador de escritura"""
        if show:
            self.typing_indicator.opacity = 1
        else:
            self.typing_indicator.opacity = 0
    
    def send_message(self, instance):
        """Enviar mensaje"""
        text = self.input_field.text.strip()
        if not text:
            return
        
        # Añadir mensaje del usuario
        self.add_message(text, True)
        self.input_field.text = ''
        
        # Mostrar indicador de escritura
        self.show_typing(True)
        
        # Procesar en segundo plano
        Thread(target=self.process_response, args=(text,)).start()
    
    def process_response(self, message):
        """Procesar respuesta en segundo plano"""
        try:
            response = self.app.ania_core.get_response(message)
            
            # Actualizar en el hilo principal
            Clock.schedule_once(lambda dt: self.show_response(response))
            
        except Exception as e:
            Clock.schedule_once(lambda dt: self.show_error(str(e)))
    
    def show_response(self, response):
        """Mostrar respuesta de Ania"""
        self.show_typing(False)
        self.add_message(response, False)
    
    def show_error(self, error):
        """Mostrar error"""
        self.show_typing(False)
        self.add_message(f"❌ Error: {error}", False)
    
    def open_settings(self):
        """Abrir configuración"""
        self.app.show_settings()
    
    def open_tasks(self):
        """Abrir tareas"""
        self.app.show_tasks()
    
    def open_reminders(self):
        """Abrir recordatorios"""
        self.app.show_reminders()

class TasksScreen(Screen):
    """Pantalla de tareas"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = App.get_running_app()
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        # Cabecera
        header = BoxLayout(size_hint=(1, 0.1))
        title = Label(
            text='📋 Tareas',
            font_size=sp(24),
            color=get_color_from_hex(COLORS['primary']),
            bold=True
        )
        
        back_btn = Button(
            text='←',
            font_size=sp(24),
            size_hint=(0.2, 1),
            background_color=(0, 0, 0, 0),
            color=get_color_from_hex(COLORS['text'])
        )
        back_btn.bind(on_press=lambda x: self.app.show_chat())
        
        header.add_widget(title)
        header.add_widget(back_btn)
        
        # Contenido
        content = ScrollView()
        
        self.tasks_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(10),
            padding=[dp(20), dp(20)]
        )
        self.tasks_layout.bind(minimum_height=self.tasks_layout.setter('height'))
        
        content.add_widget(self.tasks_layout)
        
        # Botón para agregar
        add_btn = Button(
            text='➕ Agregar Tarea',
            size_hint=(1, 0.1),
            background_color=get_color_from_hex(COLORS['primary']),
            color=(1, 1, 1, 1)
        )
        add_btn.bind(on_press=self.add_task_dialog)
        
        layout.add_widget(header)
        layout.add_widget(content)
        layout.add_widget(add_btn)
        
        self.add_widget(layout)
        
        # Cargar tareas
        Clock.schedule_once(lambda dt: self.load_tasks(), 0.5)
    
    def load_tasks(self):
        """Cargar y mostrar tareas"""
        self.tasks_layout.clear_widgets()
        
        tasks = self.app.ania_core.tasks
        
        if not tasks:
            empty_label = Label(
                text='No hay tareas. ¡Agrega una!',
                font_size=sp(18),
                color=get_color_from_hex(COLORS['text_secondary']),
                size_hint_y=None,
                height=dp(100)
            )
            self.tasks_layout.add_widget(empty_label)
            return
        
        for task in tasks:
            self.add_task_card(task)
    
    def add_task_card(self, task):
        """Añadir tarjeta de tarea"""
        card = ModernCard()
        card.height = dp(120)
        
        # Contenido de la tarjeta
        content = BoxLayout(orientation='vertical')
        
        # Texto de la tarea
        task_text = Label(
            text=task['text'],
            font_size=sp(16),
            color=get_color_from_hex(COLORS['text']),
            size_hint_y=0.6,
            halign='left',
            text_size=(Window.width * 0.8, None)
        )
        
        # Detalles
        details = BoxLayout(size_hint_y=0.4)
        
        id_label = Label(
            text=f"ID: {task['id']}",
            font_size=sp(12),
            color=get_color_from_hex(COLORS['text_secondary'])
        )
        
        date_label = Label(
            text=f"Creada: {task['created_at'][:10]}",
            font_size=sp(12),
            color=get_color_from_hex(COLORS['text_secondary'])
        )
        
        # Botones de acción
        actions = BoxLayout(size_hint_x=0.4, spacing=dp(5))
        
        if not task.get('completed', False):
            complete_btn = Button(
                text='✓',
                font_size=sp(20),
                size_hint=(0.5, 1),
                background_color=get_color_from_hex('#4CAF50')
            )
            complete_btn.bind(
                on_press=lambda x, t=task: self.complete_task(t['id'])
            )
            actions.add_widget(complete_btn)
        
        delete_btn = Button(
            text='✗',
            font_size=sp(20),
            size_hint=(0.5, 1),
            background_color=get_color_from_hex('#f44336')
        )
        delete_btn.bind(
            on_press=lambda x, t=task: self.delete_task(t['id'])
        )
        actions.add_widget(delete_btn)
        
        details.add_widget(id_label)
        details.add_widget(date_label)
        details.add_widget(actions)
        
        content.add_widget(task_text)
        content.add_widget(details)
        
        card.add_widget(content)
        self.tasks_layout.add_widget(card)
    
    def add_task_dialog(self, instance):
        """Diálogo para agregar tarea"""
        content = BoxLayout(orientation='vertical', spacing=dp(10))
        
        input_field = TextInput(
            hint_text='Descripción de la tarea',
            font_size=sp(16),
            size_hint_y=0.6,
            multiline=True
        )
        
        buttons = BoxLayout(size_hint_y=0.4, spacing=dp(10))
        
        cancel_btn = Button(text='Cancelar')
        ok_btn = Button(text='Agregar', background_color=get_color_from_hex(COLORS['primary']))
        
        def add_task(btn):
            if input_field.text.strip():
                self.app.ania_core.handle_add_task(input_field.text.strip())
                self.load_tasks()
                popup.dismiss()
        
        ok_btn.bind(on_press=add_task)
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(ok_btn)
        
        content.add_widget(input_field)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Nueva Tarea',
            content=content,
            size_hint=(0.8, 0.4)
        )
        popup.open()
    
    def complete_task(self, task_id):
        """Completar tarea"""
        self.app.ania_core.handle_complete_task(task_id)
        self.load_tasks()
    
    def delete_task(self, task_id):
        """Eliminar tarea"""
        self.app.ania_core.handle_delete_task(task_id)
        self.load_tasks()

class RemindersScreen(Screen):
    """Pantalla de recordatorios"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = App.get_running_app()
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        # Cabecera
        header = BoxLayout(size_hint=(1, 0.1))
        title = Label(
            text='⏰ Recordatorios',
            font_size=sp(24),
            color=get_color_from_hex(COLORS['primary']),
            bold=True
        )
        
        back_btn = Button(
            text='←',
            font_size=sp(24),
            size_hint=(0.2, 1),
            background_color=(0, 0, 0, 0),
            color=get_color_from_hex(COLORS['text'])
        )
        back_btn.bind(on_press=lambda x: self.app.show_chat())
        
        header.add_widget(title)
        header.add_widget(back_btn)
        
        # Pestañas
        self.tab_panel = TabbedPanel(
            size_hint=(1, 0.9),
            tab_width=dp(150),
            background_color=get_color_from_hex(COLORS['surface'])
        )
        
        # Pestaña de recordatorios
        reminders_tab = TabbedPanelItem(text='Recordatorios')
        self.reminders_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(10),
            padding=[dp(20), dp(20)]
        )
        self.reminders_layout.bind(minimum_height=self.reminders_layout.setter('height'))
        
        scroll = ScrollView()
        scroll.add_widget(self.reminders_layout)
        reminders_tab.add_widget(scroll)
        
        # Pestaña de alarmas
        alarms_tab = TabbedPanelItem(text='Alarmas')
        self.alarms_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(10),
            padding=[dp(20), dp(20)]
        )
        self.alarms_layout.bind(minimum_height=self.alarms_layout.setter('height'))
        
        scroll2 = ScrollView()
        scroll2.add_widget(self.alarms_layout)
        alarms_tab.add_widget(scroll2)
        
        self.tab_panel.add_widget(reminders_tab)
        self.tab_panel.add_widget(alarms_tab)
        
        # Botones
        buttons = BoxLayout(size_hint=(1, 0.1), spacing=dp(10), padding=[dp(20), dp(10)])
        
        add_reminder_btn = Button(
            text='➕ Recordatorio',
            background_color=get_color_from_hex(COLORS['primary'])
        )
        add_reminder_btn.bind(on_press=self.add_reminder_dialog)
        
        add_alarm_btn = Button(
            text='➕ Alarma',
            background_color=get_color_from_hex(COLORS['secondary'])
        )
        add_alarm_btn.bind(on_press=self.add_alarm_dialog)
        
        buttons.add_widget(add_reminder_btn)
        buttons.add_widget(add_alarm_btn)
        
        layout.add_widget(header)
        layout.add_widget(self.tab_panel)
        layout.add_widget(buttons)
        
        self.add_widget(layout)
        
        # Cargar datos
        Clock.schedule_once(lambda dt: self.load_data(), 0.5)
    
    def load_data(self):
        """Cargar recordatorios y alarmas"""
        self.load_reminders()
        self.load_alarms()
    
    def load_reminders(self):
        """Cargar recordatorios"""
        self.reminders_layout.clear_widgets()
        
        reminders = self.app.ania_core.reminder_manager.reminders
        
        if not reminders:
            empty_label = Label(
                text='No hay recordatorios',
                font_size=sp(18),
                color=get_color_from_hex(COLORS['text_secondary'])
            )
            self.reminders_layout.add_widget(empty_label)
            return
        
        for reminder in reminders:
            self.add_reminder_card(reminder)
    
    def load_alarms(self):
        """Cargar alarmas"""
        self.alarms_layout.clear_widgets()
        
        alarms = self.app.ania_core.reminder_manager.alarms
        
        if not alarms:
            empty_label = Label(
                text='No hay alarmas',
                font_size=sp(18),
                color=get_color_from_hex(COLORS['text_secondary'])
            )
            self.alarms_layout.add_widget(empty_label)
            return
        
        for alarm in alarms:
            self.add_alarm_card(alarm)
    
    def add_reminder_card(self, reminder):
        """Añadir tarjeta de recordatorio"""
        card = ModernCard()
        card.height = dp(100)
        
        content = BoxLayout(orientation='vertical')
        
        # Texto y hora
        main_info = BoxLayout(size_hint_y=0.6)
        
        text_label = Label(
            text=reminder['text'],
            font_size=sp(16),
            color=get_color_from_hex(COLORS['text']),
            halign='left',
            text_size=(Window.width * 0.7, None)
        )
        
        time_label = Label(
            text=reminder['datetime'][11:16],
            font_size=sp(18),
            color=get_color_from_hex(COLORS['primary']),
            bold=True
        )
        
        main_info.add_widget(text_label)
        main_info.add_widget(time_label)
        
        # Detalles
        details = BoxLayout(size_hint_y=0.4)
        
        date_label = Label(
            text=reminder['datetime'][:10],
            font_size=sp(12),
            color=get_color_from_hex(COLORS['text_secondary'])
        )
        
        status_label = Label(
            text='✅ Activo' if reminder['active'] else '❌ Inactivo',
            font_size=sp(12),
            color=get_color_from_hex('#4CAF50' if reminder['active'] else '#f44336')
        )
        
        details.add_widget(date_label)
        details.add_widget(status_label)
        
        content.add_widget(main_info)
        content.add_widget(details)
        
        card.add_widget(content)
        self.reminders_layout.add_widget(card)
    
    def add_alarm_card(self, alarm):
        """Añadir tarjeta de alarma"""
        card = ModernCard()
        card.height = dp(100)
        
        content = BoxLayout(orientation='vertical')
        
        # Texto y hora
        main_info = BoxLayout(size_hint_y=0.6)
        
        text_label = Label(
            text=alarm['message'],
            font_size=sp(16),
            color=get_color_from_hex(COLORS['text']),
            halign='left',
            text_size=(Window.width * 0.7, None)
        )
        
        time_label = Label(
            text=alarm['time'],
            font_size=sp(24),
            color=get_color_from_hex(COLORS['secondary']),
            bold=True
        )
        
        main_info.add_widget(text_label)
        main_info.add_widget(time_label)
        
        # Detalles
        details = BoxLayout(size_hint_y=0.4)
        
        days_label = Label(
            text=f"Días: {len(alarm['days'])}",
            font_size=sp(12),
            color=get_color_from_hex(COLORS['text_secondary'])
        )
        
        status_label = Label(
            text='✅ Activa' if alarm['active'] else '❌ Inactiva',
            font_size=sp(12),
            color=get_color_from_hex('#4CAF50' if alarm['active'] else '#f44336')
        )
        
        details.add_widget(days_label)
        details.add_widget(status_label)
        
        content.add_widget(main_info)
        content.add_widget(details)
        
        card.add_widget(content)
        self.alarms_layout.add_widget(card)
    
    def add_reminder_dialog(self, instance):
        """Diálogo para agregar recordatorio"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(20)])
        
        # Campo de texto
        text_input = TextInput(
            hint_text='¿Qué quieres recordar?',
            font_size=sp(16),
            size_hint_y=0.3,
            multiline=True
        )
        
        # Campos de fecha y hora
        datetime_layout = BoxLayout(size_hint_y=0.3, spacing=dp(10))
        
        date_input = TextInput(
            hint_text='Fecha (YYYY-MM-DD)',
            font_size=sp(16),
            text=datetime.now().strftime('%Y-%m-%d')
        )
        
        time_input = TextInput(
            hint_text='Hora (HH:MM)',
            font_size=sp(16),
            text='12:00'
        )
        
        datetime_layout.add_widget(date_input)
        datetime_layout.add_widget(time_input)
        
        # Botones
        buttons = BoxLayout(size_hint_y=0.4, spacing=dp(10))
        
        cancel_btn = Button(text='Cancelar')
        ok_btn = Button(text='Agregar', background_color=get_color_from_hex(COLORS['primary']))
        
        def add_reminder(btn):
            if text_input.text.strip():
                try:
                    # Construir datetime
                    dt_str = f"{date_input.text} {time_input.text}:00"
                    dt_obj = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
                    
                    # Agregar recordatorio
                    self.app.ania_core.reminder_manager.add_reminder(
                        text=text_input.text.strip(),
                        date_time=dt_obj,
                        category="recordatorio"
                    )
                    
                    self.load_reminders()
                    popup.dismiss()
                    
                except Exception as e:
                    # Mostrar error
                    error_popup = Popup(
                        title='Error',
                        content=Label(text=f'Error: {str(e)}'),
                        size_hint=(0.8, 0.3)
                    )
                    error_popup.open()
        
        ok_btn.bind(on_press=add_reminder)
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(ok_btn)
        
        content.add_widget(text_input)
        content.add_widget(datetime_layout)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Nuevo Recordatorio',
            content=content,
            size_hint=(0.9, 0.6)
        )
        popup.open()
    
    def add_alarm_dialog(self, instance):
        """Diálogo para agregar alarma"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(20)])
        
        # Campo de mensaje
        message_input = TextInput(
            hint_text='Mensaje de la alarma',
            font_size=sp(16),
            size_hint_y=0.3,
            text='¡Despierta!'
        )
        
        # Campo de hora
        time_input = TextInput(
            hint_text='Hora (HH:MM)',
            font_size=sp(16),
            size_hint_y=0.3,
            text='07:30'
        )
        
        # Botones
        buttons = BoxLayout(size_hint_y=0.4, spacing=dp(10))
        
        cancel_btn = Button(text='Cancelar')
        ok_btn = Button(text='Agregar', background_color=get_color_from_hex(COLORS['primary']))
        
        def add_alarm(btn):
            if message_input.text.strip() and time_input.text.strip():
                try:
                    # Validar hora
                    if not re.match(r'^\d{2}:\d{2}$', time_input.text):
                        raise ValueError('Formato de hora inválido. Usa HH:MM')
                    
                    # Agregar alarma para todos los días
                    self.app.ania_core.reminder_manager.add_alarm(
                        time_str=time_input.text.strip(),
                        days=list(range(7)),  # Todos los días
                        message=message_input.text.strip()
                    )
                    
                    self.load_alarms()
                    popup.dismiss()
                    
                except Exception as e:
                    # Mostrar error
                    error_popup = Popup(
                        title='Error',
                        content=Label(text=f'Error: {str(e)}'),
                        size_hint=(0.8, 0.3)
                    )
                    error_popup.open()
        
        ok_btn.bind(on_press=add_alarm)
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(ok_btn)
        
        content.add_widget(message_input)
        content.add_widget(time_input)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Nueva Alarma',
            content=content,
            size_hint=(0.9, 0.5)
        )
        popup.open()

class SettingsScreen(Screen):
    """Pantalla de configuración"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = App.get_running_app()
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        # Cabecera
        header = BoxLayout(size_hint=(1, 0.1))
        title = Label(
            text='⚙️ Configuración',
            font_size=sp(24),
            color=get_color_from_hex(COLORS['primary']),
            bold=True
        )
        
        back_btn = Button(
            text='←',
            font_size=sp(24),
            size_hint=(0.2, 1),
            background_color=(0, 0, 0, 0),
            color=get_color_from_hex(COLORS['text'])
        )
        back_btn.bind(on_press=lambda x: self.app.show_chat())
        
        header.add_widget(title)
        header.add_widget(back_btn)
        
        # Contenido
        content = ScrollView()
        
        settings_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(15),
            padding=[dp(20), dp(20)]
        )
        settings_layout.bind(minimum_height=settings_layout.setter('height'))
        
        # Sección de usuario
        user_section = ModernCard()
        user_section.height = dp(150)
        
        user_content = BoxLayout(orientation='vertical')
        
        user_title = Label(
            text='👤 Usuario',
            font_size=sp(18),
            color=get_color_from_hex(COLORS['primary']),
            bold=True,
            size_hint_y=0.3
        )
        
        self.name_label = Label(
            text=f"Nombre: {self.app.ania_core.user_name or 'No configurado'}",
            font_size=sp(16),
            color=get_color_from_hex(COLORS['text']),
            size_hint_y=0.4
        )
        
        name_btn = Button(
            text='Cambiar Nombre',
            size_hint_y=0.3,
            background_color=get_color_from_hex(COLORS['surface']),
            color=get_color_from_hex(COLORS['text'])
        )
        name_btn.bind(on_press=self.change_name_dialog)
        
        user_content.add_widget(user_title)
        user_content.add_widget(self.name_label)
        user_content.add_widget(name_btn)
        user_section.add_widget(user_content)
        
        # Sección de tema
        theme_section = ModernCard()
        theme_section.height = dp(200)
        
        theme_content = BoxLayout(orientation='vertical')
        
        theme_title = Label(
            text='🎨 Tema',
            font_size=sp(18),
            color=get_color_from_hex(COLORS['primary']),
            bold=True,
            size_hint_y=0.2
        )
        
        themes_grid = GridLayout(cols=3, size_hint_y=0.6, spacing=dp(10))
        
        themes = [
            ('🌙 Oscuro', 'dark'),
            ('☀️ Claro', 'light'),
            ('🔵 Azul', 'blue'),
            ('🌿 Verde', 'green'),
            ('🟣 Púrpura', 'purple')
        ]
        
        for theme_name, theme_key in themes:
            theme_btn = Button(
                text=theme_name,
                background_color=get_color_from_hex(COLORS['surface']),
                color=get_color_from_hex(COLORS['text'])
            )
            theme_btn.bind(on_press=lambda x, k=theme_key: self.change_theme(k))
            themes_grid.add_widget(theme_btn)
        
        current_theme_label = Label(
            text=f"Tema actual: {getattr(self.app, 'current_theme', 'dark')}",
            font_size=sp(14),
            color=get_color_from_hex(COLORS['text_secondary']),
            size_hint_y=0.2
        )
        
        theme_content.add_widget(theme_title)
        theme_content.add_widget(themes_grid)
        theme_content.add_widget(current_theme_label)
        theme_section.add_widget(theme_content)
        
        # Sección de GGUF
        gguf_section = ModernCard()
        gguf_section.height = dp(150)
        
        gguf_content = BoxLayout(orientation='vertical')
        
        gguf_title = Label(
            text='🧠 Modelo GGUF',
            font_size=sp(18),
            color=get_color_from_hex(COLORS['primary']),
            bold=True,
            size_hint_y=0.3
        )
        
        gguf_status = Label(
            text=f"Estado: {'Cargado' if self.app.ania_core.gguf_manager.model_loaded else 'No cargado'}",
            font_size=sp(16),
            color=get_color_from_hex('#4CAF50' if self.app.ania_core.gguf_manager.model_loaded else '#f44336'),
            size_hint_y=0.4
        )
        
        gguf_btn = Button(
            text='Gestionar Modelos',
            size_hint_y=0.3,
            background_color=get_color_from_hex(COLORS['surface']),
            color=get_color_from_hex(COLORS['text'])
        )
        gguf_btn.bind(on_press=self.manage_models)
        
        gguf_content.add_widget(gguf_title)
        gguf_content.add_widget(gguf_status)
        gguf_content.add_widget(gguf_btn)
        gguf_section.add_widget(gguf_content)
        
        # Sección de datos
        data_section = ModernCard()
        data_section.height = dp(150)
        
        data_content = BoxLayout(orientation='vertical')
        
        data_title = Label(
            text='💾 Datos',
            font_size=sp(18),
            color=get_color_from_hex(COLORS['primary']),
            bold=True,
            size_hint_y=0.3
        )
        
        stats_label = Label(
            text=f"Tareas: {len(self.app.ania_core.tasks)} | Recordatorios: {len(self.app.ania_core.reminder_manager.reminders)}",
            font_size=sp(16),
            color=get_color_from_hex(COLORS['text']),
            size_hint_y=0.4
        )
        
        clear_btn = Button(
            text='Limpiar Historial',
            size_hint_y=0.3,
            background_color=get_color_from_hex('#f44336'),
            color=(1, 1, 1, 1)
        )
        clear_btn.bind(on_press=self.clear_history_dialog)
        
        data_content.add_widget(data_title)
        data_content.add_widget(stats_label)
        data_content.add_widget(clear_btn)
        data_section.add_widget(data_content)
        
        # Añadir secciones
        settings_layout.add_widget(user_section)
        settings_layout.add_widget(theme_section)
        settings_layout.add_widget(gguf_section)
        settings_layout.add_widget(data_section)
        
        content.add_widget(settings_layout)
        layout.add_widget(header)
        layout.add_widget(content)
        
        self.add_widget(layout)
    
    def change_name_dialog(self, instance):
        """Diálogo para cambiar nombre"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(20)])
        
        input_field = TextInput(
            hint_text='Tu nombre',
            font_size=sp(18),
            text=self.app.ania_core.user_name or ''
        )
        
        buttons = BoxLayout(spacing=dp(10))
        
        cancel_btn = Button(text='Cancelar')
        ok_btn = Button(text='Guardar', background_color=get_color_from_hex(COLORS['primary']))
        
        def save_name(btn):
            if input_field.text.strip():
                self.app.ania_core.user_name = input_field.text.strip()
                self.app.ania_core.save_preferences()
                self.name_label.text = f"Nombre: {self.app.ania_core.user_name}"
                popup.dismiss()
        
        ok_btn.bind(on_press=save_name)
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(ok_btn)
        
        content.add_widget(input_field)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Cambiar Nombre',
            content=content,
            size_hint=(0.8, 0.4)
        )
        popup.open()
    
    def change_theme(self, theme_key):
        """Cambiar tema"""
        self.app.change_theme(theme_key)
    
    def manage_models(self, instance):
        """Gestionar modelos GGUF"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(20)])
        
        models = self.app.ania_core.gguf_manager.find_gguf_models()
        
        if not models:
            content.add_widget(Label(
                text='No se encontraron modelos GGUF.\nColoca archivos .gguf en la carpeta "models/"',
                font_size=sp(16)
            ))
        else:
            scroll = ScrollView()
            models_layout = GridLayout(cols=1, size_hint_y=None, spacing=dp(10))
            models_layout.bind(minimum_height=models_layout.setter('height'))
            
            for model in models:
                model_card = BoxLayout(
                    orientation='vertical',
                    size_hint_y=None,
                    height=dp(80),
                    padding=[dp(10)]
                )
                
                with model_card.canvas.before:
                    Color(*get_color_from_hex(COLORS['surface']))
                    RoundedRectangle(pos=model_card.pos, size=model_card.size, radius=[dp(10)])
                
                name_label = Label(
                    text=model['name'],
                    font_size=sp(16),
                    color=get_color_from_hex(COLORS['text']),
                    halign='left'
                )
                
                details_label = Label(
                    text=f"Tamaño: {model['size_gb']} GB",
                    font_size=sp(14),
                    color=get_color_from_hex(COLORS['text_secondary'])
                )
                
                model_card.add_widget(name_label)
                model_card.add_widget(details_label)
                models_layout.add_widget(model_card)
            
            scroll.add_widget(models_layout)
            content.add_widget(scroll)
        
        close_btn = Button(
            text='Cerrar',
            size_hint_y=0.2,
            background_color=get_color_from_hex(COLORS['primary'])
        )
        close_btn.bind(on_press=lambda x: popup.dismiss())
        
        content.add_widget(close_btn)
        
        popup = Popup(
            title='Modelos GGUF Disponibles',
            content=content,
            size_hint=(0.9, 0.7)
        )
        popup.open()
    
    def clear_history_dialog(self, instance):
        """Diálogo para limpiar historial"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(20)])
        
        warning_label = Label(
            text='¿Estás seguro de que quieres limpiar el historial de chat?\n\nEsta acción no se puede deshacer.',
            font_size=sp(16),
            color=get_color_from_hex('#f44336')
        )
        
        buttons = BoxLayout(spacing=dp(10))
        
        cancel_btn = Button(text='Cancelar')
        clear_btn = Button(text='Limpiar', background_color=get_color_from_hex('#f44336'))
        
        def clear_history(btn):
            self.app.ania_core.handle_clear('')
            popup.dismiss()
        
        clear_btn.bind(on_press=clear_history)
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        
        buttons.add_widget(cancel_btn)
        buttons.add_widget(clear_btn)
        
        content.add_widget(warning_label)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Confirmar',
            content=content,
            size_hint=(0.8, 0.4)
        )
        popup.open()

# ================= APLICACIÓN PRINCIPAL =================

class AniaGGUFApp(App):
    """Aplicación principal de Ania GGUF para Android"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Ania GGUF - Asistente IA Local'
        self.icon = 'ania_icon.png' if os.path.exists('ania_icon.png') else ''
        self.current_theme = 'dark'
        self.screen_manager = None
    
    def build(self):
        """Construir la aplicación"""
        # Inicializar núcleo de Ania
        self.ania_core = AniaCore(self)
        
        # Configurar gestor de pantallas
        self.screen_manager = ScreenManager()
        
        # Crear pantallas
        self.chat_screen = AniaMainScreen(name='chat')
        self.tasks_screen = TasksScreen(name='tasks')
        self.reminders_screen = RemindersScreen(name='reminders')
        self.settings_screen = SettingsScreen(name='settings')
        
        # Añadir pantallas
        self.screen_manager.add_widget(self.chat_screen)
        self.screen_manager.add_widget(self.tasks_screen)
        self.screen_manager.add_widget(self.reminders_screen)
        self.screen_manager.add_widget(self.settings_screen)
        
        # Establecer pantalla inicial
        self.screen_manager.current = 'chat'
        
        # Configurar tema
        self.apply_theme(self.current_theme)
        
        # Configurar notificaciones periódicas
        Clock.schedule_interval(self.check_notifications, 60)  # Cada minuto
        
        return self.screen_manager
    
    def apply_theme(self, theme_name):
        """Aplicar tema a la aplicación"""
        self.current_theme = theme_name
        
        # Actualizar colores globales
        global COLORS
        if theme_name == 'dark':
            COLORS = Theme.DARK.value
        elif theme_name == 'light':
            COLORS = Theme.LIGHT.value
        elif theme_name == 'blue':
            COLORS = Theme.DEEP_BLUE.value
        else:
            COLORS = Theme.DARK.value
        
        # Actualizar color de fondo de ventana
        Window.clearcolor = get_color_from_hex(COLORS['bg'])
        
        # Guardar preferencia
        self.ania_core.save_preferences()
    
    def change_theme(self, theme_name):
        """Cambiar tema"""
        self.apply_theme(theme_name)
        self.show_chat()  # Volver al chat para ver cambios
    
    def show_chat(self):
        """Mostrar pantalla de chat"""
        self.screen_manager.current = 'chat'
    
    def show_tasks(self):
        """Mostrar pantalla de tareas"""
        self.screen_manager.current = 'tasks'
    
    def show_reminders(self):
        """Mostrar pantalla de recordatorios"""
        self.screen_manager.current = 'reminders'
    
    def show_settings(self):
        """Mostrar pantalla de configuración"""
        self.screen_manager.current = 'settings'
    
    def check_notifications(self, dt):
        """Verificar notificaciones pendientes"""
        # Esta función se llama cada minuto
        # Podría usarse para mostrar notificaciones del sistema
        pass
    
    def show_notification(self, message, category='info'):
        """Mostrar notificación en la aplicación"""
        # Esta función podría mostrar notificaciones en la interfaz
        # o usar el sistema de notificaciones de Android
        print(f"🔔 Notificación ({category}): {message}")
        
        # Mostrar en el chat si estamos en esa pantalla
        if hasattr(self, 'chat_screen'):
            self.chat_screen.add_message(f"🔔 {message}", False)
    
    def on_pause(self):
        """Pausar la aplicación (cuando se minimiza)"""
        # Guardar datos antes de pausar
        self.ania_core.save_preferences()
        self.ania_core.save_tasks()
        return True
    
    def on_resume(self):
        """Reanudar la aplicación"""
        # Recargar datos si es necesario
        self.ania_core.load_all_data()
        return True

# ================= EJECUCIÓN PRINCIPAL =================

if __name__ == '__main__':
    # Configuración inicial
    print("=" * 70)
    print("🧠 ANIA GGUF - ASISTENTE ANDROID v4.0")
    print("⚡ Con Recordatorios, Tareas y Modelo GGUF")
    print("📱 Interfaz Moderna y Comandos Avanzados")
    print("=" * 70)
    
    # Crear carpetas necesarias
    folders = ['models', 'ania_data', 'sounds']
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"📁 Carpeta creada/verificada: {folder}")
    
    print("\n🚀 Iniciando aplicación Ania GGUF...")
    print("💡 Usa /ayuda en el chat para ver todos los comandos")
    print("🎭 Comandos en español e inglés disponibles")
    print("⏰ Sistema de recordatorios activo")
    print("=" * 70)
    
    # Ejecutar aplicación
    try:
        AniaGGUFApp().run()
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        import traceback
        traceback.print_exc()