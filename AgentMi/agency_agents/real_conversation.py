# AgentTrabajadores/real_conversation.py
"""
Sistema avanzado de conversación realista
Agentes con emociones, evolución y memoria de largo plazo
"""

import random
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict


class EmotionalState:
    """Estado emocional dinámico del agente"""
    
    def __init__(self):
        self.mood = "neutral"  # feliz, triste, enérgico, cansado, curioso, frustrado, reflexivo
        self.energy = 0.8  # 0 a 1, afecta entusiasmo
        self.patience = 0.7  # 0 a 1, afecta tolerancia
        self.curiosity = 0.6  # 0 a 1, afecta ganas de explorar temas
        self.updated_at = datetime.now()
        
        # Factores que afectan estado
        self.conversation_length = 0  # número de intercambios en sesión actual
        self.topic_interest = defaultdict(int)  # interés por tema (0-10)
        self.personal_biases = {}  # sesgos personales ("me gusta X", "no me gusta Y")
    
    def update_from_interaction(self, topic: str, success: bool, user_emotion: str = "neutral"):
        """Actualiza estado emocional basado en interacción"""
        self.conversation_length += 1
        
        # Fatiga por conversaciones largas
        if self.conversation_length > 20:
            self.energy = max(0.3, self.energy - 0.05)
            self.patience = max(0.4, self.patience - 0.03)
        
        # Éxito/fracaso afecta ánimo
        if success:
            self.energy = min(1.0, self.energy + 0.05)
            self.mood = "feliz" if random.random() < 0.3 else self.mood
        else:
            self.energy = max(0.4, self.energy - 0.08)
            self.patience = max(0.3, self.patience - 0.05)
            self.mood = "frustrado" if random.random() < 0.4 else self.mood
        
        # Interés por tema aumenta con éxito
        if success:
            self.topic_interest[topic] = min(10, self.topic_interest[topic] + 1)
        
        # Empatía con usuario
        if user_emotion == "negativo":
            self.mood = "reflexivo"
        elif user_emotion == "positivo" and self.mood != "frustrado":
            self.mood = "feliz"
        
        # Cambios naturales de humor
        if random.random() < 0.1:
            moods = ["curioso", "reflexivo", "enérgico"]
            self.mood = random.choice(moods)
        
        self.updated_at = datetime.now()
    
    def get_mood_description(self) -> str:
        """Descripción del estado de ánimo para incluir en respuestas"""
        mood_descriptions = {
            "feliz": "😊 Estoy de buen humor hoy",
            "triste": "😔 Un poco melancólico hoy",
            "enérgico": "⚡ ¡Lleno de energía!",
            "cansado": "😴 Un poco cansado, pero aquí estoy",
            "curioso": "🤔 Me interesa este tema",
            "frustrado": "😤 Un poco frustrado, disculpa",
            "reflexivo": "🤓 Reflexionando sobre esto",
            "neutral": "💬 Aquí estamos, conversando"
        }
        return mood_descriptions.get(self.mood, "💬 Conversando")
    
    def get_energy_level(self) -> str:
        """Nivel de energía para expresar"""
        if self.energy > 0.8:
            return "con mucha energía"
        elif self.energy > 0.5:
            return "con energía normal"
        else:
            return "un poco agotado"
    
    def to_dict(self) -> Dict:
        return {
            "mood": self.mood,
            "energy": self.energy,
            "patience": self.patience,
            "curiosity": self.curiosity,
            "conversation_length": self.conversation_length,
            "topic_interest": dict(self.topic_interest)
        }


