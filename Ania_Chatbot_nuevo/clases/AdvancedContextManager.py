# ============================
# CLASE 9: AdvancedContextManager
# ============================
import datetime
from typing import Dict, List

class AdvancedContextManager:
    """Gestor de contexto conversacional avanzado"""
    
    def __init__(self, max_context_length=10):
        self.context_memory = []
        self.user_context = {}
        self.conversation_topics = {}
        self.max_context_length = max_context_length
        
    def add_interaction(self, user_input: str, bot_response: str, metadata: Dict = None):
        """Añade interacción al contexto"""
        interaction = {
            'user': user_input,
            'bot': bot_response,
            'timestamp': datetime.datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        self.context_memory.append(interaction)
        
        # Limitar tamaño
        if len(self.context_memory) > self.max_context_length:
            self.context_memory = self.context_memory[-self.max_context_length:]
    
    def get_recent_context(self, last_n: int = 3) -> List[Dict]:
        """Obtiene contexto reciente"""
        return self.context_memory[-last_n:] if self.context_memory else []
    
    def get_active_topics(self) -> List[str]:
        """Obtiene temas activos del contexto"""
        if not self.context_memory:
            return []
        
        # Analizar últimos mensajes para temas
        recent_text = " ".join([ctx['user'] + " " + ctx['bot'] for ctx in self.context_memory[-3:]])
        
        topics = []
        topic_keywords = {
            'tareas': ['tarea', 'pendiente', 'completar', 'lista', 'recordatorio'],
            'anime': ['anime', 'manga', 'rimuru', 'overlord'],
            'cafe': ['café', 'coffee', 'espresso', 'taza'],
            'matematicas': ['calcular', 'suma', 'resta', 'multiplicar']
        }
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in recent_text.lower() for keyword in keywords):
                topics.append(topic)
        
        return topics