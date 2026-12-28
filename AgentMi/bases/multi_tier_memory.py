# bases/multi_tier_memory.py
"""
Sistema de Memoria Multi-Nivel con Heat Scoring
Basado en NeuroCognitive Architecture (NCA) y mejores prácticas de Mem0

Niveles de memoria:
- L1: Short-term (RAM, volátil, para contexto inmediato)
- L2: Medium-term (SQLite, persistente, con decaimiento por tiempo)
- L3: Long-term (Archivo JSON, consolidado, aprendizaje permanente)

Heat Scoring:
- Cada recuerdo tiene una "temperatura" que determina su importancia
- El calor aumenta con referencias frecuentes
- El calor disminuye con el tiempo (decaimiento natural)
- Recuerdos "calientes" están más disponibles
"""

import json
import sqlite3
import hashlib
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import math


# ============ CLASES DE DATOS ============

class MemoryTier(Enum):
    """Niveles de memoria"""
    L1_SHORT_TERM = "l1_short_term"      # Contexto actual, volátil
    L2_MEDIUM_TERM = "l2_medium_term"    # Persistente, con decaimiento
    L3_LONG_TERM = "l3_long_term"        # Consolidado, permanente


class MemoryStatus(Enum):
    """Estado del recuerdo"""
    ACTIVE = "active"          # Activo y disponible
    DECAYING = "decaying"      # En proceso de decaimiento
    ARCHIVED = "archived"      # Archivado (no disponible para consulta normal)
    CONSOLIDATING = "consolidating"  # En proceso de consolidación