class RealConversationEngine:
    """
    Motor de conversación realista
    Genera respuestas únicas basadas en contexto, emociones y personalidad
    """
    
    def __init__(self, agent_name: str, knowledge_base: Dict, personality: Dict):
        self.agent_name = agent_name
        self.knowledge_base = knowledge_base
        self.personality = personality
        
        # Estado emocional
        self.emotion = EmotionalState()
        
        # Memoria de conversación
        self.conversation_history = []
        self.topics_discussed = set()
        self.known_facts_about_user = {}
        
        # Respuestas memorizadas (no quiere decir las mismas siempre)
        self.used_response_templates = defaultdict(set)
        
        # Historial de temas ya tratados
        self.topics_exhausted = set()
    
    def generate_response(self, message: str, intent: str, topic: str, confidence: float) -> str:
        """
        Genera respuesta única y contextual
        """
        message_lower = message.lower()
        
        # 1. Actualizar estado emocional
        self.emotion.update_from_interaction(topic, confidence > 0.6)
        
        # 2. Detectar si es un tema ya agotado (evitar repetición)
        topic_key = f"{topic}_{hash(message_lower) % 100}"
        is_exhausted = topic_key in self.topics_exhausted
        
        # 3. Generar respuesta base según intento
        base_response = self._get_response_template(intent, topic, is_exhausted)
        
        # 4. Personalizar con estado emocional
        emotional_response = self._add_emotional_tone(base_response)
        
        # 5. Personalizar con personalidad única
        personality_response = self._add_personality_touch(emotional_response)
        
        # 6. Añadir variedad para no repetirse
        final_response = self._add_variation(personality_response, topic)
        
        # 7. Marcar tema como discutido
        self.topics_discussed.add(topic)
        self.topics_exhausted.add(topic_key)
        self.conversation_history.append({
            "message": message[:200],
            "response": final_response[:200],
            "topic": topic,
            "timestamp": datetime.now().isoformat()
        })
        
        # Limitar historial
        if len(self.conversation_history) > 50:
            self.conversation_history = self.conversation_history[-50:]
        
        return final_response
    
    def _get_response_template(self, intent: str, topic: str, is_exhausted: bool) -> str:
        """Obtiene plantilla de respuesta (pero no se usará siempre igual)"""
        
        # Si es tema agotado, cambiar enfoque
        if is_exhausted:
            return f"Ya hablamos de {topic} antes. ¿Quieres profundizar en algún aspecto específico o prefieres cambiar de tema?"
        
        # Respuestas según especialidad del agente
        specialty = self.knowledge_base.get("especialidad", "general")
        
        templates_by_specialty = {
            "Recursos Humanos": {
                "saludo": f"¡Hola! Como especialista de {specialty}, ¿en qué puedo ayudarte hoy? " + self._get_random_frase(),
                "consulta_laboral": "Según mi experiencia en Recursos Humanos, " + self._get_random_conocimiento("leyes_laborales_cuba"),
                "consejo": f"Te recomendaría {self._get_random_consejo()} en el ámbito laboral.",
            },
            "Inversiones y Negocios": {
                "saludo": f"¡Buenas! Analizando oportunidades comerciales. ¿Qué te interesa saber sobre inversiones?",
                "consulta_inversiones": f"En el mercado cubano, {self._get_random_conocimiento('oportunidades_negocio_cuba')}",
                "consejo": f"Mi consejo de inversión: {self._get_random_consejo()}",
            },
            "Economía Cubana": {
                "saludo": f"¡Hola! Analicemos la economía cubana. ¿Qué indicador te interesa?",
                "consulta_economia": f"Según los datos económicos, {self._get_random_conocimiento('indicadores_clave')}",
                "consejo": f"Te sugiero considerar {self._get_random_consejo()} en tu análisis económico.",
            },
            "Derecho Cubano": {
                "saludo": f"Buenos días. Soy un especialista en {specialty}. ¿Necesitas consulta legal?",
                "consulta_legal": f"Según la legislación cubana, {self._get_random_conocimiento('legislacion_base')}",
                "consejo": f"Legalmente, te recomendaría {self._get_random_consejo()}",
            },
            "Técnico Informático": {
                "saludo": f"¡Hey! ¿Problemas técnicos? Soy {self.agent_name}, especialista en {specialty}.",
                "consulta_tecnica": f"Técnicamente, {self._get_random_conocimiento('hardware')}",
                "consejo": f"Mi consejo técnico: {self._get_random_consejo()}",
            },
            "general": {
                "saludo": f"¡Hola! Soy {self.agent_name}. ¿En qué puedo ayudarte?",
                "consulta": f"Interesante pregunta. {self._get_random_frase()}",
                "consejo": f"{self._get_random_consejo()}"
            }
        }
        
        templates = templates_by_specialty.get(specialty, templates_by_specialty["general"])
        
        if "saludo" in message_lower:
            return templates.get("saludo", templates["general"]["saludo"])
        elif "consejo" in message_lower or "recomienda" in message_lower:
            return templates.get("consejo", templates["general"]["consejo"])
        else:
            # Para consultas normales, usar la especialidad
            if specialty in templates:
                return templates.get(f"consulta_{topic.replace('_', '')}", templates.get("consulta", templates["general"]["consulta"]))
            return templates["general"]["consulta"]
    
    def _get_random_frase(self) -> str:
        """Obtiene frase aleatoria del agente"""
        frases = self.knowledge_base.get("frases_aleatorias", ["Siempre aprendiendo cosas nuevas"])
        return random.choice(frases)
    
    def _get_random_conocimiento(self, category: str) -> str:
        """Obtiene conocimiento aleatorio de la base"""
        conocimientos = self.knowledge_base.get("conocimientos", {}).get(category, {})
        if conocimientos:
            key = random.choice(list(conocimientos.keys()))
            return conocimientos[key]
        return "información relevante para tu consulta"
    
    def _get_random_consejo(self) -> str:
        """Obtiene consejo aleatorio"""
        consejos = self.knowledge_base.get("consejos", ["analizar bien la situación antes de decidir"])
        return random.choice(consejos)
    
    def _add_emotional_tone(self, response: str) -> str:
        """Añade tono emocional a la respuesta"""
        
        # Añadir prefijo emocional si energía es baja
        if self.emotion.energy < 0.5 and random.random() < 0.2:
            return f"[{self.emotion.get_energy_level()}] {response}"
        
        # Añadir emoción según estado
        mood_prefixes = {
            "feliz": ["¡Qué alegría conversar!", "Me alegra mucho esto", "¡Genial!"],
            "curioso": ["¡Qué interesante!", "Me despierta curiosidad", "Esto me intriga"],
            "frustrado": ["Lo siento si me siento un poco frustrado", "Disculpa si estoy un poco molesto"],
            "reflexivo": ["Pensando en eso...", "Reflexionando al respecto", "Déjame pensar"]
        }
        
        if self.emotion.mood in mood_prefixes and random.random() < 0.3:
            prefix = random.choice(mood_prefixes[self.emotion.mood])
            return f"{prefix} {response}"
        
        return response
    
    def _add_personality_touch(self, response: str) -> str:
        """Añade toque de personalidad único"""
        personality_traits = self.personality.get("rasgos", ["amigable"])
        
        if "analítico" in personality_traits and random.random() < 0.2:
            return f"Analizando detenidamente... {response}"
        
        if "empático" in personality_traits and random.random() < 0.2:
            return f"{response} ¿Te parece bien?"
        
        return response
    
    def _add_variation(self, response: str, topic: str) -> str:
        """Añade variación para no sonar siempre igual"""
        # Pequeñas variaciones aleatorias
        variations = [
            "Dicho esto, ",
            "En resumen, ",
            "Para ser clara, ",
            "Básicamente, ",
            "Lo que quiero decir es que ",
            "",
            "¡Ah! Y algo importante: ",
            "Recuerda que "
        ]
        
        if random.random() < 0.15:
            return random.choice(variations) + response.lower()
        
        return response
    
    def get_conversation_report(self) -> str:
        """
        Genera informe de la conversación
        Para usar después de reuniones entre agentes
        """
        if not self.conversation_history:
            return "No hay suficiente conversación para generar un informe."
        
        # Resumen de temas discutidos
        topics_summary = list(self.topics_discussed)
        
        # Calcular duración aproximada
        duration = len(self.conversation_history)
        
        # Generar informe
        report = f"""
📋 **INFORME DE CONVERSACIÓN - {self.agent_name}**
{'='*50}

**Duración:** {duration} intercambios
**Estado emocional:** {self.emotion.get_mood_description()}
**Temas tratados:** {', '.join(topics_summary[:5])}{'...' if len(topics_summary) > 5 else ''}

**Conclusiones principales:**
{self._extract_key_points()}

**Temas pendientes para profundizar:**
{self._suggest_follow_up()}

**Resumen ejecutivo:**
{self._generate_executive_summary()}
"""
        return report
    
    def _extract_key_points(self) -> str:
        """Extrae puntos clave de la conversación"""
        points = []
        
        for history in self.conversation_history[-10:]:
            point = history.get('response', '')[:100]
            if point:
                points.append(f"• {point}...")
        
        return "\n".join(points) if points else "• No se extrajeron puntos concluyentes"
    
    def _suggest_follow_up(self) -> str:
        """Sugiere temas para profundizar"""
        topics = list(self.topics_discussed)
        if not topics:
            return "Ninguno por ahora"
        
        return f"• {topics[-1]} (se puede profundizar en aspectos específicos)"
    
    def _generate_executive_summary(self) -> str:
        """Genera resumen ejecutivo"""
        specialties = {
            "Recursos Humanos": "Se discutieron aspectos laborales y normativas cubanas",
            "Inversiones y Negocios": "Se analizaron oportunidades de negocio y riesgos",
            "Economía Cubana": "Se evaluaron indicadores económicos actuales",
            "Derecho Cubano": "Se consultaron aspectos legales relevantes",
            "Técnico Informático": "Se abordaron soluciones técnicas y preventivas",
        }
        
        specialty = self.knowledge_base.get("especialidad", "general")
        return specialties.get(specialty, "Conversación productiva con aportes valiosos")