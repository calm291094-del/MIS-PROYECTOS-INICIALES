# UltraAdvancedAniaChatbot.py - Versión corregida para cargar JSON
import os
import json
import random
import datetime
import threading
import queue
from typing import Dict, List

# Importar módulos necesarios
try:
    from MathProcessor import MathProcessor
    from AdvancedNLPProcessor import AdvancedNLPProcessor
    from AdvancedTextNormalizer import AdvancedTextNormalizer
    from TrainingDataGenerator import TrainingDataGenerator
    from JsonKnowledgeLoader import JsonKnowledgeLoader
    from IntelligentResponseFinder import IntelligentResponseFinder
    from MobileMemorySystem import MobileMemorySystem
    from TaskManager import TaskManager
except ImportError:
    # Si falla, definir clases mínimas
    print("⚠️ Algunos módulos no se pudieron importar, usando versiones mínimas")
    
    class MathProcessor:
        def procesar_expresion_matematica(self, texto):
            return None
    
    class AdvancedNLPProcessor:
        def detectar_intencion_avanzada(self, texto, contexto):
            return {'intencion_principal': 'conversacion', 'parametros': {}}
    
    class TrainingDataGenerator:
        def generate_complete_training_data(self):
            return {"entrenar": []}
    
    class JsonKnowledgeLoader:
        def __init__(self, callback=None):
            self.callback = callback
        
        def load_all_knowledge_optimized(self):
            return {"entrenar": [], "contadores": {"total_responses": 0}}
    
    class IntelligentResponseFinder:
        def __init__(self, kb, nlp):
            self.knowledge_base = kb
        
        def find_best_response(self, texto, contexto):
            return "Estoy aprendiendo todavía..."
    
    class MobileMemorySystem:
        def __init__(self):
            self.user_name = "Usuario"
        
        def extract_name_from_text(self, texto):
            return None
        
        def add_to_history(self, user, bot):
            pass
        
        def save_memory(self, force=False):
            pass
    
    class TaskManager:
        def __init__(self, memory):
            pass

