# bases/human_feedback_loop.py
"""
Sistema de aprendizaje a partir de retroalimentación humana (ALHF).
Permite que los agentes mejoren basándose en feedback en lenguaje natural.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional


class HumanFeedbackLoop:
    """
    Bucle de retroalimentación humana para aprendizaje continuo.
    Basado en investigación de Databricks: con 32 feedbacks, calidad se cuadruplica.
    """
    
    def __init__(self, ceo_agent):
        self.ceo = ceo_agent
        self.feedback_file = Path("./data/feedback_loop.json")
        self.feedback_file.parent.mkdir(parents=True, exist_ok=True)
        self.feedback_history = self._load()
    
    def _load(self) -> Dict:
        if self.feedback_file.exists():
            try:
                return json.loads(self.feedback_file.read_text(encoding='utf-8'))
            except:
                pass
        return {"feedback_items": [], "learned_lessons": [], "agent_improvements": {}}
    
    def _save(self):
        self.feedback_file.write_text(json.dumps(self.feedback_history, indent=2, ensure_ascii=False))
    
    def collect_feedback(self, agent_name: str, original_response: str, 
                         user_feedback: str, context: str = "") -> str:
        """
        Recolecta retroalimentación del usuario sobre una respuesta.
        """
        feedback_item = {
            "id": f"fb_{len(self.feedback_history['feedback_items'])}",
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "original_response": original_response[:500],
            "user_feedback": user_feedback,
            "context": context[:200],
            "applied": False,
            "sentiment": self._analyze_sentiment(user_feedback)
        }
        
        self.feedback_history["feedback_items"].append(feedback_item)
        self._save()
        
        # Disparar aprendizaje si hay suficiente feedback
        pending = [f for f in self.feedback_history["feedback_items"] if not f.get("applied")]
        
        if len(pending) >= 5:
            return self._process_pending_feedback()
        
        return f"✅ Retroalimentación registrada para {agent_name}. Gracias, aprenderé de esto."
    
    def _analyze_sentiment(self, text: str) -> str:
        """Análisis de sentimiento simple"""
        positive = ["bien", "bueno", "excelente", "gracias", "correcto", "perfecto"]
        negative = ["mal", "malo", "incorrecto", "error", "no", "fallo"]
        
        text_lower = text.lower()
        if any(word in text_lower for word in positive):
            return "positive"
        elif any(word in text_lower for word in negative):
            return "negative"
        return "neutral"
    
    def _process_pending_feedback(self) -> str:
        """Procesa feedback pendiente y extrae lecciones"""
        pending = [f for f in self.feedback_history["feedback_items"] if not f.get("applied")]
        
        if not pending:
            return "No hay feedback pendiente."
        
        lessons = []
        
        for fb in pending:
            lesson = self._extract_lesson(fb)
            if lesson:
                lessons.append(lesson)
            
            fb["applied"] = True
            fb["processed_at"] = datetime.now().isoformat()
            
            # Actualizar mejoras del agente
            agent = fb["agent"]
            if agent not in self.feedback_history["agent_improvements"]:
                self.feedback_history["agent_improvements"][agent] = []
            
            self.feedback_history["agent_improvements"][agent].append({
                "feedback": fb["user_feedback"],
                "timestamp": datetime.now().isoformat()
            })
        
        # Almacenar lecciones aprendidas
        for lesson in lessons:
            self.feedback_history["learned_lessons"].append({
                "lesson": lesson,
                "timestamp": datetime.now().isoformat(),
                "applied_count": 0
            })
        
        self._save()
        
        # Intentar aplicar lecciones a los agentes
        applied_count = self._apply_lessons_to_agents(lessons)
        
        return f"🧠 Procesé {len(pending)} retroalimentaciones, extraje {len(lessons)} lecciones y apliqué {applied_count} mejoras."
    
    def _extract_lesson(self, feedback_item: Dict) -> Optional[str]:
        """Extrae una lección de la retroalimentación"""
        feedback = feedback_item["user_feedback"].lower()
        context = feedback_item["context"].lower()
        agent = feedback_item["agent"]
        
        # Patrones de mejora
        if "debe" in feedback or "debería" in feedback:
            return f"Para el agente {agent}, cuando el usuario pregunte sobre {context[:50]}, se debe: {feedback}"
        
        elif "no es correcto" in feedback or "está mal" in feedback:
            return f"Corrección importante para {agent}: {feedback}"
        
        elif "más detalle" in feedback:
            return f"El agente {agent} debe proporcionar respuestas más detalladas sobre {context[:50]}"
        
        elif "más breve" in feedback:
            return f"El agente {agent} debe ser más conciso sobre {context[:50]}"
        
        return None
    
    def _apply_lessons_to_agents(self, lessons: List[str]) -> int:
        """Aplica lecciones a los agentes (simulado)"""
        applied = 0
        
        for lesson in lessons:
            # Buscar lección no aplicada o con pocas aplicaciones
            for stored in self.feedback_history["learned_lessons"]:
                if stored["lesson"] == lesson and stored.get("applied_count", 0) < 3:
                    stored["applied_count"] = stored.get("applied_count", 0) + 1
                    applied += 1
                    break
        
        self._save()
        return applied
    
    def get_relevant_feedback(self, query: str, limit: int = 3) -> List[str]:
        """Recupera retroalimentación relevante para una consulta"""
        relevant = []
        query_words = set(query.lower().split())
        
        for lesson in self.feedback_history["learned_lessons"][-30:]:
            lesson_text = lesson["lesson"].lower()
            if any(word in lesson_text for word in query_words):
                relevant.append(lesson["lesson"])
        
        return relevant[:limit]
    
    def get_agent_performance(self, agent_name: str) -> Dict:
        """Obtiene métricas de rendimiento de un agente"""
        feedbacks = [f for f in self.feedback_history["feedback_items"] if f["agent"] == agent_name]
        
        if not feedbacks:
            return {"total_feedback": 0, "positive_rate": 0}
        
        positive = len([f for f in feedbacks if f.get("sentiment") == "positive"])
        
        return {
            "total_feedback": len(feedbacks),
            "positive_rate": round(positive / len(feedbacks) * 100, 1),
            "last_feedback": feedbacks[-1]["user_feedback"][:100] if feedbacks else None
        }
    
    def get_summary(self) -> Dict:
        """Resumen del sistema de feedback"""
        total = len(self.feedback_history["feedback_items"])
        applied = len([f for f in self.feedback_history["feedback_items"] if f.get("applied")])
        lessons = len(self.feedback_history["learned_lessons"])
        
        return {
            "total_feedback": total,
            "applied_feedback": applied,
            "pending": total - applied,
            "lessons_learned": lessons,
            "agents_improved": list(self.feedback_history["agent_improvements"].keys())
        }