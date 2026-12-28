# AgentTrabajadores/paperclip_style_agent.py
"""
Agente estilo PaperClip - Especialista en memoria y conocimiento
Inspirado en PaperClip, optimiza la retención y recuperación de información
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import numpy as np

from agency_agents.base_agent import BaseAgent


class PaperClipStyleAgent(BaseAgent):
    """
    Agente especializado en:
    - Memoria de largo plazo con consolidación inteligente
    - Compresión de información
    - Recuperación por relevancia semántica
    - Detección de duplicados y contradicciones
    - Curva de olvido adaptativa (Ebbinghaus)
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["metódico", "organizado", "preciso", "memorioso", "analítico"],
            "gustos": ["organizar información", "detectar patrones", "optimizar almacenamiento"],
            "frustraciones": ["información contradictoria", "datos duplicados"],
            "frase_celebre": "El conocimiento bien organizado es poder",
            "especialidad": "Memoria de largo plazo y gestión del conocimiento"
        }
        super().__init__(name="PaperClip", role="Agente de Memoria y Conocimiento", personality=personality)
        
        self.keywords = [
            "memoria", "recordar", "olvidar", "conocimiento", "aprender", "recordatorio",
            "guardar", "recuperar", "información", "dato", "hecho", "paperclip"
        ]
        
        # Almacenes de conocimiento
        self.knowledge_base: Dict[str, Dict] = {}
        self.knowledge_graph: Dict[str, List[str]] = defaultdict(list)
        
        # Sistema de olvido (curva de Ebbinghaus)
        self.forgetting_curve = {
            "1h": 0.44,    # 44% retención después de 1 hora
            "1d": 0.33,    # 33% después de 1 día
            "2d": 0.28,    # 28% después de 2 días
            "6d": 0.25,    # 25% después de 6 días
            "31d": 0.21    # 21% después de 1 mes
        }
        
        self.memory_file = Path("./data/agents/paperclip_knowledge.json")
        self._load_knowledge()
    
    def _load_knowledge(self):
        """Carga conocimiento persistente"""
        if self.memory_file.exists():
            try:
                data = json.loads(self.memory_file.read_text(encoding='utf-8'))
                self.knowledge_base = data.get("knowledge_base", {})
                self.knowledge_graph = defaultdict(list, data.get("knowledge_graph", {}))
            except:
                pass
    
    def _save_knowledge(self):
        """Guarda conocimiento persistente"""
        data = {
            "knowledge_base": self.knowledge_base,
            "knowledge_graph": dict(self.knowledge_graph),
            "last_updated": datetime.now().isoformat()
        }
        self.memory_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def _generate_id(self, content: str) -> str:
        """Genera ID único para un contenido"""
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def _semantic_similarity(self, text1: str, text2: str) -> float:
        """Calcula similitud semántica simple"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def store_knowledge(self, content: str, category: str = "general", 
                        source: str = None, importance: float = 0.5) -> str:
        """
        Almacena conocimiento en la base
        Importancia: 0-1 (1 = muy importante, menos propenso al olvido)
        """
        knowledge_id = self._generate_id(content)
        
        # Verificar duplicados
        if knowledge_id in self.knowledge_base:
            # Actualizar importancia
            old_importance = self.knowledge_base[knowledge_id].get("importance", 0.5)
            self.knowledge_base[knowledge_id]["importance"] = max(old_importance, importance)
            self.knowledge_base[knowledge_id]["last_accessed"] = datetime.now().isoformat()
            self.knowledge_base[knowledge_id]["access_count"] = self.knowledge_base[knowledge_id].get("access_count", 0) + 1
        else:
            # Nuevo conocimiento
            self.knowledge_base[knowledge_id] = {
                "id": knowledge_id,
                "content": content,
                "category": category,
                "source": source,
                "importance": importance,
                "created_at": datetime.now().isoformat(),
                "last_accessed": datetime.now().isoformat(),
                "access_count": 1,
                "embedding": None  # Para futuro embedding vectorial
            }
            
            # Actualizar grafo de conocimiento (conectar con contenido similar)
            self._update_knowledge_graph(knowledge_id, content)
        
        self._save_knowledge()
        return knowledge_id
    
    def _update_knowledge_graph(self, knowledge_id: str, content: str):
        """Conecta conocimiento nuevo con contenido similar existente"""
        for existing_id, existing in self.knowledge_base.items():
            if existing_id != knowledge_id:
                similarity = self._semantic_similarity(content, existing["content"])
                if similarity > 0.3:
                    self.knowledge_graph[knowledge_id].append(existing_id)
                    self.knowledge_graph[existing_id].append(knowledge_id)
    
    def retrieve_knowledge(self, query: str, category: str = None, 
                           min_similarity: float = 0.2, limit: int = 5) -> List[Dict]:
        """
        Recupera conocimiento relevante
        """
        results = []
        
        for knowledge_id, knowledge in self.knowledge_base.items():
            # Filtrar por categoría
            if category and knowledge["category"] != category:
                continue
            
            # Calcular relevancia
            similarity = self._semantic_similarity(query, knowledge["content"])
            
            if similarity >= min_similarity:
                # Aplicar factor de olvido
                age_factor = self._calculate_forgetting_factor(knowledge)
                
                # Score final = similitud * importancia * factor_edad
                final_score = similarity * knowledge["importance"] * age_factor
                
                results.append({
                    **knowledge,
                    "similarity": similarity,
                    "final_score": final_score
                })
        
        # Ordenar por score y limitar
        results.sort(key=lambda x: x["final_score"], reverse=True)
        
        # Actualizar estadísticas de acceso
        for result in results[:limit]:
            self.knowledge_base[result["id"]]["last_accessed"] = datetime.now().isoformat()
            self.knowledge_base[result["id"]]["access_count"] += 1
        
        self._save_knowledge()
        return results[:limit]
    
    def _calculate_forgetting_factor(self, knowledge: Dict) -> float:
        """
        Calcula factor de olvido según curva de Ebbinghaus
        Conocimiento más accedido se olvida menos
        """
        created_at = datetime.fromisoformat(knowledge["created_at"])
        age_hours = (datetime.now() - created_at).total_seconds() / 3600
        
        # Factor base por edad
        if age_hours < 1:
            age_factor = self.forgetting_curve["1h"]
        elif age_hours < 24:
            age_factor = self.forgetting_curve["1d"]
        elif age_hours < 48:
            age_factor = self.forgetting_curve["2d"]
        elif age_hours < 144:
            age_factor = self.forgetting_curve["6d"]
        else:
            age_factor = self.forgetting_curve["31d"]
        
        # Bono por accesos frecuentes
        access_bonus = min(0.3, knowledge.get("access_count", 0) * 0.05)
        
        # Importancia también afecta
        importance_bonus = knowledge["importance"] * 0.2
        
        return min(1.0, age_factor + access_bonus + importance_bonus)
    
    def forget_old_knowledge(self, max_age_days: int = 90, min_importance: float = 0.3):
        """Olvida conocimiento viejo y poco importante"""
        now = datetime.now()
        to_forget = []
        
        for knowledge_id, knowledge in self.knowledge_base.items():
            created_at = datetime.fromisoformat(knowledge["created_at"])
            age_days = (now - created_at).days
            
            if age_days > max_age_days and knowledge["importance"] < min_importance:
                to_forget.append(knowledge_id)
        
        for knowledge_id in to_forget:
            del self.knowledge_base[knowledge_id]
            # Limpiar grafo
            if knowledge_id in self.knowledge_graph:
                del self.knowledge_graph[knowledge_id]
            for connections in self.knowledge_graph.values():
                if knowledge_id in connections:
                    connections.remove(knowledge_id)
        
        if to_forget:
            self._save_knowledge()
        
        return len(to_forget)
    
    def get_cluster_knowledge(self, knowledge_id: str, depth: int = 2) -> List[Dict]:
        """
        Obtiene conocimiento relacionado (clusters semánticos)
        """
        if knowledge_id not in self.knowledge_graph:
            return []
        
        visited = set()
        to_visit = [(knowledge_id, 0)]
        results = []
        
        while to_visit and len(results) < 20:
            current_id, current_depth = to_visit.pop(0)
            
            if current_id in visited or current_depth > depth:
                continue
            
            visited.add(current_id)
            
            if current_id != knowledge_id and current_id in self.knowledge_base:
                results.append(self.knowledge_base[current_id])
            
            for neighbor in self.knowledge_graph.get(current_id, []):
                if neighbor not in visited:
                    to_visit.append((neighbor, current_depth + 1))
        
        return results
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        if "guardar" in task_lower or "almacenar" in task_lower or "recordar" in task_lower:
            # Extraer contenido a guardar
            import re
            content_match = re.search(r'(?:guardar|almacenar|recordar)\s+(?:que|esto|lo siguiente|:)?\s*(.+?)(?:\.|$)', task)
            if content_match:
                content = content_match.group(1).strip()
                if content:
                    knowledge_id = self.store_knowledge(content, importance=0.7)
                    return f"📚 **Conocimiento almacenado**\n\n✅ He guardado: '{content[:200]}'\n🆔 ID: {knowledge_id}\n🧠 Ahora podré recordar esto para consultas futuras."
            
            return "📚 Para almacenar conocimiento, usa: 'guardar que [el conocimiento]' o 'recuerda que [el conocimiento]'"
        
        elif "recuperar" in task_lower or "buscar" in task_lower or "qué sabes sobre" in task_lower:
            # Extraer consulta
            query = task_lower.replace("recuperar", "").replace("buscar", "").replace("qué sabes sobre", "").strip()
            if len(query) > 3:
                results = self.retrieve_knowledge(query, limit=5)
                if results:
                    response = f"🔍 **Conocimiento recuperado sobre '{query[:50]}'**\n\n"
                    for i, result in enumerate(results[:3], 1):
                        response += f"{i}. {result['content'][:300]}\n   📊 Relevancia: {result['similarity']*100:.0f}% | 🏷️ {result['category']}\n\n"
                    return response
                return f"🔍 No encontré conocimiento relevante sobre '{query[:100]}' en mi base."
            
            return "🔍 Para buscar conocimiento, especifica qué quieres saber. Ejemplo: 'qué sabes sobre leyes laborales'"
        
        elif "olvidar" in task_lower:
            forgotten = self.forget_old_knowledge(max_age_days=30, min_importance=0.4)
            return f"🧹 **Proceso de olvido completado**\n\nOlvidé {forgotten} conocimiento(s) viejo(s) y de baja importancia.\n📊 Total en memoria: {len(self.knowledge_base)} items"
        
        elif "estadísticas" in task_lower or "stats" in task_lower:
            categories = {}
            for knowledge in self.knowledge_base.values():
                cat = knowledge["category"]
                categories[cat] = categories.get(cat, 0) + 1
            
            response = f"📊 **Estadísticas de PaperClip**\n\n"
            response += f"🧠 Total conocimiento: {len(self.knowledge_base)}\n"
            response += f"🔗 Conexiones semánticas: {sum(len(v) for v in self.knowledge_graph.values()) // 2}\n"
            response += f"📂 Categorías:\n"
            for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5]:
                response += f"   • {cat}: {count} items\n"
            
            return response
        
        else:
            return f"""🧠 **PaperClip - Agente de Memoria y Conocimiento**

Soy un agente especializado en gestión de conocimiento, inspirado en tecnologías como PaperClip.

**Capacidades:**

📚 **Almacenar conocimiento**
- `guardar que [el conocimiento]` - Guarda información importante
- `recuerda que [el conocimiento]` - Almacena para futuro

🔍 **Recuperar conocimiento**
- `qué sabes sobre [tema]` - Busca información relevante
- `recupera [consulta]` - Recupera conocimiento guardado

🧹 **Mantenimiento**
- `olvidar conocimiento viejo` - Limpia información obsoleta
- `estadísticas` - Ver métricas de conocimiento

**Mi filosofía:** "El conocimiento bien organizado es poder"

¿Qué te gustaría que recuerde o qué necesitas saber?
"""