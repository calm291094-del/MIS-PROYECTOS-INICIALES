# AgentTrabajadores/memory_agent.py
"""
Agente Especializado en Memoria Multi-Nivel
Gestiona el sistema de memoria y aprendizaje continuo
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional

from agency_agents.base_agent import BaseAgent
from bases.multi_tier_memory import MultiTierMemory, MemoryTier


class MemoryAgent(BaseAgent):
    """
    Agente especializado en gestionar la memoria multi-nivel
    - Supervisa el aprendizaje continuo
    - Mantiene la coherencia de la memoria
    - Genera reportes de memoria
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["memorioso", "organizado", "analítico", "paciente", "preciso"],
            "gustos": ["organizar información", "recordar detalles", "ayudar a otros a recordar"],
            "frustraciones": ["información contradictoria", "recuerdos imprecisos"],
            "frase_celebre": "La memoria es el archivo del conocimiento",
            "especialidad": "Gestión de memoria y aprendizaje continuo"
        }
        super().__init__(name="MemoryManager", role="Gestor de Memoria Multi-Nivel", personality=personality)
        
        self.keywords = [
            "recordar", "olvidar", "memoria", "recuerdo", "aprender", "consolidar",
            "caliente", "frio", "archivar", "recuperar"
        ]
        
        # Sistema de memoria principal
        self.memory = MultiTierMemory("MemoryAgent")
        
        # Iniciar consolidación automática
        self.memory.start_auto_consolidation(interval_seconds=300)
        
        print(f"🧠 MemoryAgent inicializado con {self.memory.get_stats()['total_memories']} recuerdos")
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa comandos relacionados con la memoria"""
        task_lower = task.lower()
        user_id = (context or {}).get("user_id", "default")
        
        # Comandos para recordar algo
        if "recuerda que" in task_lower or "aprende que" in task_lower:
            # Extraer contenido a recordar
            import re
            content_match = re.search(r'(?:recuerda que|aprende que)\s+(.+?)(?:\.|$)', task_lower)
            if content_match:
                content = content_match.group(1).strip()
                importance = 0.6
                
                memory_id = self.memory.remember(
                    content=content,
                    user_id=user_id,
                    importance=importance,
                    tags=["user_taught"],
                    source_agent="user"
                )
                
                return f"🧠 **Recuerdo almacenado**\n\n✅ He guardado: '{content[:200]}'\n📚 Este conocimiento ahora está disponible para futuras conversaciones."
            
            return "📝 Para que recuerde algo, usa: 'recuerda que [lo que quieres que recuerde]'"
        
        # Comandos para recuperar memoria
        elif "qué recuerdas sobre" in task_lower or "qué sabes de" in task_lower:
            # Extraer tema
            topic = task_lower.replace("qué recuerdas sobre", "").replace("qué sabes de", "").strip()
            if len(topic) > 3:
                memories = self.memory.recall(topic, user_id=user_id, limit=5)
                if memories:
                    response = f"🧠 **Lo que recuerdo sobre '{topic[:50]}':**\n\n"
                    for i, mem in enumerate(memories[:3], 1):
                        heat_icon = "🔥" if mem.heat_score > 0.7 else "🟠" if mem.heat_score > 0.4 else "🧊"
                        response += f"{i}. {heat_icon} {mem.content[:250]}\n"
                        response += f"   *Confianza: {mem.heat_score*100:.0f}%*\n\n"
                    return response
                return f"🔍 No recuerdo información específica sobre '{topic[:100]}'"
            
            return "🤔 Especifica qué quieres saber: 'qué recuerdas sobre [tema]'"
        
        # Reporte de memoria
        elif "reporte memoria" in task_lower or "estado memoria" in task_lower:
            return self.memory.get_memory_report()
        
        # Limpiar memoria fría
        elif "limpiar memoria" in task_lower or "olvidar viejo" in task_lower:
            self.memory.auto_consolidate()
            stats = self.memory.get_stats()
            return f"🧹 **Limpieza de memoria completada**\n\n{stats['l1_count']} recuerdos activos | {stats['l2_count']} en medio plazo | {stats['l3_count']} consolidados"
        
        # Estadísticas
        elif "estadísticas memoria" in task_lower or "stats memoria" in task_lower:
            stats = self.memory.get_stats()
            return f"""
📊 **Estadísticas de Memoria Multi-Nivel**

| Nivel | Cantidad | Heat Promedio |
|-------|----------|---------------|
| 🔥 L1 (Corto plazo) | {stats['l1_count']} | {stats['avg_heat_l1']*100:.1f}% |
| 🟠 L2 (Medio plazo) | {stats['l2_count']} | {stats['avg_heat_l2']*100:.1f}% |
| 🧊 L3 (Largo plazo) | {stats['l3_count']} | {stats['avg_heat_l3']*100:.1f}% |

**Total recuerdos:** {stats['total_memories']}
**Tags únicas:** {stats['unique_tags']}
**Usuarios únicos:** {stats['unique_users']}
"""
        
        # Ayuda
        else:
            return f"""🧠 **Agente de Memoria Multi-Nivel**

Soy el gestor de memoria del sistema, basado en arquitectura NeuroCognitive.

**Comandos disponibles:**

📝 **Aprender/Recordar**
- `recuerda que [información]` - Almacena un nuevo recuerdo
- `aprende que [información]` - Sinónimo del anterior

🔍 **Recuperar**
- `qué recuerdas sobre [tema]` - Busca información relevante
- `qué sabes de [tema]` - Sinónimo del anterior

📊 **Gestión**
- `reporte memoria` - Muestra reporte completo del estado
- `estadísticas memoria` - Muestra métricas resumidas
- `limpiar memoria` - Elimina recuerdos fríos

**Cómo funciona:**
- 🔥 **L1 (Corto plazo)**: Contexto inmediato, hasta 50 items
- 🟠 **L2 (Medio plazo)**: Persistente, con decaimiento por tiempo
- 🧊 **L3 (Largo plazo)**: Consolidado, aprendizaje permanente

*Los recuerdos más usados se "calientan" y ascienden de nivel. Los que no se usan se "enfrian" y eventualmente se olvidan.*

¿Qué te gustaría que recuerde o qué necesitas saber?
"""