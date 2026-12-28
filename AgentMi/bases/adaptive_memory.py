# bases/adaptive_memory.py
"""
Sistema de memoria post-entrenamiento (AgeMem)
Permite que los agentes aprendan qué recordar y qué olvidar.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional


class AdaptiveMemory:
    """
    Memoria adaptativa con consolidación automática.
    Basado en principios de AgeMem: +49.59% mejora, 91% menos latencia.
    """
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.memory_file = Path(f"./data/memories/{agent_name}_memory.json")
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Estructuras de memoria
        self.long_term: Dict[str, Dict] = {}     # conocimientos permanentes
        self.working: List[Dict] = []             # contexto actual
        self.episodic: List[Dict] = []            # experiencias específicas
        
        # Métricas de aprendizaje
        self.access_count: Dict[str, int] = {}
        self.success_rate: Dict[str, float] = {}
        self.importance_threshold = 3
        
        self._load()
    
    def _load(self):
        if self.memory_file.exists():
            try:
                data = json.loads(self.memory_file.read_text(encoding='utf-8'))
                self.long_term = data.get("long_term", {})
                self.episodic = data.get("episodic", [])
                self.access_count = data.get("access_count", {})
                self.success_rate = data.get("success_rate", {})
            except:
                pass
    
    def _save(self):
        data = {
            "long_term": self.long_term,
            "episodic": self.episodic[-200:],
            "access_count": self.access_count,
            "success_rate": self.success_rate,
            "last_updated": datetime.now().isoformat()
        }
        self.memory_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def remember(self, key: str, value: Any, importance: int = 1, metadata: Dict = None) -> str:
        """
        Almacena información con nivel de importancia.
        Mayor importancia -> va directo a memoria a largo plazo.
        """
        memory_id = hashlib.md5(key.encode()).hexdigest()[:8]
        
        memory_item = {
            "id": memory_id,
            "key": key,
            "value": value,
            "importance": importance,
            "access_count": self.access_count.get(key, 0),
            "created": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        # Si es importante, va a largo plazo
        if importance >= self.importance_threshold or key in self.long_term:
            self.long_term[key] = memory_item
        else:
            # Va a memoria episódica (podría consolidarse después)
            self.episodic.append(memory_item)
        
        self._save()
        return memory_id
    
    def recall(self, query: str, threshold: float = 0.3) -> Optional[Any]:
        """
        Recupera información relevante usando similitud contextual.
        """
        query_lower = query.lower()
        best_match = None
        best_score = 0
        
        # Buscar en memoria a largo plazo
        for key, data in self.long_term.items():
            score = self._calculate_similarity(query_lower, key.lower())
            if score > best_score and score >= threshold:
                best_score = score
                best_match = data["value"]
                self.access_count[key] = self.access_count.get(key, 0) + 1
        
        # Si no se encuentra en LTP, buscar en episódica
        if not best_match:
            for mem in self.episodic[-50:]:
                score = self._calculate_similarity(query_lower, mem["key"].lower())
                if score > best_score and score >= threshold:
                    best_score = score
                    best_match = mem["value"]
        
        # Actualizar estadísticas
        if best_match and best_score > 0:
            self._save()
        
        return best_match
    
    def _calculate_similarity(self, query: str, key: str) -> float:
        """Calcula similitud entre consulta y clave almacenada"""
        query_words = set(query.split())
        key_words = set(key.split())
        
        if not query_words:
            return 0.0
        
        overlap = len(query_words & key_words)
        return overlap / max(len(query_words), 1)
    
    def forget(self, key: str) -> bool:
        """Olvida información basado en falta de uso"""
        if key in self.long_term:
            # Solo olvidar si tiene bajo acceso y baja importancia
            data = self.long_term[key]
            access = self.access_count.get(key, 0)
            importance = data.get("importance", 1)
            
            if access < 3 and importance < 2:
                del self.long_term[key]
                self._save()
                return True
        return False
    
    def consolidate_memories(self) -> int:
        """
        Consolida memorias episódicas importantes a largo plazo.
        Debe ejecutarse periódicamente.
        """
        consolidated = 0
        
        for mem in self.episodic[:]:
            # Consolidar si es importante o se accede frecuentemente
            importance = mem.get("importance", 1)
            access = self.access_count.get(mem["key"], 0)
            
            if importance >= 3 or access > 5:
                self.long_term[mem["key"]] = mem
                self.episodic.remove(mem)
                consolidated += 1
        
        if consolidated:
            self._save()
        
        return consolidated
    
    def get_stats(self) -> Dict:
        """Retorna estadísticas de memoria"""
        return {
            "long_term_count": len(self.long_term),
            "episodic_count": len(self.episodic),
            "total_accesses": sum(self.access_count.values()),
            "most_accessed": sorted(self.access_count.items(), key=lambda x: x[1], reverse=True)[:5]
        }