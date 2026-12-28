# main.py - Ania Chatbot Android - Versión Autónoma
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
import datetime
import json
import random
import re
import os
import glob
import uuid
import math
import numpy as np
from threading import Thread
from kivy.clock import Clock

# Configuración inicial de la ventana
Window.clearcolor = (0.95, 0.95, 0.98, 1)  # Fondo gris claro moderno

class AniaLocal:
    """Clase que maneja toda la lógica de Ania localmente"""
    
    def __init__(self):
        # Rutas de archivos
        self.knowledge_base_path = 'knowledge_base'
        self.model_h5_path = 'model_h5'
        self.tasks_file = 'tasks.json'
        self.command_aliases_file = 'command_aliases.json'
        self.user_prefs_file = 'user_preferences.json'
        
        # Variables globales
        self.INTENTS = []
        self.user_name = None
        self.chat_history = []
        self.tasks = []
        self.command_aliases = {}
        
        # Personalidad
        self.PERSONALITY_TRAITS = {
            'name': 'Ania',
            'mood': 'amigable',
            'responses': {
                'greeting': [
                    '¡Hola! Soy Ania, tu asistente virtual local 😊',
                    '¡Hola! Funciono completamente en tu dispositivo 🧠'
                ],
                'farewell': [
                    '¡Hasta luego! Seguiré aquí cuando me necesites 💙',
                    '¡Adiós! Recuerda que soy tu asistente personal'
                ],
                'thanks': [
                    '¡De nada! Es un placer ayudarte 🌟',
                    '¡Feliz de poder ayudarte! 😊'
                ],
                'confused': [
                    'No estoy segura de entender... ¿Podrías reformular? 🤔',
                    'Interesante... necesito más contexto para entender'
                ]
            }
        }
        
        # Cargar datos
        self.load_all_data()
        
    def load_all_data(self):
        """Carga todos los datos necesarios"""
        try:
            print("📂 Cargando datos de Ania...")
            
            # Crear carpetas si no existen
            os.makedirs(self.knowledge_base_path, exist_ok=True)
            os.makedirs(self.model_h5_path, exist_ok=True)
            
            # Cargar knowledge base
            self.load_knowledge_base()
            
            # Cargar tareas
            self.load_tasks()
            
            # Cargar alias
            self.load_command_aliases()
            
            # Cargar preferencias
            self.load_user_preferences()
            
            print("✅ Datos cargados exitosamente")
            
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
    
    def load_knowledge_base(self):
        """Cargar todos los archivos JSON de conocimiento"""
        try:
            json_files = glob.glob(f'{self.knowledge_base_path}/**/*.json', recursive=True)
            all_intents = []
            
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'intents' in data:
                            for intent in data['intents']:
                                intent['source_file'] = os.path.basename(json_file)
                                all_intents.append(intent)
                        elif isinstance(data, list):
                            for intent in data:
                                intent['source_file'] = os.path.basename(json_file)
                                all_intents.append(intent)
                except Exception as e:
                    print(f"⚠️ Error cargando {json_file}: {e}")
            
            self.INTENTS = all_intents
            print(f"📚 Intents cargados: {len(self.INTENTS)} desde {len(json_files)} archivos")
            
        except Exception as e:
            print(f"❌ Error cargando knowledge base: {e}")
    
    def load_tasks(self):
        """Cargar tareas desde archivo JSON"""
        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        loaded_tasks = json.loads(content)
                        self.tasks = []
                        for task in loaded_tasks:
                            if isinstance(task, dict) and task.get("text", "").strip():
                                self.tasks.append({
                                    "id": task.get("id", str(uuid.uuid4())[:8]),
                                    "text": task.get("text", "").strip(),
                                    "priority": task.get("priority", "media"),
                                    "completed": bool(task.get("completed", False)),
                                    "created_at": task.get("created_at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                                })
                        print(f"✅ Tareas cargadas: {len(self.tasks)} tareas")
                    else:
                        self.tasks = []
            else:
                self.tasks = []
                self.save_tasks()
                
        except Exception as e:
            print(f"❌ Error cargando tareas: {e}")
            self.tasks = []
    
    def save_tasks(self):
        """Guardar tareas en archivo JSON"""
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
            "tareas": ["/tareas", "/tasks", "/mis_tareas", "/lista_tareas"],
            "agregar_tarea": ["/agregar_tarea", "/añadir_tarea", "/add_task", "/nueva_tarea"],
            "completar_tarea": ["/completar_tarea", "/complete_task", "/hecho", "/terminado"],
            "eliminar_tarea": ["/eliminar_tarea", "/delete_task", "/borrar_tarea"],
            "math": ["/math", "/calcula", "/calcular", "/matematicas", "/matemáticas"],
            "ayuda": ["/help", "/ayuda", "/comandos", "/commandos"],
            "nombre": ["/nombre", "/name", "/myname"],
            "chiste": ["/chiste", "/joke", "/broma"],
            "cita": ["/cita", "/quote", "/frase"],
            "hora": ["/hora", "/time", "/fecha"],
            "limpiar": ["/limpiar", "/clear", "/clean"],
            "estado": ["/estado", "/status", "/info"],
            "recargar": ["/recargar", "/reload", "/refresh"],
            "personalidad": ["/personalidad", "/personality", "/quien_eres"]
        }
        
        try:
            if os.path.exists(self.command_aliases_file):
                with open(self.command_aliases_file, 'r', encoding='utf-8') as f:
                    loaded_aliases = json.load(f)
                    self.command_aliases = {**default_aliases, **loaded_aliases}
            else:
                self.command_aliases = default_aliases
                self.save_command_aliases()
                
            print(f"✅ Alias cargados: {len(self.command_aliases)} comandos")
            
        except Exception as e:
            print(f"❌ Error cargando alias: {e}")
            self.command_aliases = default_aliases
    
    def save_command_aliases(self):
        """Guardar alias de comandos"""
        try:
            with open(self.command_aliases_file, 'w', encoding='utf-8') as f:
                json.dump(self.command_aliases, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando alias: {e}")
            return False
    
    def load_user_preferences(self):
        """Cargar preferencias del usuario"""
        try:
            if os.path.exists(self.user_prefs_file):
                with open(self.user_prefs_file, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                    self.user_name = prefs.get('user_name', None)
                    self.PERSONALITY_TRAITS['mood'] = prefs.get('mood', 'amigable')
            else:
                self.user_name = None
                
        except Exception as e:
            print(f"❌ Error cargando preferencias: {e}")
            self.user_name = None
    
    def save_user_preferences(self):
        """Guardar preferencias del usuario"""
        try:
            prefs = {
                'user_name': self.user_name,
                'mood': self.PERSONALITY_TRAITS['mood'],
                'last_active': datetime.datetime.now().isoformat()
            }
            with open(self.user_prefs_file, 'w', encoding='utf-8') as f:
                json.dump(prefs, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ Error guardando preferencias: {e}")
            return False
    
    def normalize_text(self, text):
        """Normalizar texto para comparación"""
        if not isinstance(text, str):
            return ""
        text = text.lower().strip()
        text = re.sub(r'[^\w\sáéíóúñü¿?¡!.,]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def find_best_response(self, user_message):
        """Encontrar la mejor respuesta basada en los intents"""
        user_norm = self.normalize_text(user_message)
        user_words = set(user_norm.split())
        best_intent, best_score = None, 0
        
        for intent in self.INTENTS:
            for pattern in intent.get('patterns', []):
                p_norm = self.normalize_text(pattern)
                p_words = set(p_norm.split())
                common = user_words & p_words
                if common:
                    score = len(common) / max(len(user_words), len(p_words), 1)
                    if p_norm in user_norm:
                        score += 0.3
                    if score > best_score:
                        best_score, best_intent = score, intent
        
        if best_intent and best_score > 0.4:
            response = random.choice(best_intent.get('responses', ['Entiendo']))
            return response
        return None
    
    def normalize_command(self, message):
        """Normalizar comando usando sistema de alias"""
        message_lower = message.lower().strip()
        
        for command_key, aliases in self.command_aliases.items():
            for alias in aliases:
                if message_lower.startswith(alias.lower()):
                    return command_key, message_lower, alias
        
        return None, message_lower, None
    
    def handle_math_command(self, expression):
        """Manejar comandos matemáticos"""
        try:
            # Limpiar expresión
            expression = expression.strip()
            
            # Reemplazar palabras por operadores
            math_words = {
                'más': '+', 'mas': '+', 'suma': '+',
                'menos': '-', 'resta': '-', 'diferencia': '-',
                'por': '*', 'multiplicado por': '*', 'multiplicar': '*',
                'entre': '/', 'dividido por': '/', 'dividido entre': '/', 'división': '/',
                'elevado a': '**', 'a la': '**', 'potencia': '**',
                'raíz cuadrada de': 'math.sqrt', 'raiz cuadrada de': 'math.sqrt',
                'seno de': 'math.sin', 'coseno de': 'math.cos', 'tangente de': 'math.tan',
                'logaritmo de': 'math.log', 'logaritmo natural de': 'math.log',
                'π': 'math.pi', 'pi': 'math.pi', 'e': 'math.e'
            }
            
            # Convertir a minúsculas para reemplazo
            expr_lower = expression.lower()
            for word, symbol in math_words.items():
                expr_lower = expr_lower.replace(word, symbol)
            
            # Evaluar expresión matemática de forma segura
            # Lista de funciones matemáticas permitidas
            allowed_names = {
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'math.sqrt': math.sqrt, 'math.sin': math.sin, 
                'math.cos': math.cos, 'math.tan': math.tan,
                'math.log': math.log, 'math.log10': math.log10,
                'math.pi': math.pi, 'math.e': math.e,
                'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos,
                'tan': math.tan, 'log': math.log, 'pi': math.pi, 'e': math.e
            }
            
            # Evaluar usando eval con contexto restringido
            result = eval(expr_lower, {"__builtins__": {}}, allowed_names)
            
            # Formatear resultado
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 6)
            
            return f"🧮 **Resultado:** {expression} = **{result}**"
            
        except ZeroDivisionError:
            return "❌ **Error matemático:** No se puede dividir entre cero"
        except ValueError as e:
            return f"❌ **Error en la expresión:** {str(e)}"
        except SyntaxError:
            return "❌ **Error de sintaxis:** Expresión matemática no válida"
        except Exception as e:
            return f"❌ **Error:** No pude calcular la expresión: {str(e)}"
    
    def get_response(self, user_message):
        """Obtener respuesta de Ania"""
        if not user_message.strip():
            greeting = random.choice(self.PERSONALITY_TRAITS['responses']['greeting'])
            return f"{greeting} {f', {self.user_name}!' if self.user_name else '!'}"
        
        # Normalizar comando
        command_key, message_lower, matched_alias = self.normalize_command(user_message)
        
        # Guardar en historial
        self.chat_history.append({
            'user': user_message,
            'time': datetime.datetime.now().strftime("%H:%M:%S")
        })
        
        if command_key:
            return self.handle_special_command(command_key, message_lower, user_message)
        
        # Detectar saludos
        lower_msg = user_message.lower()
        if any(w in lower_msg for w in ['hola', 'hi', 'hello', 'buenos días', 'buenas tardes', 'buenas noches']):
            name_part = f", {self.user_name}!" if self.user_name else "!"
            greeting = random.choice(self.PERSONALITY_TRAITS['responses']['greeting'])
            return f"{greeting}{name_part}"
        
        # Detectar despedidas
        if any(w in lower_msg for w in ['adiós', 'adios', 'hasta pronto', 'me voy', 'chao', 'bye', 'nos vemos']):
            farewell = random.choice(self.PERSONALITY_TRAITS['responses']['farewell'])
            if self.user_name:
                farewell += f", {self.user_name}"
            return farewell
        
        # Detectar agradecimientos
        if any(w in lower_msg for w in ['gracias', 'thanks', 'thank you', 'te lo agradezco']):
            thanks = random.choice(self.PERSONALITY_TRAITS['responses']['thanks'])
            if self.user_name:
                thanks += f", {self.user_name}"
            return thanks
        
        # Buscar en intents
        response = self.find_best_response(user_message)
        if response:
            return response
        
        # Respuesta por defecto
        defaults = {
            'amigable': [
                f"Mi procesador local está analizando tu pregunta{' ' + self.user_name if self.user_name else ''}... 🤔",
                f"Interesante consulta{' ' + self.user_name if self.user_name else ''}. ¿Te gustaría que pruebe algún comando especial?",
                f"Puedo ayudarte con matemáticas usando /math, gestionar tareas, y más{' ' + self.user_name if self.user_name else ''}. ¿En qué necesitas ayuda?"
            ],
            'profesional': [
                "Analizando tu consulta localmente. ¿Podrías ser más específico?",
                "Procesando tu pregunta... ¿Necesitas información particular?",
                "Estoy aquí para asistirte. Por favor, formula tu pregunta de manera más específica para una respuesta óptima."
            ]
        }
        
        return random.choice(defaults.get(self.PERSONALITY_TRAITS['mood'], defaults['amigable']))
    
    def handle_special_command(self, command_key, message_lower, original_message):
        """Manejar comandos especiales"""
        
        # COMANDOS MATEMÁTICOS (NUEVO)
        if command_key == "math":
            parts = message_lower.split(' ', 1)
            if len(parts) > 1:
                expression = parts[1]
                return self.handle_math_command(expression)
            else:
                return """🧮 **COMANDOS MATEMÁTICOS DISPONIBLES:**
                
**Operaciones básicas:**
• `/math 5 + 3` → Suma
• `/math 10 - 4` → Resta  
• `/math 6 * 7` → Multiplicación
• `/math 15 / 3` → División

**Operaciones avanzadas:**
• `/math 2 ** 8` → Potencia (2 elevado a 8)
• `/math sqrt(25)` → Raíz cuadrada
• `/math sin(45)` → Seno en radianes
• `/math cos(pi)` → Coseno de π
• `/math log(100)` → Logaritmo natural

**Ejemplos:**
• `/math (5 + 3) * 2`
• `/math sqrt(16) + sqrt(9)`
• `/math seno de 30 + coseno de 60`

💡 **Consejo:** Puedes usar "más", "menos", "por", "entre" en español."""
        
        # COMANDOS DE TAREAS
        elif command_key == "agregar_tarea":
            parts = message_lower.split(' ', 1)
            if len(parts) > 1:
                task_text = parts[1]
                task_id = str(uuid.uuid4())[:8]
                self.tasks.append({
                    "id": task_id,
                    "text": task_text,
                    "priority": "media",
                    "completed": False,
                    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                self.save_tasks()
                return f"✅ **Tarea agregada** (ID: `{task_id}`)\n📝 *{task_text}*"
            else:
                return "Por favor, especifica la tarea. Ejemplo: `/agregar_tarea Comprar leche`"
        
        elif command_key == "tareas":
            active_tasks = [t for t in self.tasks if not t["completed"]]
            if not active_tasks:
                return "📋 **¡No tienes tareas pendientes!** 🎉\nUsa `/agregar_tarea [tu tarea]` para añadir una."
            
            response = f"📋 **TUS TAREAS PENDIENTES** ({len(active_tasks)} tareas)\n"
            for i, task in enumerate(active_tasks[:10], 1):
                priority_icon = "🔴" if task["priority"] == "alta" else "🟡" if task["priority"] == "media" else "🟢"
                created_date = task["created_at"][:10] if task["created_at"] else "N/A"
                response += f"{i}. {priority_icon} {task['text']}\n   📌 ID: `{task['id']}` | 🗓️ {created_date}\n"
            
            if len(active_tasks) > 10:
                response += f"\n📄 Mostrando 10 de {len(active_tasks)} tareas."
            
            return response
        
        elif command_key == "completar_tarea":
            parts = message_lower.split(' ')
            if len(parts) > 1:
                task_id = parts[1]
                for task in self.tasks:
                    if task["id"] == task_id and not task["completed"]:
                        task["completed"] = True
                        self.save_tasks()
                        return f"✅ **¡Tarea completada!** 🎊\n📝 *{task['text']}*"
                return f"❌ No se encontró la tarea con ID: `{task_id}`"
            else:
                return "Por favor, especifica el ID de la tarea. Ejemplo: `/completar_tarea abc123`"
        
        elif command_key == "eliminar_tarea":
            parts = message_lower.split(' ')
            if len(parts) > 1:
                task_id = parts[1]
                for i, task in enumerate(self.tasks):
                    if task["id"] == task_id:
                        task_text = task["text"]
                        del self.tasks[i]
                        self.save_tasks()
                        return f"🗑️ **Tarea eliminada**\n📝 *{task_text}*\n💾 Cambios guardados."
                return f"❌ No se encontró la tarea con ID: `{task_id}`"
            else:
                return "Por favor, especifica el ID de la tarea. Ejemplo: `/eliminar_tarea abc123`"
        
        elif command_key == "ayuda":
            return f"""
🤖 **COMANDOS DISPONIBLES** 🤖

**🧮 MATEMÁTICAS:**
- `/math [expresión]` - Calcula expresiones matemáticas
- Ejemplos: `/math 5 + 3`, `/math sqrt(25)`, `/math seno de 30`

**📋 SISTEMA DE TAREAS:**
- `/tareas` - Muestra tus tareas pendientes
- `/agregar_tarea [texto]` - Agrega una nueva tarea
- `/completar_tarea [ID]` - Marca tarea como completada
- `/eliminar_tarea [ID]` - Elimina una tarea

**🔧 GENERALES:**
- `/nombre [tu nombre]` - Establece tu nombre
- `/chiste` - Cuento un chiste
- `/cita` - Una cita inspiradora
- `/hora` - Hora y fecha actual
- `/limpiar` - Limpia el historial de chat
- `/estado` - Estado del sistema
- `/recargar` - Recarga conocimientos
- `/personalidad` - Conoce mi personalidad

**💡 CONSEJOS:**
- Los comandos tienen múltiples alias (ej: /math = /calcula)
- Todas las tareas se guardan automáticamente
- Funciono completamente offline en tu dispositivo
"""

        elif command_key == "nombre":
            parts = message_lower.split(' ', 1)
            if len(parts) > 1:
                self.user_name = parts[1]
                self.save_user_preferences()
                return f"¡Encantada de conocerte, {self.user_name}! 😊\n💾 Tu nombre ha sido guardado."
            else:
                return "Por favor, dime tu nombre. Ejemplo: `/nombre Juan`"

        elif command_key == "chiste":
            jokes = [
                "¿Qué le dice un semáforo a otro? ¡No me mires, me estoy cambiando! 🚦",
                "¿Por qué los pájaros no usan Facebook? ¡Porque ya tienen Twitter! 🐦",
                "¿Cómo se despiden los químicos? Ácido un placer 👋",
                "¿Qué hace una abeja en el gimnasio? ¡Zum-ba! 🐝",
                "¿Por qué el libro de matemáticas estaba deprimido? ¡Porque tenía demasiados problemas! 📚"
            ]
            return f"{random.choice(jokes)}\n\n¿Quieres otro? Usa `/chiste` nuevamente 😊"

        elif command_key == "cita":
            quotes = [
                "✨ **La vida es lo que pasa mientras estás ocupado haciendo otros planes.** - John Lennon",
                "🌟 **El único modo de hacer un gran trabajo es amar lo que haces.** - Steve Jobs",
                "📝 **El momento para comenzar es ahora.** - Ania",
                "🚀 **El futuro depende de lo que hagas hoy.** - Mahatma Gandhi",
                "💡 **Las matemáticas son el lenguaje con el que Dios ha escrito el universo.** - Galileo Galilei"
            ]
            return random.choice(quotes)

        elif command_key == "hora":
            now = datetime.datetime.now()
            return f"🕐 **Hora actual:** {now.strftime('%H:%M:%S')}\n📅 **Fecha:** {now.strftime('%d/%m/%Y')}\n🗓️ **Día:** {now.strftime('%A')}\n⏰ **Semana:** {now.strftime('Semana %W')}"

        elif command_key == "estado":
            return f"""📊 **ESTADO DEL SISTEMA**

**🧠 Chatbot Ania:**
• Nombre: {self.PERSONALITY_TRAITS['name']}
• Modo: {self.PERSONALITY_TRAITS['mood']}
• Intents: {len(self.INTENTS)} cargados
• Usuario: {'✅ ' + self.user_name if self.user_name else '❌ No configurado'}

**📋 Sistema de Tareas:**
• Total: {len(self.tasks)} tareas
• Pendientes: {len([t for t in self.tasks if not t['completed']])}
• Completadas: {len([t for t in self.tasks if t['completed']])}

**💬 Conversación:**
• Historial: {len(self.chat_history)} mensajes
• Alias cargados: {len(self.command_aliases)} comandos

**💾 Persistencia:**
• Tareas: {'✅ Guardadas' if os.path.exists(self.tasks_file) else '❌ No guardadas'}
• Preferencias: {'✅ Guardadas' if os.path.exists(self.user_prefs_file) else '❌ No guardadas'}
• Knowledge Base: {'✅ Cargada' if self.INTENTS else '❌ Vacía'}
"""

        elif command_key == "recargar":
            old_intents = len(self.INTENTS)
            old_tasks = len(self.tasks)
            
            self.load_all_data()
            
            return f"""🔄 **Sistema recargado exitosamente**

• 📚 Intents: {old_intents} → {len(self.INTENTS)}
• 📋 Tareas: {old_tasks} → {len(self.tasks)}
• 🔤 Alias: {len(self.command_aliases)} cargados
• 👤 Usuario: {'✅ ' + self.user_name if self.user_name else 'Nuevo'}

💾 Todos los datos han sido recargados desde archivos."""

        elif command_key == "personalidad":
            return f"""🌟 **SOY {self.PERSONALITY_TRAITS['name'].upper()}** 😊

**Sobre mí:**
Soy tu asistente virtual personal que funciona completamente en tu dispositivo.
No necesito conexión a internet para ayudarte.

**Características principales:**
• 🧮 **Sistema matemático avanzado** - Resuelve expresiones complejas
• 📋 **Gestión de tareas persistente** - Guarda tus tareas localmente
• 🔤 **Sistema de alias** - Usa comandos como prefieras
• 🔍 **Búsqueda inteligente** - Entiendo lo que necesitas
• 💾 **Persistencia total** - Todo se guarda automáticamente
• 📚 **Base de conocimiento local** - Funciona sin internet

**Modos disponibles:**
• 😊 **Amigable** - Conversacional y amable
• 💼 **Profesional** - Directo y eficiente

¡Prueba mis comandos con `/ayuda` o mis habilidades matemáticas con `/math`!"""

        elif command_key == "limpiar":
            self.chat_history.clear()
            return f"🗑️ **Historial de chat limpiado**\n💬 Mensajes eliminados"

        return None


class MiApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [10, 5]
        self.spacing = 5
        
        # Inicializar Ania local
        self.ania = AniaLocal()
        
        # Título
        titulo = Label(
            text='Ania Chatbot Local',
            font_size=24,
            color=(0.1, 0.1, 0.5, 1),
            bold=True,
            size_hint=(1, 0.08),
            font_name='Roboto-Bold'
        )
        self.add_widget(titulo)
        
        # Subtítulo
        subtitulo = Label(
            text='Funciona completamente offline',
            font_size=12,
            color=(0.4, 0.4, 0.4, 1),
            size_hint=(1, 0.04),
            font_name='Roboto'
        )
        self.add_widget(subtitulo)
        
        # Área de chat (con ScrollView)
        self.chat_container = GridLayout(cols=1, spacing=5, size_hint_y=None, padding=[5, 5])
        self.chat_container.bind(minimum_height=self.chat_container.setter('height'))
        
        scroll = ScrollView(size_hint=(1, 0.72))
        scroll.add_widget(self.chat_container)
        self.add_widget(scroll)
        
        # Entrada de texto
        self.entrada = TextInput(
            hint_text='Escribe tu mensaje o comando (ej: /math 5+3)...',
            size_hint=(1, 0.12),
            font_size=16,
            multiline=False,
            background_color=(1, 1, 1, 1),
            foreground_color=(0.1, 0.1, 0.1, 1),
            hint_text_color=(0.5, 0.5, 0.5, 1),
            padding=[15, 10],
            font_name='Roboto'
        )
        self.entrada.bind(on_text_validate=self.enviar_mensaje_enter)
        self.add_widget(self.entrada)
        
        # Botones en horizontal
        botones_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.08), spacing=10)
        
        # Botón para enviar mensaje
        btn_enviar = Button(
            text='Enviar',
            size_hint=(0.6, 1),
            font_size=18,
            background_color=(0.2, 0.6, 0.9, 1),
            color=(1, 1, 1, 1),
            font_name='Roboto-Bold'
        )
        btn_enviar.bind(on_press=self.enviar_mensaje)
        botones_layout.add_widget(btn_enviar)
        
        # Botón para limpiar chat
        btn_limpiar = Button(
            text='Limpiar',
            size_hint=(0.4, 1),
            font_size=16,
            background_color=(0.9, 0.5, 0.2, 1),
            color=(1, 1, 1, 1),
            font_name='Roboto'
        )
        btn_limpiar.bind(on_press=self.limpiar_chat)
        botones_layout.add_widget(btn_limpiar)
        
        self.add_widget(botones_layout)
        
        # Pie de página
        pie = Label(
            text=f'Modo: {self.ania.PERSONALITY_TRAITS["mood"]} | Tareas: {len(self.ania.tasks)} | Intents: {len(self.ania.INTENTS)}',
            font_size=10,
            color=(0.5, 0.5, 0.5, 1),
            size_hint=(1, 0.04),
            font_name='Roboto'
        )
        self.add_widget(pie)
        
        # Mensaje de bienvenida inicial
        Clock.schedule_once(lambda dt: self.mostrar_bienvenida(), 0.5)
    
    def mostrar_bienvenida(self):
        """Mostrar mensaje de bienvenida"""
        welcome_msg = self.ania.get_response("")
        self.agregar_mensaje_chat("Ania", welcome_msg, True)
        
        # Mostrar ayuda rápida después de 1 segundo
        Clock.schedule_once(lambda dt: self.agregar_mensaje_chat(
            "Ania", 
            "💡 **Consejo rápido:** Prueba `/math 5+3` para cálculos matemáticos o `/ayuda` para ver todos los comandos.", 
            True
        ), 1.0)
    
    def agregar_mensaje_chat(self, remitente, mensaje, es_ania=False):
        """Agrega un mensaje al chat (los nuevos mensajes aparecen ARRIBA)"""
        # Crear contenedor para el mensaje
        msg_layout = BoxLayout(orientation='vertical', size_hint_y=None, padding=[10, 5], spacing=2)
        
        # Configurar colores según el remitente
        if es_ania:
            color_fondo = (0.85, 0.92, 1, 0.9)  # Azul muy claro para Ania
            color_borde = (0.7, 0.85, 1, 1)
            alineacion = 'left'
            remitente_texto = f"[b]{remitente}:[/b]"
        else:
            color_fondo = (0.95, 1, 0.85, 0.9)  # Verde muy claro para usuario
            color_borde = (0.85, 0.95, 0.7, 1)
            alineacion = 'right'
            remitente_texto = f"[b]Tú:[/b]"
        
        # Label para el remitente
        label_remitente = Label(
            text=remitente_texto,
            font_size=12,
            color=(0.3, 0.3, 0.3, 1),
            size_hint=(1, None),
            height=20,
            halign=alineacion,
            markup=True,
            font_name='Roboto-Bold'
        )
        
        # Label para el mensaje
        label_mensaje = Label(
            text=mensaje,
            font_size=16,
            color=(0, 0, 0, 1),
            size_hint=(1, None),
            halign=alineacion,
            valign='middle',
            text_size=(Window.width * 0.85, None),
            markup=True,
            font_name='Roboto'
        )
        
        # Ajustar altura según contenido
        lineas = len(mensaje) // 35 + 1
        msg_height = 30 + (lineas * 22)
        msg_layout.height = msg_height
        label_mensaje.height = msg_height - 25
        
        msg_layout.add_widget(label_remitente)
        msg_layout.add_widget(label_mensaje)
        
        # Dibujar fondo con borde redondeado
        from kivy.graphics import Color, RoundedRectangle
        msg_layout.canvas.before.clear()
        with msg_layout.canvas.before:
            Color(*color_fondo)
            RoundedRectangle(pos=msg_layout.pos, size=msg_layout.size, radius=[15])
            Color(*color_borde)
            RoundedRectangle(pos=msg_layout.pos, size=msg_layout.size, radius=[15], width=1.5)
        
        # Agregar al PRINCIPIO del contenedor (para que aparezca arriba)
        self.chat_container.add_widget(msg_layout, index=0)
        
        # Auto-scroll hacia arriba (donde están los mensajes nuevos)
        if self.chat_container.parent:
            self.chat_container.parent.scroll_y = 1.0
    
    def enviar_mensaje(self, instance):
        """Envía el mensaje cuando se presiona el botón"""
        texto = self.entrada.text.strip()
        if texto:
            # Mostrar mensaje del usuario
            self.agregar_mensaje_chat("Tú", texto, False)
            
            # Limpiar entrada
            self.entrada.text = ''
            
            # Procesar en segundo plano
            Thread(target=self.procesar_respuesta, args=(texto,)).start()
    
    def enviar_mensaje_enter(self, instance):
        """Envía el mensaje cuando se presiona Enter"""
        self.enviar_mensaje(instance)
    
    def procesar_respuesta(self, mensaje):
        """Procesa el mensaje y obtiene respuesta de Ania"""
        try:
            respuesta = self.ania.get_response(mensaje)
            
            # Actualizar en el hilo principal
            Clock.schedule_once(lambda dt: self.mostrar_respuesta_ania(respuesta))
            
        except Exception as e:
            Clock.schedule_once(lambda dt: self.mostrar_error(f"Error interno: {str(e)}"))
    
    def mostrar_respuesta_ania(self, respuesta):
        """Muestra la respuesta de Ania en el chat"""
        self.agregar_mensaje_chat("Ania", respuesta, True)
        
        # Actualizar pie de página
        self.children[0].text = f'Modo: {self.ania.PERSONALITY_TRAITS["mood"]} | Tareas: {len(self.ania.tasks)} | Intents: {len(self.ania.INTENTS)}'
    
    def mostrar_error(self, mensaje_error):
        """Muestra un mensaje de error"""
        self.agregar_mensaje_chat("Sistema", mensaje_error, True)
    
    def limpiar_chat(self, instance):
        """Limpia todo el chat"""
        self.chat_container.clear_widgets()
        self.ania.chat_history.clear()
        
        # Agregar mensaje de bienvenida nuevamente
        self.mostrar_bienvenida()
        
        # Mostrar confirmación
        self.agregar_mensaje_chat("Ania", "💬 **Chat limpiado** - Historial borrado", True)


class MainApp(App):
    def build(self):
        self.title = 'Ania Chatbot Local'
        return MiApp()


if __name__ == '__main__':
    # Configuración de la ventana para pruebas
    Window.size = (400, 700)
    MainApp().run()