class UltraAdvancedAniaChatbot:
    """Chatbot Ania definitivo - Versión π+ completamente funcional"""
    
    def __init__(self, update_callback=None):
        print("🤖 Inicializando Ania π+...")
        
        # Inicializar componentes básicos
        self.nlp_processor = AdvancedNLPProcessor()
        self.math_processor = MathProcessor()
        self.generator = TrainingDataGenerator()
        self.memory = MobileMemorySystem()
        
        # Estado del sistema
        self.loading_complete = False
        self.conversation_context = []
        self.knowledge_base = None
        self.response_finder = None
        self.task_manager = None
        
        # Estadísticas
        self.conversation_count = 0
        self.total_responses = 0
        
        # Callback para actualizaciones
        self.update_callback = update_callback or (lambda msg: print(f"[Ania] {msg}"))
        
        # Cargar conocimientos en segundo plano
        self._start_loading()

    def _start_loading(self):
        """Carga asíncrona de conocimientos"""
        def load_task():
            try:
                self.update_callback("🔄 Cargando conocimientos...")
                
                # 1. Cargar conocimientos generados
                self.update_callback("📝 Generando datos de entrenamiento...")
                training_data = self.generator.generate_complete_training_data()
                
                # 2. Cargar archivos JSON externos
                self.update_callback("📂 Buscando archivos JSON...")
                knowledge_loader = JsonKnowledgeLoader(self.update_callback)
                json_knowledge = knowledge_loader.load_all_knowledge_optimized()
                
                # 3. Combinar conocimientos
                self.knowledge_base = {
                    "entrenar": training_data.get("entrenar", []) + json_knowledge.get("entrenar", []),
                    "contadores": {
                        "total_responses": len(training_data.get("entrenar", [])) + 
                                         json_knowledge.get("contadores", {}).get("total_responses", 0),
                        "patrones_totales": 0,
                        "intentos_totales": len(training_data.get("entrenar", [])) + 
                                          len(json_knowledge.get("entrenar", []))
                    }
                }
                
                # 4. Inicializar buscador de respuestas
                self.update_callback("🔍 Inicializando buscador...")
                self.response_finder = IntelligentResponseFinder(self.knowledge_base, self.nlp_processor)
                
                # 5. Inicializar gestor de tareas
                self.update_callback("📋 Configurando tareas...")
                self.task_manager = TaskManager(self.memory)
                
                # 6. Calcular estadísticas
                self.total_responses = self.knowledge_base["contadores"]["total_responses"]
                
                # 7. Marcar como listo
                self.loading_complete = True
                self.update_callback(f"✅ Sistema cargado: {self.total_responses} respuestas")
                self.update_callback(f"👤 Usuario: {self.memory.user_name}")
                
            except Exception as e:
                self.update_callback(f"⚠️ Error en carga: {str(e)[:50]}")
                # Crear sistema mínimo
                self.knowledge_base = {"entrenar": [], "contadores": {"total_responses": 0}}
                self.response_finder = IntelligentResponseFinder(self.knowledge_base, self.nlp_processor)
                self.loading_complete = True
        
        thread = threading.Thread(target=load_task, daemon=True)
        thread.start()

    def get_response(self, user_input):
        """Obtener respuesta del chatbot"""
        if not self.loading_complete:
            return "[cargando] Un momento, estoy inicializando..."
        
        self.conversation_count += 1
        
        # Limpiar entrada
        user_input = user_input.strip()
        if not user_input:
            return "¿Sí? [inclina la cabeza]"
        
        # 1. Matemáticas
        math_result = self.math_processor.procesar_expresion_matematica(user_input)
        if math_result and "ERROR" not in math_result:
            return f"🧮 Resultado: {math_result} [sonríe]"
        
        # 2. Extraer nombre si es presentación
        nombre = self.memory.extract_name_from_text(user_input)
        if nombre:
            self.memory.user_name = nombre
            return f"¡Hola {nombre}! 😊 ¿En qué puedo ayudarte?"
        
        # 3. Consultas de tiempo/fecha
        if any(palabra in user_input.lower() for palabra in ['hora', 'fecha', 'día', 'hoy']):
            ahora = datetime.datetime.now()
            if 'hora' in user_input.lower():
                return f"⏰ Son las {ahora.strftime('%H:%M')}."
            else:
                return f"📅 Hoy es {ahora.strftime('%d/%m/%Y')}."
        
        # 4. Usar NLP para detectar intención
        contexto = [ctx['user'] for ctx in self.conversation_context[-3:]] if self.conversation_context else []
        try:
            analisis = self.nlp_processor.detectar_intencion_avanzada(user_input, contexto)
        except:
            analisis = {'intencion_principal': 'conversacion', 'parametros': {}}
        
        # 5. Manejar tareas si hay gestor
        if self.task_manager and analisis.get('accion_requerida'):
            respuesta_tarea = self._handle_task_action(user_input, analisis)
            if respuesta_tarea:
                self._record_conversation(user_input, respuesta_tarea, analisis)
                return respuesta_tarea
        
        # 6. Buscar respuesta en conocimiento
        if self.response_finder:
            respuesta = self.response_finder.find_best_response(user_input, self.conversation_context)
        else:
            # Respuestas por defecto por intención
            intencion = analisis.get('intencion_principal', 'conversacion')
            respuestas_por_defecto = {
                'saludo': ["¡Hola! ¿Cómo estás?", "¡Saludos!", "¡Hey! 😊"],
                'despedida': ["¡Hasta luego!", "¡Adiós!", "¡Nos vemos! 👋"],
                'gratitud': ["¡De nada!", "¡Un placer!", "¡Para eso estoy! 💖"],
                'pregunta': ["Buena pregunta...", "Interesante...", "Déjame pensarlo 🤔"],
                'conversacion': ["Cuéntame más...", "Interesante, sigue...", "Me gusta este tema 😊"]
            }
            respuesta = random.choice(respuestas_por_defecto.get(intencion, ["¡Vaya! ¿Y qué más?"]))
        
        # 7. Enriquecer respuesta si NLP lo soporta
        if hasattr(self.nlp_processor, 'enriquecer_respuesta_con_jerga'):
            categoria = analisis.get('intencion_principal', 'general')
            respuesta = self.nlp_processor.enriquecer_respuesta_con_jerga(respuesta, categoria)
        
        # 8. Registrar conversación
        self._record_conversation(user_input, respuesta, analisis)
        
        return respuesta

    def _handle_task_action(self, user_input, analisis):
        """Manejar acciones de tareas"""
        accion = analisis.get('accion_requerida')
        params = analisis.get('parametros', {})
        
        if accion == 'añadir_tarea':
            desc = params.get('tarea_descripcion', ' '.join(user_input.split()[-5:]))
            if desc:
                task = self.task_manager.add_task(desc)
                return f"✅ Tarea añadida: {desc}"
        
        elif accion == 'listar_tareas':
            tasks = self.task_manager.list_tasks()
            if tasks:
                lista = "\n".join([f"{i+1}. {t['descripcion']}" for i, t in enumerate(tasks[:5])])
                return f"📋 Tus tareas:\n{lista}"
            else:
                return "🎉 ¡No hay tareas pendientes!"
        
        return None

    def _record_conversation(self, user_input, respuesta, analisis):
        """Registrar conversación en contexto"""
        self.conversation_context.append({
            'user': user_input,
            'bot': respuesta,
            'timestamp': datetime.datetime.now().isoformat(),
            'intencion': analisis.get('intencion_principal', 'desconocida')
        })
        
        # Limitar contexto
        if len(self.conversation_context) > 10:
            self.conversation_context = self.conversation_context[-10:]
        
        # Guardar en memoria
        self.memory.add_to_history(user_input, respuesta)

    def get_system_stats(self):
        """Obtener estadísticas del sistema"""
        return {
            'versión': 'π+ 9.0',
            'conversaciones': self.conversation_count,
            'usuario': self.memory.user_name,
            'respuestas_disponibles': self.total_responses,
            'tareas_activas': len(self.task_manager.tasks) if self.task_manager else 0,
            'cargado': self.loading_complete
        }

    def run_maintenance(self):
        """Ejecutar mantenimiento"""
        self.update_callback("🛠️ Ejecutando mantenimiento...")
        if hasattr(self.memory, 'save_memory'):
            self.memory.save_memory(force=True)
        return "✅ Mantenimiento completado"