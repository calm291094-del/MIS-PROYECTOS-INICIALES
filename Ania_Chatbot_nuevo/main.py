#!/usr/bin/env python3
# main.py - Ania Chatbot para Pydroid 3
import os
import sys
import json
import pickle
import datetime
import math
import re
import random
from pathlib import Path

print("🤖 Ania Chatbot - Iniciando en Pydroid 3...")

# Configurar antes de importar Kivy
os.environ['KIVY_NO_ARGS'] = '1'
os.environ['KIVY_NO_CONFIG'] = '1'
os.environ['KIVY_NO_FILELOG'] = '1'
os.environ['KIVY_NO_CONSOLELOG'] = '1'

# Configurar rutas
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'clases'))

try:
    from JsonLoader import JsonLoader
    from EnhancedChatbot import EnhancedChatbot
    CHATBOT_READY = True
except ImportError as e:
    print(f"⚠️ Error importando módulos: {e}")
    CHATBOT_READY = False

# ============================================================================
# CARGAR CHATBOT
# ============================================================================
class ChatbotManager:
    def __init__(self):
        self.knowledge_base = {}
        self.ml_enabled = False
        self.stats = {}
        self.load_chatbot()
    
    def load_chatbot(self):
        try:
            if not CHATBOT_READY:
                raise ImportError("Chatbot no disponible")
            
            print("📚 Cargando conocimiento...")
            
            # Cargar JSONs
            loader = JsonLoader()
            knowledge_base = loader.load_all_knowledge_optimized(max_files=100)
            
            # Cargar modelo ML
            model_dir = os.path.join(current_dir, 'model_chatbot')
            ml_model = ml_vectorizer = ml_encoder = None
            ml_intents = {}
            
            if os.path.exists(model_dir):
                try:
                    model_path = os.path.join(model_dir, 'complete_model.pkl')
                    if os.path.exists(model_path):
                        with open(model_path, 'rb') as f:
                            data = pickle.load(f)
                            ml_model = data
                    self.ml_enabled = ml_model is not None
                except Exception as e:
                    print(f"⚠️ Error modelo ML: {e}")
            
            # Crear chatbot
            self.chatbot = EnhancedChatbot(
                ml_model=ml_model,
                ml_vectorizer=ml_vectorizer,
                ml_encoder=ml_encoder,
                ml_intents=ml_intents
            )
            self.chatbot.load_knowledge(knowledge_base)
            self.knowledge_base = knowledge_base
            
            # Obtener estadísticas
            self.stats = self.chatbot.get_knowledge_stats()
            
            print(f"✅ Chatbot cargado: {len(knowledge_base)} tags")
            print(f"📊 Estadísticas: {self.stats}")
            
        except Exception as e:
            print(f"❌ Error cargando chatbot: {e}")
            self.chatbot = MockChatbot()
            self.stats = {"total_patterns": 0, "total_responses": 0, "unique_tags": 0}
    
    def get_response(self, text):
        try:
            return self.chatbot.get_response(text)
        except Exception as e:
            return f"Error: {str(e)[:100]}"
    
    def get_stats(self):
        return self.stats

class MockChatbot:
    def __init__(self):
        self.ml_enabled = False
    
    def get_response(self, text):
        responses = [
            "¡Hola! Soy Ania 🤖",
            "Estoy aquí para ayudarte ☕",
            "Me encanta el café y los animes ✨",
            "¿En qué puedo asistirte hoy? 🧠",
            "¡Pregúntame lo que quieras! 📚"
        ]
        return random.choice(responses)
    
    def get_knowledge_stats(self):
        return {"total_patterns": 0, "total_responses": 0, "unique_tags": 0}

# Crear instancia global
chatbot_manager = ChatbotManager()

# ============================================================================
# INTERFAZ KIVY SIMPLIFICADA
# ============================================================================
try:
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.label import Label
    from kivy.uix.textinput import TextInput
    from kivy.uix.button import Button
    from kivy.uix.widget import Widget
    from kivy.core.window import Window
    from kivy.clock import Clock
    from kivy.graphics import Color, Rectangle
    from kivy.metrics import dp, sp
    from kivy.uix.relativelayout import RelativeLayout
    from kivy.properties import StringProperty, ListProperty
    
    print("✅ Kivy importado correctamente")
    
except Exception as e:
    print(f"❌ Error importando Kivy: {e}")
    sys.exit(1)

