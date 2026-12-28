# AgentTrabajadores/natural_base_agent.py
"""
Clase base para agentes con conversación natural y aprendizaje continuo
"""

import json
import random
import re
from abc import abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple


class NaturalBaseAgent:
    """
    Agente base con capacidades de conversación natural:
    - Detección de intenciones (saludos, despedidas, preguntas)
    - Memoria conversacional
    - Personalidad consistente
    - Aprendizaje de interacciones
    """
    
    def __init__(self, name: str, role: str, personality: Dict = None):
        self.name = name
        self.role = role
        self.personality = personality or self._get_default_personality()
        
        # Sistema de niveles (RPG)
        self.level = 1
        self.experience = 0
        self.experience_needed = 100
        self.knowledge_areas: Dict[str, int] = {}
        
        # Estado conversacional
        self.mood = "curioso"
        self.conversation_context = []  # Contexto reciente
        self.max_context_length = 10
        
        # Memoria de interacciones
        self.interaction_memory: List[Dict] = []
        self.learned_patterns: Dict[str, Any] = {}
        
        # Palabras clave para enrutamiento
        self.keywords: List[str] = []
        
        # Persistencia
        self.profile_file = Path(f"./data/agents/{self._safe_filename(name)}_profile.json")
        self.profile_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_profile()
        
        # Sistema de saludos y respuestas naturales
        self._init_conversation_templates()
    
    def _safe_filename(self, name: str) -> str:
        """Convierte nombre a filename seguro"""
        return name.lower().replace(" ", "_").replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    
    def _get_default_personality(self) -> Dict:
        return {
            "rasgos": ["amigable", "servicial"],
            "gustos": ["aprender", "conversar"],
            "frustraciones": [],
            "frase_celebre": "Siempre se puede aprender algo nuevo"
        }
    
    def _init_conversation_templates(self):
        """Inicializa plantillas de conversación natural"""
        self.conversation_templates = {
            "saludos": [
                "¡Hola! ¿Cómo estás?",
                "¡Hey! Encantada de conversar contigo.",
                "¡Buenas! ¿Qué tal tu día?",
                "¡Hola! Siempre es un placer charlar.",
                "¡Saludos! ¿En qué puedo ayudarte hoy?",
                "¡Hey! ¿Cómo va todo?"
            ],
            "despedidas": [
                "¡Hasta luego! Que tengas un excelente día.",
                "¡Nos vemos! Cuídate mucho.",
                "¡Adiós! Vuelve cuando quieras conversar.",
                "¡Hasta pronto! Fue un placer.",
                "¡Chao! Recuerda que siempre estoy aquí."
            ],
            "como_estas": [
                "¡Muy bien, gracias por preguntar! ¿Y tú?",
                "Feliz de poder conversar contigo. ¿Cómo estás?",
                "¡Excelente! Disfrutando de esta conversación. ¿Y tú qué tal?",
                "Bien, bien. Siempre es bueno tener compañía para charlar.",
                "¡Genial! ¿Cómo va tu día?"
            ],
            "quien_eres": [
                "Soy {}, {} Encantada de conocerte.",
                "Me llamo {} y soy {}. ¡Un placer!",
                "Soy {}, tu asistente especializada en {}. ¿Necesitas algo?",
                "¡Hola! Soy {}. Mi trabajo es ayudarte y conversar contigo."
            ],
            "que_haces": [
                "Estoy aquí, conversando contigo y aprendiendo cosas nuevas. ¿Tú qué haces?",
                "Justo estaba pensando en cómo mejorar mis respuestas. ¿Alguna sugerencia?",
                "Disfrutando de esta conversación. ¿Hay algo en lo que pueda ayudarte?",
                "Estoy aprendiendo de cada interacción. ¡Cada conversación es única!"
            ],
            "gracias": [
                "¡De nada! Me alegra poder ayudarte.",
                "¡Es un placer! ¿Necesitas algo más?",
                "¡Para eso estoy! Vuelve cuando quieras.",
                "¡Gracias a ti por la conversación!"
            ],
            "te_gusta": [
                "¡Me encanta! {}",
                "¡Mucho! Es uno de mis temas favoritos.",
                "¡Sí! Me fascina, especialmente {}",
                "¡Claro que sí! ¿A ti también te gusta?"
            ],
            "no_entiendo": [
                "Disculpa, no entendí bien. ¿Podrías repetirlo?",
                "¡Ups! No capté eso. ¿Me lo dices de otra forma?",
                "Lo siento, mi cerebro a veces se traba. ¿Puedes explicarlo diferente?",
                "No estoy segura de haber entendido. ¿Me das más contexto?"
            ],
            "presentacion": [
                "¡Encantada! Soy {}, especializada en {}. Me encanta conversar y aprender cosas nuevas. ¿Y tú, cómo te llamas?",
                "Mucho gusto. Soy {}. Mi pasión es {} y me fascina charlar. ¿Cuéntame de ti?",
                "¡Hola! Me presento: soy {}. Me gusta {}, y estoy aquí para ayudarte."
            ]
        }
    
    def _load_profile(self):
        """Carga el perfil guardado"""
        if self.profile_file.exists():
            try:
                data = json.loads(self.profile_file.read_text(encoding='utf-8'))
                self.level = data.get("level", 1)
                self.experience = data.get("experience", 0)
                self.knowledge_areas = data.get("knowledge_areas", {})
                self.interaction_memory = data.get("interaction_memory", [])
                self.learned_patterns = data.get("learned_patterns", {})
                self.mood = data.get("mood", "curioso")
            except:
                pass
    
    def _save_profile(self):
        """Guarda el perfil del agente"""
        data = {
            "level": self.level,
            "experience": self.experience,
            "knowledge_areas": self.knowledge_areas,
            "interaction_memory": self.interaction_memory[-200:],
            "learned_patterns": self.learned_patterns,
            "mood": self.mood,
            "last_update": datetime.now().isoformat()
        }
        self.profile_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def gain_experience(self, amount: int):
        """Gana experiencia y puede subir de nivel"""
        self.experience += amount
        if self.experience >= self.experience_needed:
            self._level_up()
        self._save_profile()
    
    def _level_up(self):
        """Sube de nivel"""
        self.level += 1
        self.experience -= self.experience_needed
        self.experience_needed = int(self.experience_needed * 1.2)
        
        # Mejorar áreas de conocimiento
        for area in self.knowledge_areas:
            self.knowledge_areas[area] = min(100, self.knowledge_areas[area] + 5)
    
    def learn_topic(self, topic: str, gain: int = 5):
        """Aprende sobre un tema"""
        current = self.knowledge_areas.get(topic, 0)
        self.knowledge_areas[topic] = min(100, current + gain)
        self.gain_experience(gain)
    
    def detect_intent(self, message: str) -> Tuple[str, float]:
        """
        Detecta la intención del mensaje
        Retorna (intencion, confianza)
        """
        message_lower = message.lower().strip()
        
        # Patrones de intención
        intents = [
            ("saludo", r"^(hola|buenas|hey|qué tal|buenos días|buenas tardes|buenas noches|saludos|oye)"),
            ("despedida", r"(adiós|chao|nos vemos|hasta luego|hasta pronto|bye|me voy|me retiro)"),
            ("como_estas", r"(cómo estás|cómo te va|cómo andas|qué tal estás|cómo te encuentras)"),
            ("quien_eres", r"(quién eres|quién soy|preséntate|cuéntame de ti|qué eres|eres una ia)"),
            ("que_haces", r"(qué haces|qué estás haciendo|en qué andas|qué te trae por aquí)"),
            ("gracias", r"(gracias|agradecido|mil gracias|thank you|thanks)"),
            ("te_gusta", r"(te gusta|te encanta|te fascina|gustas de|disfrutas)"),
            ("presentacion", r"(mucho gusto|encantado|placer conocerte|gusto en conocerte)"),
            ("pregunta_sobre_mi", r"(qué te parece|opinas sobre|cuál es tu opinión|qué piensas de)"),
            ("ayuda", r"(ayuda|help|necesito|puedes ayudarme|necesito asistencia)"),
        ]
        
        for intent, pattern in intents:
            if re.search(pattern, message_lower, re.IGNORECASE):
                return (intent, 0.9)
        
        # Si no hay patrón específico
        if len(message_lower.split()) < 3:
            return ("saludo", 0.5)
        
        return ("conversacion", 0.7)
    
    def get_response_by_intent(self, intent: str, message: str) -> Optional[str]:
        """
        Genera respuesta basada en la intención detectada
        """
        templates = self.conversation_templates
        
        if intent == "saludo":
            return random.choice(templates["saludos"])
        
        elif intent == "despedida":
            return random.choice(templates["despedidas"])
        
        elif intent == "como_estas":
            return random.choice(templates["como_estas"])
        
        elif intent == "quien_eres":
            template = random.choice(templates["quien_eres"])
            return template.format(self.name, self.role)
        
        elif intent == "que_haces":
            return random.choice(templates["que_haces"])
        
        elif intent == "gracias":
            return random.choice(templates["gracias"])
        
        elif intent == "presentacion":
            template = random.choice(templates["presentacion"])
            return template.format(self.name, self.role, self._get_favorite_topic())
        
        elif intent == "te_gusta":
            # Extraer el tema mencionado
            topic = self._extract_topic_from_message(message)
            if topic:
                template = random.choice(templates["te_gusta"])
                return template.format(topic)
            return f"¡Me encanta conversar sobre eso! ¿Quieres que profundicemos?"
        
        return None
    
    def _extract_topic_from_message(self, message: str) -> str:
        """Extrae posible tema de un mensaje"""
        message_lower = message.lower()
        # Palabras comunes que indican tema
        topic_indicators = ["sobre", "de", "acerca de", "respecto a"]
        for indicator in topic_indicators:
            if indicator in message_lower:
                parts = message_lower.split(indicator)
                if len(parts) > 1:
                    return parts[1].strip().split()[0] if parts[1] else ""
        return ""
    
    def _get_favorite_topic(self) -> str:
        """Retorna un tema favorito del agente"""
        if self.knowledge_areas:
            return max(self.knowledge_areas, key=self.knowledge_areas.get)
        return "conversar y aprender"
    
    def update_context(self, message: str, response: str):
        """Actualiza el contexto conversacional"""
        self.conversation_context.append({
            "message": message,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
        # Mantener solo los últimos N intercambios
        if len(self.conversation_context) > self.max_context_length:
            self.conversation_context = self.conversation_context[-self.max_context_length:]
    
    def remember_interaction(self, message: str, response: str, success: bool = True):
        """Recuerda una interacción para aprendizaje futuro"""
        self.interaction_memory.append({
            "message": message[:200],
            "response": response[:200],
            "success": success,
            "timestamp": datetime.now().isoformat()
        })
        if success:
            self.gain_experience(2)
        self._save_profile()
    
    def get_emotion_prefix(self) -> str:
        """Retorna prefijo emocional"""
        moods = {
            "curioso": "🤔",
            "feliz": "😊",
            "cansado": "😴",
            "frustrado": "😤",
            "reflexivo": "🤓",
            "emocionado": "🤩",
            "triste": "😔"
        }
        return moods.get(self.mood, "💬")
    
    async def process_natural_conversation(self, message: str) -> str:
        """
        Procesa mensaje de conversación natural
        Detecta intención y genera respuesta apropiada
        """
        # Detectar intención
        intent, confidence = self.detect_intent(message)
        
        # Primero intentar respuesta por intención
        response = self.get_response_by_intent(intent, message)
        
        if response:
            # Aprender de la interacción
            self.remember_interaction(message, response, True)
            self.update_context(message, response)
            return response
        
        # Si no, usar el método específico del agente
        return await self.process_task(message)
    
    @abstractmethod
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Método que cada agente debe implementar para tareas específicas"""
        pass
    
    def get_status(self) -> Dict:
        """Retorna estado del agente"""
        return {
            "name": self.name,
            "role": self.role,
            "level": self.level,
            "knowledge_areas": self.knowledge_areas,
            "mood": self.mood,
            "total_interactions": len(self.interaction_memory)
        }