@dataclass
class MemoryItem:
    """Item de memoria individual"""
    id: str
    content: str
    tier: MemoryTier
    status: MemoryStatus
    created_at: datetime
    last_accessed: datetime
    access_count: int = 0
    heat_score: float = 0.5      # 0.0 a 1.0
    tags: List[str] = field(default_factory=list)
    source_agent: str = "system"
    user_id: str = "default"
    importance: float = 0.5      # 0.0 a 1.0 (importancia base)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convierte a diccionario para JSON"""
        return {
            "id": self.id,
            "content": self.content,
            "tier": self.tier.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_accessed": self.last_accessed.isoformat(),
            "access_count": self.access_count,
            "heat_score": self.heat_score,
            "tags": self.tags,
            "source_agent": self.source_agent,
            "user_id": self.user_id,
            "importance": self.importance,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "MemoryItem":
        """Crea desde diccionario"""
        return cls(
            id=data["id"],
            content=data["content"],
            tier=MemoryTier(data["tier"]),
            status=MemoryStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            last_accessed=datetime.fromisoformat(data["last_accessed"]),
            access_count=data["access_count"],
            heat_score=data["heat_score"],
            tags=data["tags"],
            source_agent=data["source_agent"],
            user_id=data["user_id"],
            importance=data["importance"],
            metadata=data.get("metadata", {})
        )


# ============ SISTEMA DE MEMORIA PRINCIPAL ============

class MultiTierMemory:
    """
    Sistema de memoria de tres niveles con heat scoring
    Implementa aprendizaje continuo con olvido adaptativo
    """
    
    def __init__(self, agent_name: str = "system"):
        self.agent_name = agent_name
        self.memory_dir = Path(f"./data/memories/{agent_name}")
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuración de heat scoring
        self.heat_config = {
            "base_decay_rate": 0.05,       # Decaimiento base por día
            "access_boost": 0.1,           # Aumento por acceso
            "importance_factor": 0.3,      # Factor de importancia
            "hot_threshold": 0.7,          # Considerado "caliente"
            "warm_threshold": 0.4,         # Considerado "tibio"
            "cold_threshold": 0.2          # Considerado "frío" (candidato a archivo)
        }
        
        # Niveles de memoria
        self.l1_short_term: Dict[str, MemoryItem] = {}  # Máx 50 items
        self.l2_medium_term: Dict[str, MemoryItem] = {}  # Persistente
        self.l3_long_term: Dict[str, MemoryItem] = {}    # Consolidado
        
        # Índices de búsqueda
        self.tag_index: Dict[str, List[str]] = defaultdict(list)
        self.user_index: Dict[str, List[str]] = defaultdict(list)
        self.agent_index: Dict[str, List[str]] = defaultdict(list)
        
        # Hilo de consolidación automática
        self.running = False
        self.consolidation_thread = None
        
        # Cargar datos persistidos
        self._load()
        
        print(f"🧠 MultiTierMemory inicializado para {agent_name}")
        print(f"   📊 L1: {len(self.l1_short_term)} | L2: {len(self.l2_medium_term)} | L3: {len(self.l3_long_term)}")
    
    # ============ MÉTODOS PRINCIPALES ============
    
    def remember(self, content: str, user_id: str = "default",
                 importance: float = 0.5, tags: List[str] = None,
                 source_agent: str = "user", metadata: Dict = None) -> str:
        """
        Almacena un nuevo recuerdo
        Empieza en L1 (short-term)
        """
        memory_id = self._generate_id(content, user_id)
        
        # Verificar si ya existe
        existing = self.get_by_id(memory_id)
        if existing:
            # Actualizar acceso en lugar de duplicar
            self._access_memory(memory_id, existing.tier)
            return memory_id
        
        # Crear nuevo item
        memory = MemoryItem(
            id=memory_id,
            content=content,
            tier=MemoryTier.L1_SHORT_TERM,
            status=MemoryStatus.ACTIVE,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=1,
            heat_score=self._calculate_initial_heat(importance),
            tags=tags or [],
            source_agent=source_agent,
            user_id=user_id,
            importance=importance,
            metadata=metadata or {}
        )
        
        # Almacenar en L1
        self.l1_short_term[memory_id] = memory
        self._update_indices(memory)
        
        # Verificar si L1 está llena (>50 items)
        if len(self.l1_short_term) > 50:
            self._consolidate_short_term()
        
        self._save()
        return memory_id
    
    def recall(self, query: str, user_id: str = None, 
               limit: int = 5, min_heat: float = 0.0) -> List[MemoryItem]:
        """
        Recupera recuerdos relevantes
        Busca en orden: L1 → L2 → L3
        """
        results = []
        
        # 1. Buscar en L1 (más caliente)
        results.extend(self._search_in_tier(self.l1_short_term, query, min_heat))
        
        # 2. Buscar en L2
        results.extend(self._search_in_tier(self.l2_medium_term, query, min_heat))
        
        # 3. Buscar en L3 (solo si no hay suficientes en L1/L2)
        if len(results) < limit:
            results.extend(self._search_in_tier(self.l3_long_term, query, min_heat))
        
        # Ordenar por heat_score (más caliente primero)
        results.sort(key=lambda x: x.heat_score, reverse=True)
        
        # Actualizar accesos (solo si se usaron en resultado)
        for memory in results[:limit]:
            self._access_memory(memory.id, memory.tier)
        
        self._save()
        return results[:limit]
    
    def get_by_id(self, memory_id: str) -> Optional[MemoryItem]:
        """Obtiene un recuerdo por ID"""
        if memory_id in self.l1_short_term:
            return self.l1_short_term[memory_id]
        elif memory_id in self.l2_medium_term:
            return self.l2_medium_term[memory_id]
        elif memory_id in self.l3_long_term:
            return self.l3_long_term[memory_id]
        return None
    
    def _search_in_tier(self, tier: Dict[str, MemoryItem], 
                        query: str, min_heat: float = 0.0) -> List[MemoryItem]:
        """Busca dentro de un nivel específico"""
        results = []
        query_words = set(query.lower().split())
        
        for memory in tier.values():
            # Filtrar por heat mínimo
            if memory.heat_score < min_heat:
                continue
            
            # Calcular relevancia por palabras clave
            content_words = set(memory.content.lower().split())
            overlap = len(query_words & content_words)
            
            if overlap > 0:
                # Score combinado: heat + relevancia
                relevance = overlap / max(len(query_words), 1)
                memory.heat_score = min(1.0, memory.heat_score + relevance * 0.1)
                results.append(memory)
            elif any(tag in query.lower() for tag in memory.tags):
                # Coincidencia por tags
                results.append(memory)
        
        return results
    
    # ============ MÉTODOS DE HEAT SCORING ============
    
    def _calculate_initial_heat(self, importance: float) -> float:
        """Calcula el heat inicial de un recuerdo"""
        # Base de importancia
        base_heat = 0.3 + importance * 0.4
        
        # Bonus por fuente (usuario > agente > sistema)
        # Se aplica después en el contexto
        
        return min(1.0, base_heat)
    
    def _update_heat_scores(self):
        """
        Actualiza todos los heat scores basado en:
        - Decaimiento por tiempo
        - Frecuencia de acceso
        - Importancia base
        """
        now = datetime.now()
        
        for tier_dict in [self.l1_short_term, self.l2_medium_term, self.l3_long_term]:
            for memory in tier_dict.values():
                # Calcular edad en días
                age_days = (now - memory.last_accessed).days
                
                # Factores de decaimiento
                time_decay = math.exp(-age_days * self.heat_config["base_decay_rate"])
                access_factor = 1.0 + (min(memory.access_count, 10) * 0.05)
                importance_factor = 1.0 + (memory.importance * self.heat_config["importance_factor"])
                
                # Calcular nuevo heat
                new_heat = (
                    memory.heat_score * time_decay * access_factor * importance_factor
                )
                
                memory.heat_score = min(1.0, max(0.0, new_heat))
                
                # Actualizar estado según heat
                if memory.heat_score >= self.heat_config["hot_threshold"]:
                    memory.status = MemoryStatus.ACTIVE
                elif memory.heat_score >= self.heat_config["warm_threshold"]:
                    memory.status = MemoryStatus.ACTIVE
                elif memory.heat_score >= self.heat_config["cold_threshold"]:
                    memory.status = MemoryStatus.DECAYING
                else:
                    memory.status = MemoryStatus.ARCHIVED
    
    def _access_memory(self, memory_id: str, tier: MemoryTier):
        """Registra un acceso a un recuerdo (aumenta su calor)"""
        memory = None
        
        if tier == MemoryTier.L1_SHORT_TERM and memory_id in self.l1_short_term:
            memory = self.l1_short_term[memory_id]
        elif tier == MemoryTier.L2_MEDIUM_TERM and memory_id in self.l2_medium_term:
            memory = self.l2_medium_term[memory_id]
        elif tier == MemoryTier.L3_LONG_TERM and memory_id in self.l3_long_term:
            memory = self.l3_long_term[memory_id]
        
        if memory:
            memory.access_count += 1
            memory.last_accessed = datetime.now()
            
            # Aumentar heat por acceso
            heat_boost = self.heat_config["access_boost"]
            memory.heat_score = min(1.0, memory.heat_score + heat_boost)
    
    # ============ CONSOLIDACIÓN Y OLVIDO ============
    
    def _consolidate_short_term(self):
        """
        Consolida recuerdos de L1 a L2
        Los recuerdos con mayor heat_score y antigüedad pasan a L2
        """
        # Ordenar por combinación de heat + antigüedad
        items = list(self.l1_short_term.values())
        items.sort(key=lambda x: (x.heat_score, x.heat_score), reverse=True)
        
        # Mover los menos importantes a L2
        to_move = items[40:]  # Mantener 40 en L1, mover el resto
        
        for memory in to_move:
            # Mover a L2
            memory.tier = MemoryTier.L2_MEDIUM_TERM
            self.l2_medium_term[memory.id] = memory
            del self.l1_short_term[memory.id]
    
    def _consolidate_medium_term(self):
        """
        Consolida recuerdos de L2 a L3
        Recuerdos con alto heat_score y muchas referencias se vuelven permanentes
        """
        items = list(self.l2_medium_term.values())
        
        for memory in items:
            # Consolidar si es muy importante o muy referenciado
            if memory.heat_score > 0.8 or memory.access_count > 20:
                memory.tier = MemoryTier.L3_LONG_TERM
                memory.status = MemoryStatus.ACTIVE
                self.l3_long_term[memory.id] = memory
                del self.l2_medium_term[memory.id]
    
    def _prune_cold_memories(self):
        """
        Elimina recuerdos fríos (heat muy bajo)
        Simula el olvido natural
        """
        to_remove = []
        
        for mem_id, memory in self.l2_medium_term.items():
            if memory.heat_score < 0.1 and memory.access_count < 2:
                to_remove.append(mem_id)
        
        for mem_id in to_remove:
            del self.l2_medium_term[mem_id]
    
    def auto_consolidate(self):
        """Ejecuta el ciclo completo de consolidación"""
        self._update_heat_scores()
        self._consolidate_short_term()
        self._consolidate_medium_term()
        self._prune_cold_memories()
        self._save()
    
    # ============ MÉTODOS DE ÍNDICE ============
    
    def _update_indices(self, memory: MemoryItem):
        """Actualiza índices para búsqueda rápida"""
        # Índice por tags
        for tag in memory.tags:
            if memory.id not in self.tag_index[tag]:
                self.tag_index[tag].append(memory.id)
        
        # Índice por usuario
        if memory.id not in self.user_index[memory.user_id]:
            self.user_index[memory.user_id].append(memory.id)
        
        # Índice por agente fuente
        if memory.id not in self.agent_index[memory.source_agent]:
            self.agent_index[memory.source_agent].append(memory.id)
    
    def _remove_from_indices(self, memory_id: str):
        """Elimina un recuerdo de los índices"""
        for tag_list in self.tag_index.values():
            if memory_id in tag_list:
                tag_list.remove(memory_id)
        
        for user_list in self.user_index.values():
            if memory_id in user_list:
                user_list.remove(memory_id)
        
        for agent_list in self.agent_index.values():
            if memory_id in agent_list:
                agent_list.remove(memory_id)
    
    # ============ MÉTODOS DE UTILIDAD ============
    
    def _generate_id(self, content: str, user_id: str) -> str:
        """Genera ID único para un recuerdo"""
        hash_input = f"{content}_{user_id}".encode()
        return hashlib.md5(hash_input).hexdigest()[:16]
    
    def get_hot_memories(self, limit: int = 10) -> List[MemoryItem]:
        """Obtiene los recuerdos más calientes"""
        all_memories = list(self.l1_short_term.values()) + \
                       list(self.l2_medium_term.values()) + \
                       list(self.l3_long_term.values())
        
        all_memories.sort(key=lambda x: x.heat_score, reverse=True)
        return all_memories[:limit]
    
    def get_memories_for_user(self, user_id: str, limit: int = 20) -> List[MemoryItem]:
        """Obtiene recuerdos específicos de un usuario"""
        memory_ids = self.user_index.get(user_id, [])
        memories = []
        
        for mem_id in memory_ids:
            memory = self.get_by_id(mem_id)
            if memory:
                memories.append(memory)
        
        memories.sort(key=lambda x: x.heat_score, reverse=True)
        return memories[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Estadísticas de la memoria"""
        return {
            "total_memories": len(self.l1_short_term) + len(self.l2_medium_term) + len(self.l3_long_term),
            "l1_count": len(self.l1_short_term),
            "l2_count": len(self.l2_medium_term),
            "l3_count": len(self.l3_long_term),
            "unique_tags": len(self.tag_index),
            "unique_users": len(self.user_index),
            "heat_config": self.heat_config,
            "avg_heat_l1": sum(m.heat_score for m in self.l1_short_term.values()) / max(len(self.l1_short_term), 1),
            "avg_heat_l2": sum(m.heat_score for m in self.l2_medium_term.values()) / max(len(self.l2_medium_term), 1),
            "avg_heat_l3": sum(m.heat_score for m in self.l3_long_term.values()) / max(len(self.l3_long_term), 1)
        }
    
    def get_memory_report(self) -> str:
        """Genera un reporte formateado de la memoria"""
        stats = self.get_stats()
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║              🧠 REPORTE DE MEMORIA MULTI-NIVEL                   ║
║                    Agente: {self.agent_name:<30}          ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║ 📊 ESTADÍSTICAS GENERALES                                        ║
║                                                                  ║
║   🔥 Nivel L1 (Short-term):  {stats['l1_count']:<4} recuerdos                              ║
║   🟠 Nivel L2 (Medium-term): {stats['l2_count']:<4} recuerdos                              ║
║   🧊 Nivel L3 (Long-term):   {stats['l3_count']:<4} recuerdos                              ║
║   📦 Total:                 {stats['total_memories']:<4} recuerdos                              ║
║                                                                  ║
║ 🌡️ HEAT PROMEDIO                                                ║
║                                                                  ║
║   L1: {stats['avg_heat_l1']*100:.1f}% {'█' * int(stats['avg_heat_l1']*20)}{'░' * (20 - int(stats['avg_heat_l1']*20))} ║
║   L2: {stats['avg_heat_l2']*100:.1f}% {'█' * int(stats['avg_heat_l2']*20)}{'░' * (20 - int(stats['avg_heat_l2']*20))} ║
║   L3: {stats['avg_heat_l3']*100:.1f}% {'█' * int(stats['avg_heat_l3']*20)}{'░' * (20 - int(stats['avg_heat_l3']*20))} ║
║                                                                  ║
║ 🏷️ TAGS ÚNICAS: {stats['unique_tags']}                                                ║
║ 👥 USUARIOS ÚNICOS: {stats['unique_users']}                                              ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║ 🔥 TOP 5 RECUERDOS MÁS CALIENTES                                 ║
╠══════════════════════════════════════════════════════════════════╣
"""
        hot_memories = self.get_hot_memories(5)
        for i, memory in enumerate(hot_memories, 1):
            report += f"║ {i}. [{memory.heat_score*100:.0f}%] {memory.content[:50]:<50} ║\n"
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report
    
    # ============ PERSISTENCIA ============
    
    def _save(self):
        """Guarda toda la memoria en archivos"""
        # Guardar L1 (Short-term) - formato JSON
        l1_file = self.memory_dir / "l1_short_term.json"
        l1_data = {mid: mem.to_dict() for mid, mem in self.l1_short_term.items()}
        l1_file.write_text(json.dumps(l1_data, indent=2, ensure_ascii=False))
        
        # Guardar L2 (Medium-term) - formato SQLite para mejor rendimiento
        l2_db = self.memory_dir / "l2_medium_term.db"
        self._save_to_sqlite(l2_db, self.l2_medium_term)
        
        # Guardar L3 (Long-term) - formato JSON
        l3_file = self.memory_dir / "l3_long_term.json"
        l3_data = {mid: mem.to_dict() for mid, mem in self.l3_long_term.items()}
        l3_file.write_text(json.dumps(l3_data, indent=2, ensure_ascii=False))
        
        # Guardar índices
        indices_file = self.memory_dir / "indices.json"
        indices_data = {
            "tags": dict(self.tag_index),
            "users": dict(self.user_index),
            "agents": dict(self.agent_index)
        }
        indices_file.write_text(json.dumps(indices_data, indent=2, ensure_ascii=False))
    
    def _save_to_sqlite(self, db_path: Path, memories: Dict[str, MemoryItem]):
        """Guarda memoria en SQLite (más eficiente para L2)"""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                content TEXT,
                created_at TEXT,
                last_accessed TEXT,
                access_count INTEGER,
                heat_score REAL,
                tags TEXT,
                source_agent TEXT,
                user_id TEXT,
                importance REAL,
                metadata TEXT
            )
        """)
        
        for mem_id, memory in memories.items():
            cursor.execute("""
                INSERT OR REPLACE INTO memories 
                (id, content, created_at, last_accessed, access_count, heat_score, 
                 tags, source_agent, user_id, importance, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                mem_id,
                memory.content,
                memory.created_at.isoformat(),
                memory.last_accessed.isoformat(),
                memory.access_count,
                memory.heat_score,
                json.dumps(memory.tags),
                memory.source_agent,
                memory.user_id,
                memory.importance,
                json.dumps(memory.metadata)
            ))
        
        conn.commit()
        conn.close()
    
    def _load(self):
        """Carga la memoria desde archivos"""
        # Cargar L1
        l1_file = self.memory_dir / "l1_short_term.json"
        if l1_file.exists():
            try:
                data = json.loads(l1_file.read_text(encoding='utf-8'))
                for mem_id, mem_data in data.items():
                    self.l1_short_term[mem_id] = MemoryItem.from_dict(mem_data)
            except Exception as e:
                print(f"⚠️ Error cargando L1: {e}")
        
        # Cargar L3
        l3_file = self.memory_dir / "l3_long_term.json"
        if l3_file.exists():
            try:
                data = json.loads(l3_file.read_text(encoding='utf-8'))
                for mem_id, mem_data in data.items():
                    self.l3_long_term[mem_id] = MemoryItem.from_dict(mem_data)
            except Exception as e:
                print(f"⚠️ Error cargando L3: {e}")
        
        # Cargar índices
        indices_file = self.memory_dir / "indices.json"
        if indices_file.exists():
            try:
                data = json.loads(indices_file.read_text(encoding='utf-8'))
                self.tag_index = defaultdict(list, data.get("tags", {}))
                self.user_index = defaultdict(list, data.get("users", {}))
                self.agent_index = defaultdict(list, data.get("agents", {}))
            except Exception as e:
                print(f"⚠️ Error cargando índices: {e}")
    
    # ============ HILO DE CONSOLIDACIÓN AUTOMÁTICA ============
    
    def start_auto_consolidation(self, interval_seconds: int = 300):
        """Inicia el proceso automático de consolidación en segundo plano"""
        if self.running:
            return
        
        self.running = True
        
        def consolidation_loop():
            while self.running:
                try:
                    self.auto_consolidate()
                    time.sleep(interval_seconds)
                except Exception as e:
                    print(f"⚠️ Error en consolidación automática: {e}")
                    time.sleep(interval_seconds)
        
        self.consolidation_thread = threading.Thread(target=consolidation_loop, daemon=True)
        self.consolidation_thread.start()
        print(f"🔄 Consolidación automática iniciada (intervalo: {interval_seconds}s)")
    
    def stop_auto_consolidation(self):
        """Detiene la consolidación automática"""
        self.running = False
        if self.consolidation_thread:
            self.consolidation_thread.join(timeout=5)