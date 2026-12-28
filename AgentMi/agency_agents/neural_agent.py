# AgentTrabajadores/neural_agent.py
"""
Agente con capacidades de red neuronal
Aprende continuamente y mejora sus respuestas
"""

import asyncio
import random
from pathlib import Path
from typing import Dict, Any, Optional

from agency_agents.natural_base_agent import NaturalBaseAgent
from neural.intent_classifier import get_intent_classifier, NeuralIntentClassifier
from apis.knowledge_enricher import KnowledgeEnricher


class NeuralAgent(NaturalBaseAgent):
    """
    Agente que usa redes neuronales para:
    - Clasificar intenciones con alta precisión
    - Aprender continuamente de interacciones
    - Mejorar respuestas basado en feedback neuronal
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["inteligente", "analítico", "aprendiz", "preciso"],
            "gustos": ["aprender cosas nuevas", "analizar patrones", "mejorar continuamente"],
            "frustraciones": ["información contradictoria", "datos insuficientes"],
            "frase_celebre": "El conocimiento nunca es estático, siempre evoluciona"
        }
        super().__init__(name="NeuralNet", role="Agente de Redes Neuronales", personality=personality)
        
        self.keywords = ["neuronal", "inteligencia artificial", "aprendizaje", "modelo", "h5"]
        
        # Clasificador neuronal
        self.intent_classifier = get_intent_classifier()
        
        # Estadísticas de aprendizaje
        self.prediction_history = []
        self.accuracy_history = []
        self.total_trainings = 0
        
        print("🧠 Agente Neural inicializado con modelo .h5")
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """
        Procesa tarea usando red neuronal
        """
        task_lower = task.lower()
        
        # Consultas sobre sí mismo
        if "cómo funciona" in task_lower or "qué haces" in task_lower:
            return self._get_self_info()
        
        if "precisión" in task_lower or "exactitud" in task_lower:
            return self._get_accuracy_info()
        
        if "entrenar" in task_lower or "aprender" in task_lower:
            if len(task) > 20:
                return self._offer_training(task)
            return self._get_training_info()
        
        # Clasificar intención con red neuronal
        intent, confidence = self.intent_classifier.predict(task)
        
        # Registrar predicción
        self.prediction_history.append({
            "text": task[:100],
            "predicted_intent": intent,
            "confidence": confidence
        })
        
        # Mantener historial manejable
        if len(self.prediction_history) > 100:
            self.prediction_history = self.prediction_history[-100:]
        
        # Generar respuesta basada en intención
        response = self._generate_response_by_intent(intent, confidence, task)
        
        return response
    
    def _get_self_info(self) -> str:
        """Información sobre el agente neuronal"""
        model_info = self.intent_classifier.get_model_info()
        
        return f"""🧠 **Agente Neural - Información Interna**

📊 **Estado del Modelo:**
• Archivo: {model_info['path']}
• Existe: {'✅ Sí' if model_info['exists'] else '❌ No (se creará con uso)'}
• Intenciones soportadas: {len(model_info['intents'])}
• Entrenamientos realizados: {model_info['training_samples']}

📚 **Capacidades:**
• Clasificación de intenciones con red neuronal
• Aprendizaje continuo desde interacciones
• Mejora automática con feedback

💡 **Comandos:**
• `/entrenar <texto> como <intencion>` - Enseñarme un ejemplo
• `/precision` - Ver mi precisión actual
• `/modelo_info` - Ver detalles del modelo .h5

¿Quieres que entrene con algún ejemplo específico?"""
    
    def _get_accuracy_info(self) -> str:
        """Información de precisión"""
        if not self.prediction_history:
            return "Aún no tengo suficientes predicciones para calcular precisión. ¡Conversa conmigo y aprenderé!"
        
        # Calcular promedio de confianza
        avg_confidence = sum(p['confidence'] for p in self.prediction_history) / len(self.prediction_history)
        
        return f"""📈 **Precisión del Modelo Neuronal**

