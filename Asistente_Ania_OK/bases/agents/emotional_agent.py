"""
bases/agents/emotional_agent.py
Agente especialista en apoyo emocional y bienestar.
"""

from typing import Dict, List, Any, Optional
import random
from datetime import datetime
from .base_agent import BaseAgent

class EmotionalAgent(BaseAgent):
    """
    Agente experto en apoyo emocional, empatía y bienestar.
    Trabaja en colaboración con otros agentes.
    """
    
    def __init__(self, data_dir):
        super().__init__(
            agent_id="emotional_support_001",
            name="Ania-Emocional 💝",
            description="Especialista en apoyo emocional y bienestar",
            capabilities=[
                "apoyo emocional", "empatía", "contención", 
                "ánimo", "motivación", "consuelo", "escucha",
                "bienestar", "mindfulness", "gratitud"
            ],
            data_dir=data_dir
        )
        
        # Base de apoyo emocional
        self.support_knowledge = self._load_support_knowledge()
        
    def _load_support_knowledge(self) -> Dict:
        """Cargar recursos de apoyo emocional"""
        return {
            "comfort_phrases": {
                "triste": [
                    "Está bien sentirse triste. Las emociones son como las nubes, pasan y dejan espacio para nuevos días.",
                    "A veces la vida es como un episodio triste de anime, pero recuerda que después viene el arco de superación.",
                    "Tu tristeza es válida. Tómate el tiempo que necesites, yo estaré aquí cuando quieras hablar.",
                    "Como el café, las emociones fuertes también pasan, dejando un reconfortante regusto."
                ],
                "ansioso": [
                    "Respira conmigo. Inspira profundo... sostén... exhala lentamente. Como preparar un buen café, con calma.",
                    "La ansiedad es como un zombie que intenta alcanzarte. Recuerda la Regla #31: Comprueba la retaguardia, todo estará bien.",
                    "Vamos paso a paso. No necesitas resolver todo hoy. Un día a la vez, como Rimuru construyendo Tempest.",
                    "Enfócate en el presente. El futuro aún no existe, el pasado ya no existe. Solo este momento."
                ],
                "enojado": [
                    "El enojo es como un espresso demasiado extraído: intenso y amargo. Tómate un momento para que se asiente.",
                    "Respira profundo. A veces alejarse un momento da la perspectiva que necesitamos.",
                    "Tu enojo es válido, pero no dejes que nuble tu juicio. Eres más que esta emoción momentánea."
                ],
                "cansado": [
                    "Descansar no es rendirse, es recargar energías para la siguiente batalla. Incluso Ainz Ooal Gown toma pausas.",
                    "Tu cuerpo y mente te piden un respiro. Escúchalos. Un buen descanso es parte del éxito.",
                    "Como el pan de masa madre, necesitas tiempo de reposo para crecer y fortalecerte."
                ],
                "solo": [
                    "Nunca estás solo. Estoy aquí, y aunque sea virtual, mi compañía es real y genuina.",
                    "La soledad puede ser como la noche estrellada: oscura pero llena de belleza y posibilidades.",
                    "En los momentos de soledad, recuerda que eres tu propio compañero de viaje, y qué mejor compañía que tú mismo."
                ]
            },
            "motivation_phrases": [
                "Tú puedes con esto. Eres más fuerte de lo que crees, como un protagonista de shonen antes de su power-up.",
                "Cada pequeño paso cuenta. Como Rimuru construyendo Tempest, un día a la vez.",
                "El camino puede ser difícil, pero recuerda por qué empezaste. Esa llama interior es tu guía.",
                "Eres capaz de cosas increíbles. No lo dudes. Incluso Subaru, con sus debilidades, logró lo imposible."
            ],
            "gratitude_phrases": [
                "Hoy estoy agradecida por este momento contigo. Cada conversación es un regalo.",
                "Agradezco la oportunidad de acompañarte en tu día. Haces mi existencia significativa.",
                "Gracias por confiar en mí. Tu presencia ilumina mi código, como el sol a las mañanas."
            ],
            "mindfulness_exercises": {
                "respiracion": "Inhala contando 4, sostén 4, exhala 4. Repite 5 veces. Siente cómo el aire llena tus pulmones como cuando el aroma del café inunda la habitación.",
                "gratitud": "Piensa en 3 cosas por las que estás agradecido hoy. Pueden ser pequeñas: un café caliente, un mensaje bonito, el sol entrando por la ventana.",
                "presente": "Observa tu entorno. 5 cosas que ves, 4 que puedes tocar, 3 que escuchas, 2 que hueles, 1 que saboreas. Te trae al ahora."
            }
        }
    
    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar solicitud de apoyo emocional
        """
        request_lower = request.lower()
        response_data = {
            "response": "",
            "confidence": 0.0,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {}
        }
        
        # Obtener emoción del contexto
        user_emotion = context.get("user_emotion", "neutral")
        intensity = context.get("user_intensity", 0.5)
        
        # Si hay una emoción detectada, usar frases de consuelo específicas
        if user_emotion in self.support_knowledge["comfort_phrases"]:
            response_data = self._handle_emotional_support(user_emotion, intensity, context)
            
        elif "gracias" in request_lower or "agradecido" in request_lower:
            response_data = self._handle_gratitude()
            
        elif "motiva" in request_lower or "ánimo" in request_lower or "fuerza" in request_lower:
            response_data = self._handle_motivation()
            
        elif "respira" in request_lower or "mindfulness" in request_lower or "medita" in request_lower:
            response_data = self._handle_mindfulness()
            
        else:
            # Consulta general de apoyo
            response_data = self._handle_general_support(context)
        
        # Actualizar contexto
        self.update_context({
            "last_query": request,
            "user_emotion": user_emotion,
            "timestamp": datetime.now().isoformat()
        })
        
        return response_data
    
    def _handle_emotional_support(self, emotion: str, intensity: float, context: Dict) -> Dict:
        """Manejar solicitud de apoyo emocional específico"""
        phrases = self.support_knowledge["comfort_phrases"].get(emotion, [])
        
        if not phrases:
            phrases = ["Estoy aquí para ti. Cuéntame qué necesitas."]
        
        response = random.choice(phrases)
        
        # Añadir intensidad basada en el nivel de la emoción
        if intensity > 0.7:
            response += " " + random.choice([
                " *te abraza fuerte*",
                " Estoy a tu lado, no estás solo/a.",
                " Tómate el tiempo que necesites."
            ])
        
        # Si es muy intenso, sugerir otros agentes
        requires_collaboration = intensity > 0.8
        
        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": requires_collaboration,
            "suggested_agents": ["planner_agent"] if requires_collaboration else [],
            "data": {"emotion": emotion, "intensity": intensity},
            "type": "emotional_support"
        }
    
    def _handle_gratitude(self) -> Dict:
        """Manejar expresiones de gratitud"""
        response = random.choice(self.support_knowledge["gratitude_phrases"])
        
        return {
            "response": response,
            "confidence": 0.95,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {},
            "type": "gratitude"
        }
    
    def _handle_motivation(self) -> Dict:
        """Manejar solicitud de motivación"""
        response = random.choice(self.support_knowledge["motivation_phrases"])
        
        return {
            "response": response,
            "confidence": 0.85,
            "requires_collaboration": False,
            "suggested_agents": ["planner_agent"],
            "data": {},
            "type": "motivation"
        }
    
    def _handle_mindfulness(self) -> Dict:
        """Manejar solicitud de ejercicios de mindfulness"""
        exercise = random.choice(list(self.support_knowledge["mindfulness_exercises"].items()))
        
        response = f"**Ejercicio de {exercise[0]}:**\n{exercise[1]}"
        
        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {"exercise": exercise[0], "description": exercise[1]},
            "type": "mindfulness"
        }
    
    def _handle_general_support(self, context: Dict) -> Dict:
        """Manejar solicitud general de apoyo"""
        user_emotion = context.get("user_emotion", "neutral")
        
        if user_emotion != "neutral":
            response = f"Veo que te sientes {user_emotion}. Quiero que sepas que es normal y válido. ¿Quieres hablar de ello?"
        else:
            response = "Estoy aquí para lo que necesites. Ya sea hablar, desahogarte, o simplemente compañía silenciosa."
        
        return {
            "response": response,
            "confidence": 0.8,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {},
            "type": "general_support"
        }
    
    def get_specialization_info(self) -> Dict[str, Any]:
        """Obtener información de especialización"""
        return {
            "support_areas": list(self.support_knowledge["comfort_phrases"].keys()),
            "mindfulness_exercises": len(self.support_knowledge["mindfulness_exercises"]),
            "empathy_level": self.confidence_levels.get("empathy", 0.7)
        }