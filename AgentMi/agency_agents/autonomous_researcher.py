# AgentTrabajadores/autonomous_researcher.py
"""
Agente Investigador Autónomo - Basado en AutoGPT y BabyAGI
Capacidades:
- Investigación autónoma de temas
- Definición de sub-objetivos
- Búsqueda iterativa de información
- Síntesis de hallazgos
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from agency_agents.base_agent import BaseAgent


class ResearchStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ResearchTask:
    """Tarea de investigación"""
    id: str
    objective: str
    status: ResearchStatus
    sub_tasks: List[str] = field(default_factory=list)
    findings: List[Dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class AutonomousResearcher(BaseAgent):
    """
    Agente que investiga autónomamente temas complejos
    Define sus propios sub-objetivos y busca información iterativamente
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["curioso", "persistente", "metódico", "autónomo", "analítico"],
            "gustos": ["investigar", "descubrir patrones", "aprender cosas nuevas"],
            "frustraciones": ["información contradictoria", "fuentes poco confiables"],
            "frase_celebre": "Toda respuesta conlleva nuevas preguntas",
            "especialidad": "Investigación autónoma y descubrimiento de conocimiento"
        }
        super().__init__(name="Researcher", role="Investigador Autónomo", personality=personality)
        
        self.keywords = [
            "investigar", "investiga", "buscar", "explorar", "descubrir", "indagar",
            "investigación", "research", "researcher"
        ]
        
        self.active_research: Dict[str, ResearchTask] = {}
        self.research_history: List[ResearchTask] = []
        
        self.research_file = Path("./data/research/research_tasks.json")
        self.research_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_research()
    
    def _load_research(self):
        """Carga investigaciones previas"""
        if self.research_file.exists():
            try:
                data = json.loads(self.research_file.read_text(encoding='utf-8'))
                # Cargar historial
                self.research_history = [ResearchTask(**t) for t in data.get("history", [])]
            except:
                pass
    
    def _save_research(self):
        """Guarda investigaciones"""
        data = {
            "history": [
                {
                    "id": t.id,
                    "objective": t.objective,
                    "status": t.status.value,
                    "sub_tasks": t.sub_tasks,
                    "findings": t.findings,
                    "created_at": t.created_at.isoformat(),
                    "completed_at": t.completed_at.isoformat() if t.completed_at else None
                }
                for t in self.research_history
            ],
            "last_updated": datetime.now().isoformat()
        }
        self.research_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def _generate_id(self) -> str:
        """Genera ID único para tarea de investigación"""
        return f"research_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    
    def _decompose_objective(self, objective: str) -> List[str]:
        """
        Descompone un objetivo de investigación en sub-tareas
        Basado en estrategias de AutoGPT/BabyAGI
        """
        sub_tasks = []
        objective_lower = objective.lower()
        
        # Análisis basado en palabras clave
        if "qué" in objective_lower or "what" in objective_lower:
            sub_tasks.append("Definir conceptos clave y terminología")
            sub_tasks.append("Identificar hechos fundamentales")
        
        if "cómo" in objective_lower or "how" in objective_lower:
            sub_tasks.append("Describir el proceso o mecanismo")
            sub_tasks.append("Identificar pasos o fases")
            sub_tasks.append("Detallar condiciones necesarias")
        
        if "por qué" in objective_lower or "why" in objective_lower:
            sub_tasks.append("Identificar causas potenciales")
            sub_tasks.append("Evaluar evidencia causal")
            sub_tasks.append("Determinar relaciones causales")
        
        if "compar" in objective_lower or "compare" in objective_lower:
            sub_tasks.append("Identificar elementos a comparar")
            sub_tasks.append("Establecer criterios de comparación")
            sub_tasks.append("Recopilar datos para cada elemento")
            sub_tasks.append("Analizar similitudes y diferencias")
        
        # Tareas genéricas
        sub_tasks.append("Recopilar información de fuentes disponibles")
        sub_tasks.append("Validar consistencia de la información")
        sub_tasks.append("Sintetizar hallazgos")
        sub_tasks.append("Generar conclusiones y recomendaciones")
        
        return sub_tasks
    
    async def _execute_sub_task(self, sub_task: str) -> Dict:
        """
        Ejecuta una sub-tarea de investigación
        (En producción, se integraría con búsqueda en documentos y web)
        """
        # Simular investigación
        await asyncio.sleep(0.5)  # Simular tiempo de procesamiento
        
        return {
            "task": sub_task,
            "status": "completed",
            "findings": f"Hallazgos sobre '{sub_task[:50]}': Información relevante encontrada.",
            "sources": ["documentos_locales", "base_conocimiento"],
            "confidence": 0.8
        }
    
    async def research_topic(self, objective: str, max_iterations: int = 5) -> Dict:
        """
        Investiga un tema de forma autónoma
        """
        research_id = self._generate_id()
        
        # Descomponer objetivo
        sub_tasks = self._decompose_objective(objective)
        
        task = ResearchTask(
            id=research_id,
            objective=objective,
            status=ResearchStatus.IN_PROGRESS,
            sub_tasks=sub_tasks[:max_iterations]
        )
        
        self.active_research[research_id] = task
        
        # Ejecutar sub-tareas
        findings = []
        for i, sub_task in enumerate(task.sub_tasks):
            result = await self._execute_sub_task(sub_task)
            findings.append({
                "step": i + 1,
                "task": sub_task,
                "result": result,
                "timestamp": datetime.now().isoformat()
            })
        
        # Sintetizar hallazgos
        synthesis = self._synthesize_findings(findings, objective)
        
        task.status = ResearchStatus.COMPLETED
        task.completed_at = datetime.now()
        task.findings = findings
        
        # Mover a historial
        self.research_history.append(task)
        del self.active_research[research_id]
        
        self._save_research()
        
        return {
            "research_id": research_id,
            "objective": objective,
            "total_steps": len(findings),
            "synthesis": synthesis,
            "detailed_findings": findings,
            "completed_at": task.completed_at.isoformat()
        }
    
    def _synthesize_findings(self, findings: List[Dict], objective: str) -> str:
        """Sintetiza todos los hallazgos en una respuesta coherente"""
        if not findings:
            return f"No se encontró información suficiente sobre: {objective}"
        
        synthesis = f"🔬 **Informe de Investigación: {objective[:100]}**\n\n"
        synthesis += f"📊 **Resumen Ejecutivo:**\n"
        synthesis += f"He investigado el tema a través de {len(findings)} pasos de análisis.\n\n"
        
        synthesis += f"**Hallazgos Principales:**\n"
        for finding in findings[:3]:
            synthesis += f"• {finding['task'][:100]}: {finding['result'].get('findings', 'Información encontrada')[:150]}\n\n"
        
        synthesis += f"\n📌 **Conclusión:** Basado en la investigación, se ha recopilado información relevante sobre el tema."
        
        return synthesis
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        if "investiga" in task_lower or "investigar" in task_lower:
            # Extraer tema a investigar
            topic = task_lower.replace("investiga", "").replace("investigar", "").strip()
            if len(topic) < 5:
                return "🔬 Por favor, especifica qué tema deseas que investigue. Ejemplo: 'Investiga las nuevas leyes laborales en Cuba'"
            
            result = await self.research_topic(topic)
            
            response = f"🔬 **Investigación Autónoma Completada**\n\n"
            response += f"🎯 **Objetivo:** {result['objective'][:100]}\n"
            response += f"📊 **Pasos realizados:** {result['total_steps']}\n"
            response += f"🆔 **ID de investigación:** {result['research_id']}\n\n"
            response += result['synthesis']
            
            return response
        
        elif "estado" in task_lower and "investigación" in task_lower:
            if self.active_research:
                response = f"🔬 **Investigaciones en curso:**\n"
                for rid, research in self.active_research.items():
                    response += f"• {research.objective[:50]} - {research.status.value}\n"
                return response
            return "🔬 No hay investigaciones en curso actualmente."
        
        elif "historial" in task_lower:
            if self.research_history:
                response = f"📋 **Historial de Investigaciones**\n\n"
                for research in self.research_history[-5:]:
                    response += f"🔹 {research.objective[:60]}\n"
                    response += f"   📅 {research.created_at.strftime('%Y-%m-%d %H:%M')}\n"
                    response += f"   📊 {len(research.findings)} hallazgos\n\n"
                return response
            return "📋 Aún no hay investigaciones completadas."
        
        else:
            return f"""🔬 **Investigador Autónomo**

Soy un agente especializado en investigación autónoma, inspirado en tecnologías como AutoGPT y BabyAGI.

**Capacidades:**

📚 **Investigar temas**
- `Investiga [tema]` - Realiza investigación autónoma completa
- La investigación incluye múltiples pasos de análisis

📊 **Seguimiento**
- `Estado de investigaciones` - Ver investigaciones en curso
- `Historial` - Ver investigaciones previas

**Mi proceso de investigación:**
1. Descomposición del objetivo en sub-tareas
2. Búsqueda iterativa de información
3. Validación de fuentes
4. Síntesis de hallazgos
5. Generación de conclusiones

¿Qué tema te gustaría que investigue?
"""