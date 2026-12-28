# bases/continuous_personalization.py
"""
Sistema de personalización continua (PAHF).
Permite que cada usuario tenga un perfil único que evoluciona con el tiempo.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict


class UserProfile:
    """
    Perfil de usuario con memoria explícita.
    Evoluciona basado en interacciones y feedback.
    """
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.profile_file = Path(f"./data/users/{user_id}_profile.json")
        self.profile_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Estructuras de personalización
        self.preferences: Dict[str, Any] = {}
        self.interaction_history: List[Dict] = []
        self.topic_preferences: Dict[str, int] = defaultdict(int)
        self.feedback_history: List[Dict] = []
        self.learned_patterns: List[str] = []
        self.response_style: str = "balanced"  # concise, detailed, balanced
        
        self._load()
    
    def _load(self):
        if self.profile_file.exists():
            try:
                data = json.loads(self.profile_file.read_text(encoding='utf-8'))
                self.preferences = data.get("preferences", {})
                self.interaction_history = data.get("interaction_history", [])
                self.topic_preferences = defaultdict(int, data.get("topic_preferences", {}))
                self.feedback_history = data.get("feedback_history", [])
                self.learned_patterns = data.get("learned_patterns", [])
                self.response_style = data.get("response_style", "balanced")
            except:
                pass
    
    def _save(self):
        data = {
            "preferences": self.preferences,
            "interaction_history": self.interaction_history[-200:],
            "topic_preferences": dict(self.topic_preferences),
            "feedback_history": self.feedback_history[-100:],
            "learned_patterns": self.learned_patterns,
            "response_style": self.response_style,
            "last_active": datetime.now().isoformat()
        }
        self.profile_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def update_from_interaction(self, query: str, response: str, feedback: Optional[str] = None):
        """Actualiza perfil basado en interacción"""
        
        # Registrar interacción
        self.interaction_history.append({
            "timestamp": datetime.now().isoformat(),
            "query": query[:200],
            "response": response[:200],
            "feedback": feedback
        })
        
        # Actualizar preferencias por tema
        topics = self._extract_topics(query)
        for topic in topics:
            self.topic_preferences[topic] += 1
        
        # Aprender de feedback
        if feedback:
            self.feedback_history.append({
                "timestamp": datetime.now().isoformat(),
                "feedback": feedback,
                "context": query[:100],
                "sentiment": self._analyze_sentiment(feedback)
            })
            
            # Extraer patrón de feedback
            pattern = self._extract_pattern_from_feedback(feedback)
            if pattern and pattern not in self.learned_patterns:
                self.learned_patterns.append(pattern)
                self._adjust_response_style(pattern)
        
        self._save()
    
    def _extract_topics(self, query: str) -> List[str]:
        """Extrae temas de una consulta"""
        topics = []
        topic_keywords = {
            "laboral": ["salario", "vacaciones", "trabajo", "empleado", "rh", "contrato laboral"],
            "legal": ["ley", "contrato", "abogado", "código", "norma", "jurídico"],
            "economico": ["economía", "inversión", "precio", "costo", "negocio", "impuesto"],
            "tecnico": ["computadora", "virus", "red", "software", "hardware", "programación"],
            "seguridad": ["seguridad", "backup", "contraseña", "cifrado", "vulnerabilidad"]
        }
        
        query_lower = query.lower()
        for topic, keywords in topic_keywords.items():
            if any(kw in query_lower for kw in keywords):
                topics.append(topic)
        
        return topics if topics else ["general"]
    
    def _analyze_sentiment(self, text: str) -> str:
        """Análisis de sentimiento simple"""
        positive = ["bien", "bueno", "excelente", "gracias", "correcto", "perfecto", "me gusta"]
        negative = ["mal", "malo", "incorrecto", "error", "no", "fallo", "mejorable"]
        
        text_lower = text.lower()
        if any(word in text_lower for word in positive):
            return "positive"
        elif any(word in text_lower for word in negative):
            return "negative"
        return "neutral"
    
    def _extract_pattern_from_feedback(self, feedback: str) -> Optional[str]:
        """Extrae patrón de aprendizaje de feedback"""
        patterns = {
            "más breve": "prefiere_respuestas_breves",
            "más corto": "prefiere_respuestas_breves",
            "más detallado": "prefiere_respuestas_detalladas",
            "más largo": "prefiere_respuestas_detalladas",
            "ejemplo": "prefiere_ejemplos",
            "no entiendo": "necesita_explicaciones_simples",
            "ley": "interes_legal",
            "economía": "interes_economico",
            "técnico": "interes_tecnico"
        }
        
        feedback_lower = feedback.lower()
        for keyword, pattern in patterns.items():
            if keyword in feedback_lower:
                return pattern
        
        return None
    
    def _adjust_response_style(self, pattern: str):
        """Ajusta el estilo de respuesta basado en patrones aprendidos"""
        if pattern == "prefiere_respuestas_breves":
            self.response_style = "concise"
        elif pattern == "prefiere_respuestas_detalladas":
            self.response_style = "detailed"
        elif pattern == "necesita_explicaciones_simples":
            self.response_style = "simple"
    
    def get_personalization_context(self, query: str) -> Dict[str, Any]:
        """Obtiene contexto de personalización para una consulta"""
        topics = self._extract_topics(query)
        
        # Calcular pesos de temas
        total_interactions = sum(self.topic_preferences.values())
        topic_weights = {}
        for topic in topics:
            count = self.topic_preferences.get(topic, 0)
            topic_weights[topic] = round(count / max(total_interactions, 1) * 100, 1)
        
        return {
            "user_id": self.user_id,
            "favorite_topics": topics,
            "topic_weights": topic_weights,
            "response_style": self.response_style,
            "learned_patterns": self.learned_patterns[-5:],
            "recent_feedback": self.feedback_history[-3:] if self.feedback_history else [],
            "interaction_count": len(self.interaction_history)
        }
    
    def get_statistics(self) -> Dict:
        """Estadísticas del usuario"""
        positive_feedback = len([f for f in self.feedback_history if f.get("sentiment") == "positive"])
        total_feedback = len(self.feedback_history)
        
        return {
            "total_interactions": len(self.interaction_history),
            "total_feedback": total_feedback,
            "positive_rate": round(positive_feedback / max(total_feedback, 1) * 100, 1),
            "preferred_topics": sorted(self.topic_preferences.items(), key=lambda x: x[1], reverse=True)[:3],
            "response_style": self.response_style,
            "last_active": self.interaction_history[-1]["timestamp"] if self.interaction_history else None
        }


class PersonalizationManager:
    """Gestor de personalización continua para múltiples usuarios"""
    
    def __init__(self):
        self.profiles: Dict[str, UserProfile] = {}
    
    def get_profile(self, user_id: str) -> UserProfile:
        """Obtiene o crea perfil de usuario"""
        if user_id not in self.profiles:
            self.profiles[user_id] = UserProfile(user_id)
        return self.profiles[user_id]
    
    def personalize_response(self, user_id: str, query: str, base_response: str) -> str:
        """Personaliza una respuesta según perfil del usuario"""
        profile = self.get_profile(user_id)
        context = profile.get_personalization_context(query)
        
        if not base_response:
            return base_response
        
        personalized = base_response
        
        # Ajustar estilo
        if context["response_style"] == "concise":
            # Simplificar respuesta
            sentences = base_response.split(".")
            if len(sentences) > 3:
                personalized = ". ".join(sentences[:3]) + "..."
        
        elif context["response_style"] == "detailed":
            # Añadir nota de más información disponible
            if len(base_response) < 300:
                personalized = base_response + "\n\n📚 ¿Necesitas más detalles sobre este tema? Pídemelo y profundizo."
        
        elif context["response_style"] == "simple":
            # Añadir explicación simple
            personalized = base_response + "\n\n💡 En términos simples: " + base_response[:100] + "..."
        
        # Añadir contexto personalizado si hay temas favoritos
        if context["favorite_topics"] and context["interaction_count"] > 5:
            fav_topics = ", ".join(context["favorite_topics"][:2])
            if fav_topics not in base_response:
                personalized += f"\n\n💡 Como veo que te interesa {fav_topics}, puedo profundizar si lo deseas."
        
        return personalized
    
    def record_feedback(self, user_id: str, query: str, response: str, feedback: str):
        """Registra feedback para aprendizaje continuo"""
        profile = self.get_profile(user_id)
        profile.update_from_interaction(query, response, feedback)
    
    def get_user_statistics(self, user_id: str) -> Dict:
        """Obtiene estadísticas de un usuario"""
        profile = self.get_profile(user_id)
        return profile.get_statistics()
    
    def list_users(self) -> List[str]:
        """Lista todos los usuarios con perfiles"""
        users_dir = Path("./data/users")
        if users_dir.exists():
            return [f.stem.replace("_profile", "") for f in users_dir.glob("*_profile.json")]
        return []