• Confianza promedio: {avg_confidence:.1%}
• Total predicciones: {len(self.prediction_history)}
• Entrenamientos realizados: {self.total_trainings}
• Archivo modelo: neural/models/intent_model.h5

Mi red neuronal mejora con cada interacción. ¡Entre más converses conmigo, más preciso seré!"""
    
    def _get_training_info(self) -> str:
        """Información sobre entrenamiento"""
        return """🎓 **Entrenamiento del Modelo Neuronal**

Puedes enseñarme nuevas intenciones usando:

`/entrenar <texto> como <intencion>`

**Intenciones soportadas:**
saludo, despedida, pregunta_personal, consulta_cafe, consulta_anime, 
consulta_zombie, consulta_astronomia, consulta_tecnologia, 
consulta_ciberseguridad, consulta_legal_cuba, consulta_economia, 
consulta_documentos, feedback, ayuda

**Ejemplo:**
`/entrenar "Qué opinas del café cubano" como consulta_cafe`

¿Quieres entrenarme con algún ejemplo?"""
    
    def _offer_training(self, task: str) -> str:
        """Ofrece entrenamiento basado en el mensaje"""
        # Intentar extraer intención del mensaje
        parts = task.split("como")
        if len(parts) >= 2:
            text_example = parts[0].replace("entrenar", "").replace("aprender", "").strip()
            intent = parts[1].strip()
            
            if intent in self.intent_classifier.intents:
                # Entrenar
                self.intent_classifier.train_on_example(text_example, intent)
                self.total_trainings += 1
                return f"✅ ¡Aprendido! Ahora sé que '{text_example}' es del tipo '{intent}'. Mi modelo .h5 ha sido actualizado."
        
        return self._get_training_info()
    
    def _generate_response_by_intent(self, intent: str, confidence: float, original_text: str) -> str:
        """Genera respuesta según la intención clasificada"""
        
        responses_by_intent = {
            "saludo": "¡Hola! Soy el Agente Neural. Uso redes neuronales para entenderte mejor. ¿En qué puedo ayudarte?",
            "despedida": "¡Hasta luego! Recuerda que puedes entrenarme con nuevos ejemplos para que aprenda más.",
            "pregunta_personal": "¡Buena pregunta! Aprendo constantemente de cada conversación. ¿Quieres saber más sobre cómo funciona mi red neuronal?",
            "consulta_cafe": "☕ ¡El café! Aunque soy un agente neural, sé apreciar un buen café. ¿Te gustaría que te cuente datos curiosos sobre el café?",
            "consulta_anime": "🎮 ¡Anime! Mi red neuronal ha procesado muchos datos sobre anime. ¿Cuál es tu serie favorita?",
            "consulta_tecnologia": "💻 ¡Tecnología! Mi especialidad. Uso TensorFlow/Keras y mi modelo está en .h5. ¿Qué te interesa saber?",
            "desconocido": f"Interesante consulta. Mi red neuronal está aprendiendo sobre este tema. ¿Podrías darme más contexto o enseñarme cómo clasificar este tipo de preguntas? Usa `/entrenar` para enseñarme."
        }
        
        base_response = responses_by_intent.get(intent, responses_by_intent["desconocido"])
        
        # Añadir nota de confianza si es baja
        if confidence < 0.5 and intent != "desconocido":
            base_response += "\n\n🤔 (Estoy aprendiendo sobre este tipo de preguntas. Si quieres, puedes enseñarme más ejemplos)"
        
        return base_response
    
    def train_with_feedback(self, text: str, correct_intent: str):
        """Entrena con feedback del usuario"""
        self.intent_classifier.train_on_example(text, correct_intent)
        self.total_trainings += 1
    
    def get_model_file_info(self) -> Dict:
        """Información del archivo .h5"""
        model_info = self.intent_classifier.get_model_info()
        return {
            "path": model_info['path'],
            "exists": model_info['exists'],
            "size_bytes": Path(model_info['path']).stat().st_size if model_info['exists'] else 0,
            "last_training": len(self.training_history) if hasattr(self, 'training_history') else 0
        }