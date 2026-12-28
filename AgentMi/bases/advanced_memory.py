# bases/advanced_memory.py
"""
Sistema de memoria avanzada con:
- Memoria jerárquica (episódica, semántica, procedural)
- Compresión y archivo automático
- Recuperación por relevancia semántica
- Olvido adaptativo
"""

import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum

class MemoryType(Enum):
    EPISODIC = "episodic"      # Experiencias específicas
    SEMANTIC = "semantic"       # Conocimiento general
    PROCEDURAL = "procedural"   # Habilidades y procedimientos
    WORKING = "working"         # Contexto actual

class MemoryImportance(Enum):
    TRIVIAL = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4
    CRITICAL = 5

@dataclass
class MemoryEntry:
    """Entrada de memoria"""
    id: str
    content: str
    memory_type: MemoryType
    importance: MemoryImportance
    timestamp: datetime
    last_access: datetime
    access_count: int = 0
    tags: List[str] = field(default_factory=list)
    embedding: Optional[List[float]] = None
    metadata: Dict = field(default_factory=dict)

class AdvancedMemory:
    """
    Sistema de memoria avanzado:
    - Jerarquía de memorias (corto/largo plazo)
    - Consolidación nocturna
    - Olvido basado en importancia y uso
    - Búsqueda semántica
    """
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.memory_dir = Path(f"./data/memories/{agent_name}")
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Diferentes tipos de memoria
        self.working_memory: List[MemoryEntry] = []      # Máx 20 items
        self.episodic_memory: Dict[str, MemoryEntry] = {}  # Experiencias
        self.semantic_memory: Dict[str, MemoryEntry] = {}  # Conocimiento
        self.procedural_memory: Dict[str, MemoryEntry] = {} # Procedimientos
        
        # Índices de búsqueda
        self.tag_index: Dict[str, List[str]] = defaultdict(list)
        self.date_index: Dict[str, List[str]] = defaultdict(list)
        
        self._load()
    
    def remember(self, content: str, memory_type: MemoryType, 
                 importance: MemoryImportance = MemoryImportance.MEDIUM,
                 tags: List[str] = None, metadata: Dict = None) -> str:
        """Almacena un recuerdo"""
        memory_id = f"{memory_type.value}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            importance=importance,
            timestamp=datetime.now(),
            last_access=datetime.now(),
            tags=tags or [],
            metadata=metadata or {}
        )
        
        # Almacenar según tipo
        if memory_type == MemoryType.WORKING:
            self.working_memory.append(entry)
            # Limitar working memory
            if len(self.working_memory) > 20:
                # Consolidar los más viejos a episódica
                self._consolidate_to_episodic(self.working_memory.pop(0))
        
        elif memory_type == MemoryType.EPISODIC:
            self.episodic_memory[memory_id] = entry
        
        elif memory_type == MemoryType.SEMANTIC:
            self.semantic_memory[memory_id] = entry
        
        elif memory_type == MemoryType.PROCEDURAL:
            self.procedural_memory[memory_id] = entry
        
        # Indexar
        for tag in tags or []:
            self.tag_index[tag].append(memory_id)
        
        date_key = entry.timestamp.strftime('%Y-%m-%d')
        self.date_index[date_key].append(memory_id)
        
        self._save()
        return memory_id
    
    def recall(self, query: str, memory_type: MemoryType = None,
               limit: int = 5, min_importance: MemoryImportance = MemoryImportance.LOW) -> List[MemoryEntry]:
        """Recupera recuerdos relevantes usando múltiples estrategias"""
        results = []
        
        # Seleccionar fuentes
        sources = []
        if memory_type:
            if memory_type == MemoryType.WORKING:
                sources = self.working_memory
            elif memory_type == MemoryType.EPISODIC:
                sources = list(self.episodic_memory.values())
            elif memory_type == MemoryType.SEMANTIC:
                sources = list(self.semantic_memory.values())
            elif memory_type == MemoryType.PROCEDURAL:
                sources = list(self.procedural_memory.values())
        else:
            # Buscar en todas
            sources = (self.working_memory + 
                      list(self.episodic_memory.values()) + 
                      list(self.semantic_memory.values()) +
                      list(self.procedural_memory.values()))
        
        # Estrategia 1: Coincidencia de palabras clave
        query_words = set(query.lower().split())
        for entry in sources:
            if entry.importance.value < min_importance.value:
                continue
            
            content_words = set(entry.content.lower().split())
            overlap = len(query_words & content_words)
            
            if overlap > 0:
                score = overlap / max(len(query_words), 1)
                results.append((entry, score))
        
        # Estrategia 2: Coincidencia de tags
        for tag in query_words:
            if tag in self.tag_index:
                for mem_id in self.tag_index[tag]:
                    entry = self._get_entry_by_id(mem_id)
                    if entry and entry not in [r[0] for r in results]:
                        results.append((entry, 0.5))
        
        # Ordenar y limitar
        results.sort(key=lambda x: x[1], reverse=True)
        
        # Actualizar last_access
        for entry, _ in results[:limit]:
            entry.last_access = datetime.now()
            entry.access_count += 1
        
        self._save()
        return [entry for entry, _ in results[:limit]]
    
    def forget(self, max_age_days: int = 90, min_access_count: int = 3):
        """Olvida recuerdos viejos o poco accesados"""
        now = datetime.now()
        forgotten = []
        
        # Procesar episódica
        to_remove = []
        for mem_id, entry in self.episodic_memory.items():
            age = (now - entry.timestamp).days
            if age > max_age_days and entry.access_count < min_access_count:
                if entry.importance.value < MemoryImportance.HIGH.value:
                    to_remove.append(mem_id)
                    forgotten.append(entry.content[:100])
        
        for mem_id in to_remove:
            del self.episodic_memory[mem_id]
        
        # Consolidar información importante a semántica
        self._consolidate_to_semantic()
        
        self._save()
        return forgotten
    
    def _consolidate_to_episodic(self, entry: MemoryEntry):
        """Consolida memoria de trabajo a episódica"""
        # Si la información es muy importante o recurrente
        if entry.importance.value >= MemoryImportance.HIGH.value or entry.access_count >= 5:
            self.episodic_memory[entry.id] = entry
    
    def _consolidate_to_semantic(self):
        """Consolida conocimiento repetido a semántica"""
        # Agrupar episodias similares
        similar_groups = defaultdict(list)
        
        for entry in self.episodic_memory.values():
            # Usar primeras palabras como clave simple
            key = ' '.join(entry.content.lower().split()[:5])
            similar_groups[key].append(entry)
        
        # Consolidar grupos con múltiples entradas
        for key, entries in similar_groups.items():
            if len(entries) >= 3:
                # Extraer conocimiento común
                common_knowledge = self._extract_common_knowledge(entries)
                
                if common_knowledge:
                    self.remember(
                        content=common_knowledge,
                        memory_type=MemoryType.SEMANTIC,
                        importance=MemoryImportance.MEDIUM,
                        tags=["consolidated", "common_knowledge"]
                    )
                    
                    # Eliminar episodias consolidadas
                    for entry in entries:
                        del self.episodic_memory[entry.id]
    
    def _extract_common_knowledge(self, entries: List[MemoryEntry]) -> Optional[str]:
        """Extrae conocimiento común de múltiples entradas"""
        # Implementación simple: encontrar frases comunes
        all_text = " ".join(e.content for e in entries)
        # TODO: Implementar extracción más sofisticada
        return f"Patrón recurrente identificado: {entries[0].content[:100]}..." if entries else None
    
    def _get_entry_by_id(self, mem_id: str) -> Optional[MemoryEntry]:
        """Obtiene entrada por ID"""
        for source in [self.episodic_memory, self.semantic_memory, self.procedural_memory]:
            if mem_id in source:
                return source[mem_id]
        return None
    
    def get_memory_stats(self) -> Dict:
        """Estadísticas de memoria"""
        return {
            "working_count": len(self.working_memory),
            "episodic_count": len(self.episodic_memory),
            "semantic_count": len(self.semantic_memory),
            "procedural_count": len(self.procedural_memory),
            "total_tags": len(self.tag_index),
            "oldest_memory": min((e.timestamp for e in self.episodic_memory.values()), default=datetime.now()).isoformat(),
            "newest_memory": max((e.timestamp for e in self.episodic_memory.values()), default=datetime.now()).isoformat()
        }
    
    def _load(self):
        """Carga memorias desde disco"""
        memory_file = self.memory_dir / "memories.json"
        if memory_file.exists():
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Implementar carga
            except:
                pass
    
    def _save(self):
        """Guarda memorias en disco"""
        # Implementar guardado
        pass