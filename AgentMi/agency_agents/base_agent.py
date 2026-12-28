# AgentTrabajadores/base_agent.py
"""
Clase base para todos los agentes del sistema.
Incluye sistema de personalidad, crecimiento (niveles), memoria adaptativa,
reflexión multi-nivel y capacidad de aprendizaje continuo.
"""

import json
import random
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


class BaseAgent(ABC):
    """
    Clase base para todos los agentes con:
    - Personalidad única
    - Sistema de niveles (como RPG)
    - Memoria adaptativa
    - Capacidad de reflexión sobre errores
    - Aprendizaje continuo
    """
    
    def __init__(self, name: str, role: str, personality: Dict = None):
        self.name = name
        self.role = role
        self.personality = personality or self._get_default_personality()
        
        # ---- Sistema de crecimiento (RPG) ----
        self.level = 1
        self.experience = 0
        self.experience_needed = 100
        self.knowledge_areas: Dict[str, int] = {}  # tema -> nivel (0-100)
        self.doubts: List[str] = []                 # temas que no domina
        self.learning_requests: List[Dict] = []     # solicitudes de aprendizaje
        
        # ---- Estado emocional ----
        self.mood = "curioso"  # feliz, curioso, frustrado, reflexivo, emocionado
        self.favorite_topics: List[str] = []
        self.conversation_history: List[Dict] = []
        
        # ---- Palabras clave para enrutamiento ----
        self.keywords: List[str] = []
        
        # ---- Persistencia ----
        self.profile_file = Path(f"./data/agents/{self._safe_filename(name)}_profile.json")
        self.profile_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_profile()
    
    def _safe_filename(self, name: str) -> str:
        """Convierte nombre a filename seguro"""
        return name.lower().replace(" ", "_").replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    
    def _get_default_personality(self) -> Dict:
        """Personalidad por defecto"""
        return {
            "rasgos": ["profesional", "analítico"],
            "gustos": ["aprender", "resolver problemas"],
            "frustraciones": ["información incompleta"],
            "frase_celebre": "Siempre se puede aprender algo nuevo"
        }
    
    def _load_profile(self):
        """Carga el perfil guardado"""
        if self.profile_file.exists():
            try:
                data = json.loads(self.profile_file.read_text(encoding='utf-8'))
                self.level = data.get("level", 1)
                self.experience = data.get("experience", 0)
                self.knowledge_areas = data.get("knowledge_areas", {})
                self.doubts = data.get("doubts", [])
                self.favorite_topics = data.get("favorite_topics", [])
                self.mood = data.get("mood", "curioso")
            except:
                pass
    
    def _save_profile(self):
        """Guarda el progreso del agente"""
        data = {
            "level": self.level,
            "experience": self.experience,
            "knowledge_areas": self.knowledge_areas,
            "doubts": self.doubts,
            "favorite_topics": self.favorite_topics,
            "mood": self.mood,
            "last_update": datetime.now().isoformat()
        }
        self.profile_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def gain_experience(self, amount: int) -> str:
        """Gana experiencia y puede subir de nivel"""
        self.experience += amount
        result = ""
        
        if self.experience >= self.experience_needed:
            result = self.level_up()
        
        self._save_profile()
        return result
    
    def level_up(self) -> str:
        """Sube de nivel y mejora capacidades"""
        self.level += 1
        self.experience -= self.experience_needed
        self.experience_needed = int(self.experience_needed * 1.2)
        
        # Mejorar áreas de conocimiento existentes
        for area in self.knowledge_areas:
            self.knowledge_areas[area] = min(100, self.knowledge_areas[area] + 5)
        
        return f"🎉 ¡{self.name} ha subido al nivel {self.level}! Ahora sabe más sobre {', '.join(list(self.knowledge_areas.keys())[:2]) if self.knowledge_areas else 'todo'}."
    
    def learn_topic(self, topic: str, gain: int = 10) -> str:
        """Aprende sobre un tema específico"""
        current = self.knowledge_areas.get(topic, 0)
        new_level = min(100, current + gain)
        self.knowledge_areas[topic] = new_level
        
        # Si es primera vez que aprende este tema
        if topic not in self.knowledge_areas:
            self.favorite_topics.append(topic)
        
        # Eliminar duda si ahora lo domina
        if new_level > 60 and topic in self.doubts:
            self.doubts.remove(topic)
        
        self.gain_experience(gain)
        
        return f"📚 {self.name} aprendió sobre '{topic}'. Nivel actual: {new_level}/100"
    
    def has_doubt(self, topic: str) -> bool:
        """Verifica si tiene dudas sobre un tema"""
        knowledge = self.knowledge_areas.get(topic, 0)
        return knowledge < 40 and topic not in self.doubts
    
    def add_doubt(self, topic: str) -> str:
        """Agrega una duda para aprender después"""
        if topic not in self.doubts:
            self.doubts.append(topic)
            return f"🤔 {self.name} se pregunta: ¿cómo funciona realmente '{topic}'?"
        return ""
    
    def request_learning(self, topic: str, priority: int = 1) -> str:
        """Solicita aprender sobre un tema"""
        request = {
            "topic": topic,
            "agent": self.name,
            "priority": priority,
            "timestamp": datetime.now().isoformat()
        }
        self.learning_requests.append(request)
        return f"📖 {self.name} quiere aprender sobre '{topic}'. ¿Pueden ayudarle?"
    
    def get_emotion_prefix(self) -> str:
        """Retorna un prefijo emocional según su estado de ánimo"""
        moods = {
            "curioso": "🤔",
            "feliz": "😊",
            "frustrado": "😤",
            "reflexivo": "🤓",
            "emocionado": "🤩"
        }
        return moods.get(self.mood, "💬")
    
    def update_mood(self, success: bool, topic: str = None):
        """Actualiza el estado de ánimo según éxito de aprendizaje"""
        if success:
            self.mood = random.choice(["feliz", "curioso", "emocionado"])
        else:
            self.mood = random.choice(["frustrado", "reflexivo"])
        self._save_profile()
    
    def learn(self, observation: str):
        """Registra experiencia para aprendizaje futuro"""
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "observation": observation
        })
        # Mantener solo últimas 100
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]
    
    @abstractmethod
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Método principal que cada agente debe implementar"""
        pass
    
    def get_status(self) -> Dict:
        """Retorna estado actual del agente"""
        return {
            "name": self.name,
            "role": self.role,
            "level": self.level,
            "experience": self.experience,
            "knowledge_areas": self.knowledge_areas,
            "doubts": self.doubts,
            "mood": self.mood,
            "favorite_topics": self.favorite_topics[:5]
        }