class ChatMessage(BoxLayout):
    """Widget para mostrar un mensaje"""
    def __init__(self, text, is_user=False, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(80)
        self.padding = [dp(10), dp(5)]
        self.spacing = dp(5)
        self.orientation = 'vertical'
        
        # Configurar colores
        if is_user:
            bg_color = (0.1, 0.5, 0.9, 1)  # Azul usuario
            sender = "Tú"
        else:
            bg_color = (0.3, 0.3, 0.3, 1)  # Gris bot
            sender = "Ania"
        
        # Etiqueta del remitente
        sender_label = Label(
            text=sender,
            size_hint_y=None,
            height=dp(20),
            color=(1, 1, 1, 1),
            bold=True,
            font_size=sp(12)
        )
        
        # Etiqueta del mensaje
        msg_label = Label(
            text=text,
            size_hint_y=None,
            color=(1, 1, 1, 1),
            halign='left',
            valign='top',
            text_size=(Window.width * 0.8, None)
        )
        msg_label.bind(texture_size=msg_label.setter('size'))
        msg_label.bind(
            size=lambda instance, value: setattr(self, 'height', 
                msg_label.height + dp(30))
        )
        
        self.add_widget(sender_label)
        self.add_widget(msg_label)
        
        # Fondo
        with self.canvas.before:
            Color(*bg_color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class ChatScreen(BoxLayout):
    """Pantalla principal del chat"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(2)
        self.padding = dp(2)
        
        # Historial
        self.history = []
        self.message_count = 0
        
        # Crear interfaz
        self.create_ui()
        
        # Mensaje de bienvenida
        Clock.schedule_once(self.show_welcome, 0.5)
    
    def create_ui(self):
        """Crear interfaz de usuario"""
        
        # Barra superior
        header = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=dp(5)
        )
        header.canvas.before.clear()
        with header.canvas.before:
            Color(0.2, 0.6, 0.8, 1)
            Rectangle(pos=header.pos, size=header.size)
        
        title = Label(
            text='🤖 Ania Chatbot',
            font_size=sp(18),
            bold=True,
            color=(1, 1, 1, 1)
        )
        
        stats = Label(
            text=f"[{len(chatbot_manager.knowledge_base)} tags]",
            font_size=sp(12),
            color=(0.8, 0.8, 0.8, 1)
        )
        
        header.add_widget(title)
        header.add_widget(stats)
        self.add_widget(header)
        
        # Área de chat con scroll
        scroll_view = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False
        )
        
        self.chat_container = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(5),
            padding=[dp(5), dp(5)]
        )
        self.chat_container.bind(
            minimum_height=self.chat_container.setter('height')
        )
        
        scroll_view.add_widget(self.chat_container)
        self.add_widget(scroll_view)
        
        # Área de entrada
        input_box = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=dp(5),
            spacing=dp(5)
        )
        
        self.input_field = TextInput(
            hint_text='Escribe tu mensaje...',
            multiline=False,
            size_hint=(0.7, 1),
            background_color=(0.2, 0.2, 0.2, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(1, 1, 1, 1),
            font_size=sp(14),
            padding=dp(10)
        )
        self.input_field.bind(on_text_validate=self.send_message)
        
        send_btn = Button(
            text='Enviar',
            size_hint=(0.3, 1),
            background_color=(0.2, 0.6, 0.8, 1),
            color=(1, 1, 1, 1),
            font_size=sp(14)
        )
        send_btn.bind(on_press=self.send_message)
        
        input_box.add_widget(self.input_field)
        input_box.add_widget(send_btn)
        self.add_widget(input_box)
        
        # Barra inferior
        footer = BoxLayout(
            size_hint_y=None,
            height=dp(30),
            padding=[dp(10), 0]
        )
        
        self.counter = Label(
            text='Mensajes: 0',
            font_size=sp(10),
            color=(0.7, 0.7, 0.7, 1)
        )
        
        self.time_label = Label(
            text='00:00',
            font_size=sp(10),
            color=(0.7, 0.7, 0.7, 1)
        )
        
        footer.add_widget(self.counter)
        footer.add_widget(self.time_label)
        self.add_widget(footer)
        
        # Actualizar hora
        Clock.schedule_interval(self.update_time, 1)
    
    def show_welcome(self, dt):
        """Mostrar mensaje de bienvenida"""
        welcome = """¡Hola! Soy Ania, tu asistente con personalidad anime ☕✨

Comandos disponibles:
• /ayuda - Muestra todos los comandos
• /estadisticas - Estadísticas del chatbot
• /tags - Muestra tags disponibles
• /hora - Hora actual
• /fecha - Fecha actual
• /random - Dato aleatorio
• /calcula - Calculadora básica
• /temperatura - Convertidor de temperatura
• /limpiar - Limpiar chat
• /guardar - Guardar conversación"""
        
        self.add_message(welcome, False)
    
    def add_message(self, text, is_user=False):
        """Añadir mensaje al chat"""
        # Limitar texto largo
        if len(text) > 1000:
            text = text[:997] + "..."
        
        msg = ChatMessage(text, is_user)
        self.chat_container.add_widget(msg)
        
        # Actualizar contador
        if is_user:
            self.message_count += 1
            self.counter.text = f'Mensajes: {self.message_count}'
        
        # Guardar en historial
        self.history.append({
            'text': text,
            'is_user': is_user,
            'time': datetime.datetime.now().isoformat()
        })
        
        # Scroll automático
        Clock.schedule_once(self.scroll_to_bottom, 0.1)
    
    def scroll_to_bottom(self, dt):
        """Scroll al final del chat"""
        if self.chat_container.height > self.parent.height:
            self.parent.scroll_y = 0
    
    def send_message(self, instance=None):
        """Enviar mensaje"""
        text = self.input_field.text.strip()
        if not text:
            return
        
        # Limpiar campo
        self.input_field.text = ''
        
        # Añadir mensaje del usuario
        self.add_message(text, True)
        
        # Procesar respuesta
        Clock.schedule_once(lambda dt: self.get_bot_response(text), 0.1)
    
    def get_bot_response(self, user_text):
        """Obtener respuesta del bot"""
        try:
            if user_text.startswith('/'):
                response = self.process_command(user_text)
            else:
                response = chatbot_manager.get_response(user_text)
            
            self.add_message(response, False)
            
        except Exception as e:
            self.add_message(f"Error: {str(e)[:50]}", False)
    
    def process_command(self, cmd):
        """Procesar comandos"""
        parts = cmd.split()
        cmd_base = parts[0].lower()
        
        if cmd_base == '/ayuda':
            return '''📚 COMANDOS DISPONIBLES:

📊 INFORMACIÓN:
/ayuda - Esta ayuda
/estadisticas - Estadísticas
/version - Versión del chatbot
/tags - Tags disponibles

💬 UTILIDADES:
/hora - Hora actual
/fecha - Fecha actual
/random - Dato aleatorio
/calcula [expresión] - Calculadora
/temperatura [valor] - Conversor
/pi - Valor de π

⚙️ CHAT:
/limpiar - Limpiar chat
/guardar - Guardar conversación
/cargar - Cargar JSONs'''
        
        elif cmd_base == '/estadisticas':
            stats = chatbot_manager.get_stats()
            return f'''📊 ESTADÍSTICAS:
• Tags únicos: {stats.get('unique_tags', 0)}
• Patrones: {stats.get('total_patterns', 0)}
• Respuestas: {stats.get('total_responses', 0)}
• ML: {'✅ Activado' if chatbot_manager.ml_enabled else '❌ Desactivado'}
• Mensajes: {self.message_count}'''
        
        elif cmd_base == '/tags':
            tags = list(chatbot_manager.knowledge_base.keys())
            if tags:
                tags_str = ', '.join(tags[:8])
                if len(tags) > 8:
                    tags_str += f'... y {len(tags)-8} más'
                return f'🏷️ Tags ({len(tags)}):\n{tags_str}'
            return 'No hay tags cargados'
        
        elif cmd_base == '/hora':
            return f'⏰ {datetime.datetime.now().strftime("%H:%M:%S")}'
        
        elif cmd_base == '/fecha':
            return f'📅 {datetime.datetime.now().strftime("%A, %d/%m/%Y")}'
        
        elif cmd_base == '/random':
            facts = [
                "El café es la segunda bebida más consumida en el mundo.",
                "π tiene infinitos decimales sin patrón.",
                "El primer chatbot (ELIZA) se creó en 1966.",
                "Python fue nombrado por Monty Python.",
                "Un día en Venus dura más que un año en Venus."
            ]
            return f'🎲 {random.choice(facts)}'
        
        elif cmd_base == '/version':
            return '🤖 Ania π+ v11.0 - Asistente Anime'
        
        elif cmd_base == '/pi':
            return f'π ≈ {math.pi:.10f}'
        
        elif cmd_base == '/limpiar':
            self.chat_container.clear_widgets()
            self.message_count = 0
            self.counter.text = 'Mensajes: 0'
            self.show_welcome(0)
            return '✅ Chat limpiado'
        
        elif cmd_base == '/guardar':
            try:
                filename = f"chat_ania_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt"
                with open(filename, 'w', encoding='utf-8') as f:
                    for msg in self.history:
                        sender = "Tú" if msg['is_user'] else "Ania"
                        time_str = datetime.datetime.fromisoformat(msg['time']).strftime("%H:%M")
                        f.write(f"[{time_str}] {sender}: {msg['text']}\n")
                return f'✅ Guardado: {filename}'
            except Exception as e:
                return f'❌ Error: {str(e)}'
        
        elif cmd_base == '/cargar':
            return '📁 Coloca los JSONs en /knowledge_base y reinicia la app'
        
        elif cmd_base == '/calcula' and len(parts) > 1:
            try:
                expr = ' '.join(parts[1:])
                expr = re.sub(r'[^0-9+\-*/().\s]', '', expr)
                result = eval(expr, {"__builtins__": {}}, {})
                return f'🧮 {expr} = {result}'
            except:
                return '❌ Error en el cálculo'
        
        elif cmd_base == '/temperatura' and len(parts) > 1:
            try:
                temp = parts[1]
                match = re.match(r'([-+]?\d*\.?\d+)\s*([CF])', temp, re.IGNORECASE)
                if match:
                    val, unit = match.groups()
                    val = float(val)
                    unit = unit.upper()
                    
                    if unit == 'C':
                        f = (val * 9/5) + 32
                        return f'🌡️ {val}°C = {f:.1f}°F'
                    else:
                        c = (val - 32) * 5/9
                        return f'🌡️ {val}°F = {c:.1f}°C'
                return '❌ Formato: 25C o 77F'
            except:
                return '❌ Error en conversión'
        
        else:
            # Intentar como pregunta normal
            try:
                return chatbot_manager.get_response(cmd)
            except:
                return f'❌ Comando no reconocido: {cmd_base}'
    
    def update_time(self, dt):
        """Actualizar hora"""
        self.time_label.text = datetime.datetime.now().strftime('%H:%M')

class AniaChatbotApp(App):
    """Aplicación principal"""
    def build(self):
        self.title = 'Ania Chatbot π+'
        
        # Configurar tamaño de ventana
        Window.size = (400, 700)
        Window.clearcolor = (0.1, 0.1, 0.1, 1)
        
        return ChatScreen()
    
    def on_start(self):
        """Al iniciar la app"""
        print("🚀 Aplicación iniciada correctamente")
        print(f"📊 Conocimiento: {len(chatbot_manager.knowledge_base)} tags")
        print(f"🧠 ML: {'Activado' if chatbot_manager.ml_enabled else 'Desactivado'}")

# ============================================================================
# EJECUCIÓN
# ============================================================================
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🤖 ANIA CHATBOOT PYDROID 3")
    print("="*50)
    print(f"✅ Chatbot cargado: {len(chatbot_manager.knowledge_base)} tags")
    print(f"📊 Estadísticas: {chatbot_manager.get_stats()}")
    print("\n🚀 Iniciando interfaz...\n")
    
    try:
        AniaChatbotApp().run()
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        print("\n💬 Usando modo consola...\n")
        
        # Modo consola de emergencia
        print("Escribe '/ayuda' para comandos o 'salir' para terminar")
        while True:
            try:
                user = input("Tú: ").strip()
                if user.lower() in ['salir', 'exit']:
                    print("Ania: ¡Hasta pronto! ✨")
                    break
                if user.lower() == '/ayuda':
                    print("Comandos: /ayuda, /estadisticas, /tags, /salir")
                    continue
                
                response = chatbot_manager.get_response(user)
                print(f"Ania: {response}")
                
            except KeyboardInterrupt:
                print("\nAnia: ¡Hasta luego! 😊")
                break
            except Exception as e:
                print(f"Error: {e}")