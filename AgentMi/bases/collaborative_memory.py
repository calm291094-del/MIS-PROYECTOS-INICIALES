# bases/collaborative_memory.py (versión corregida y completa)
"""
Memoria colaborativa compartida entre todos los agentes.
Permite que los agentes compartan conocimientos y aprendan unos de otros.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict

class CollaborativeMemory:
    """
    Almacén de conocimientos compartidos entre agentes.
    Todos los agentes pueden leer y escribir en esta memoria.
    """
    
    def __init__(self, filepath: str = "./data/shared_knowledge.json"):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.data = self._load()
    
    def _load(self) -> Dict:
        if self.filepath.exists():
            try:
                return json.loads(self.filepath.read_text(encoding='utf-8'))
            except:
                pass
        return {"facts": [], "tips": [], "interactions": [], "conversations": []}
    
    def _save(self):
        with open(self.filepath, "w", encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False, default=str)
    
    def add_fact(self, fact: str, agent_name: str, category: str = "general") -> str:
        """Agrega un hecho verificado por un agente"""
        fact_id = f"fact_{len(self.data['facts'])}"
        
        self.data["facts"].append({
            "id": fact_id,
            "text": fact,
            "agent": agent_name,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "votes": 0,
            "verified": False
        })
        self._save()
        return fact_id
    
    def add_tip(self, tip: str, agent_name: str) -> str:
        """Agrega un consejo o recomendación"""
        tip_id = f"tip_{len(self.data['tips'])}"
        
        self.data["tips"].append({
            "id": tip_id,
            "text": tip,
            "agent": agent_name,
            "timestamp": datetime.now().isoformat(),
            "useful_count": 0
        })
        self._save()
        return tip_id
    
    def add_interaction(self, query: str, response: str, agent_name: str) -> str:
        """Registra una interacción usuario-agente"""
        interaction_id = f"interaction_{len(self.data['interactions'])}"
        
        self.data["interactions"].append({
            "id": interaction_id,
            "query": query[:200],
            "response": response[:200],
            "agent": agent_name,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
        return interaction_id
    
    def add_conversation(self, topic: str, agents: List[str], summary: str):
        """Registra una conversación entre agentes"""
        self.data["conversations"].append({
            "topic": topic,
            "agents": agents,
            "summary": summary[:300],
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict]:
        """Busca conocimiento relevante por palabras clave"""
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())
        query_words.discard("")  # Eliminar palabras vacías
        
        # Buscar en facts
        for fact in self.data["facts"][-100:]:
            text_lower = fact["text"].lower()
            # Búsqueda por coincidencia de palabras
            if any(phrase in text_lower for phrase in [query_lower] + list(query_words)):
                score = sum(1 for word in query_words if word in text_lower)
                results.append({**fact, "type": "fact", "score": score, "search_text": fact["text"]})
        
        # Buscar en tips
        for tip in self.data["tips"][-50:]:
            text_lower = tip["text"].lower()
            if any(phrase in text_lower for phrase in [query_lower] + list(query_words)):
                score = sum(1 for word in query_words if word in text_lower)
                results.append({**tip, "type": "tip", "score": score, "search_text": tip["text"]})
        
        # Ordenar por relevancia
        results.sort(key=lambda x: x.get("score", 0), reverse=True)
        return results[:limit]
    
    def search_knowledge_by_text(self, text: str, limit: int = 5) -> List[Dict]:
        """Busca conocimiento por coincidencia textual"""
        return self.search_knowledge(text, limit)
    
    def get_all_knowledge(self, max_items: int = 20) -> List[Dict]:
        """Obtiene todos los conocimientos mezclados"""
        combined = self.data["facts"] + self.data["tips"]
        combined.sort(key=lambda x: x["timestamp"], reverse=True)
        return combined[:max_items]
    
    def vote_fact(self, fact_id: str, positive: bool = True):
        """Vota sobre un hecho (verificación colaborativa)"""
        for fact in self.data["facts"]:
            if fact["id"] == fact_id:
                fact["votes"] += 1 if positive else -1
                if fact["votes"] >= 3:
                    fact["verified"] = True
                self._save()
                return True
        return False
    
    def mark_tip_useful(self, tip_id: str):
        """Marca un tip como útil"""
        for tip in self.data["tips"]:
            if tip["id"] == tip_id:
                tip["useful_count"] += 1
                self._save()
                return True
        return False
    
    def get_stats(self) -> Dict:
        """Retorna estadísticas de la memoria colaborativa"""
        return {
            "total_facts": len(self.data["facts"]),
            "verified_facts": len([f for f in self.data["facts"] if f.get("verified")]),
            "total_tips": len(self.data["tips"]),
            "total_interactions": len(self.data["interactions"]),
            "total_conversations": len(self.data["conversations"])
        }