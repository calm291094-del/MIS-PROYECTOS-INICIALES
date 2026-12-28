# ============================
# CLASE 10: ContextualResponseGenerator
# ============================
import random
from typing import Dict

class ContextualResponseGenerator:
    """Genera respuestas contextuales e inteligentes"""
    
    def __init__(self, memory_system, context_manager):
        self.memory = memory_system
        self.context = context_manager
        self.user_name = memory_system.user_name
    
    def generate_response(self, user_input: str, intent_analysis: Dict) -> str:
        """Genera respuesta basada en análisis de intención"""
        
        # Obtener tema activo del contexto
        active_topics = self.context.get_active_topics()
        active_topic = active_topics[0] if active_topics else None
        
        # Respuesta según intención
        intent = intent_analysis.get('intencion_principal', 'conversacion')
        
        if intent == 'agregar_tarea':
            return self._generate_task_response(user_input, intent_analysis)
        elif intent == 'consultar_tareas':
            return self._generate_task_list_response()
        elif intent == 'saludo_personalizado':
            return self._generate_personalized_greeting()
        elif active_topic:
            return self._generate_contextual_response(active_topic)
        else:
            return self._generate_general_response(intent)
    
    def _generate_task_response(self, user_input, analysis):
        """Genera respuesta para tareas"""
        params = analysis.get('parametros', {})
        desc = params.get('tarea_descripcion', 'una tarea importante')
        
        responses = [
            f"✅ **¡Tarea registrada, {self.user_name}!**\n\nHe añadido '{desc}' a tu lista.",
            f"📝 **¡Anotado!**\n\n'{desc}' ya está en tus pendientes, {self.user_name}.",
            f"🎯 **¡Agendado!**\n\nTarea: {desc}\nPara: {self.user_name}"
        ]
        
        return random.choice(responses)
    
    def _generate_task_list_response(self):
        """Genera respuesta para listar tareas"""
        hora = datetime.datetime.now().strftime("%H:%M")
        
        responses = [
            f"📋 **¡Lista de tareas, {self.user_name}!**\n\nSon las {hora} - momento perfecto para organizarse.",
            f"📊 **Vista de productividad**\n\nRevisando tus actividades, {self.user_name}..."
        ]
        
        return random.choice(responses)
    
    def _generate_personalized_greeting(self):
        """Genera saludo personalizado"""
        hora_actual = datetime.datetime.now().hour
        
        if 5 <= hora_actual < 12:
            momento = "buenos días"
        elif 12 <= hora_actual < 19:
            momento = "buenas tardes"
        else:
            momento = "buenas noches"
        
        responses = [
            f"¡{momento.capitalize()} {self.user_name}! 😊 ¿En qué puedo ayudarte hoy?",
            f"¡Hola {self.user_name}! 🌟 Me alegra verte de nuevo.",
            f"¡{momento.capitalize()}, {self.user_name}! 💪 Lista para ayudarte."
        ]
        
        return random.choice(responses)
    
    def _generate_contextual_response(self, active_topic):
        """Genera respuesta contextual"""
        topic_responses = {
            'tareas': [
                f"Hablando de {active_topic}, {self.user_name}... ¿Necesitas ayuda con algo específico?",
                f"Volviendo al tema de {active_topic}, ¿en qué puedo asistirte más?"
            ],
            'anime': [
                f"¡{self.user_name}! ¿Sigues pensando en anime? Tengo recomendaciones si quieres.",
                f"El tema anime siempre es fascinante. ¿Hablamos de alguna serie?"
            ],
            'cafe': [
                f"[Toma café virtual] Hablando de café, {self.user_name}... ¿Te apetece una recomendación?",
                f"El café siempre mejora la conversación. ¿Tienes algún método favorito?"
            ]
        }
        
        if active_topic in topic_responses:
            return random.choice(topic_responses[active_topic])
        
        return f"Sobre {active_topic}, {self.user_name}. ¿Qué te gustaría saber?"
    
    def _generate_general_response(self, intent):
        """Genera respuesta general"""
        general_responses = [
            f"Interesante, {self.user_name}. [Asiente] ¿Podrías contarme más sobre eso?",
            f"Me gusta cómo piensas, {self.user_name}. [Sonríe] ¿Qué más tienes en mente?",
            f"[Toca su barbilla pensativamente] {self.user_name}, eso es fascinante."
        ]
        
        return random.choice(general_responses)