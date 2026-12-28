# skills/skill_orchestrator.py
"""
Orquestador Multi-Agente para PaperClip, Claude y otros frameworks.
Coordina agentes especializados: análisis, ejecución, monitoreo, reportes.
"""

import asyncio
import concurrent.futures
from typing import Dict, List, Any, Callable
from datetime import datetime
import json
import threading
from queue import Queue
from .skill_utils import guardar_json, cargar_json, fecha_actual

class AgentOrchestrator:
    """Orquestador de agentes multi-funcional"""
    
    def __init__(self):
        self.agents = {}
        self.task_queue = Queue()
        self.results = {}
        self.thread_pool = concurrent.futures.ThreadPoolExecutor(max_workers=10)
        
    def register_agent(self, name: str, handler: Callable, capabilities: List[str]):
        """Registra un agente con sus capacidades"""
        self.agents[name] = {
            "handler": handler,
            "capabilities": capabilities,
            "tasks_completed": 0,
            "avg_response_time": 0
        }
        
    async def dispatch_task(self, task: str, agent_type: str = None) -> Dict:
        """Despacha una tarea al agente apropiado"""
        # Seleccionar agente basado en capacidades
        if agent_type and agent_type in self.agents:
            selected_agent = agent_type
        else:
            # Búsqueda inteligente del mejor agente
            best_agent = None
            best_score = 0
            for agent_name, agent_info in self.agents.items():
                score = sum(1 for cap in agent_info["capabilities"] if cap.lower() in task.lower())
                if score > best_score:
                    best_score = score
                    best_agent = agent_name
            
            if not best_agent:
                return {"error": "No hay agente disponible para esta tarea"}
            selected_agent = best_agent
        
        # Ejecutar tarea
        start_time = datetime.now()
        try:
            result = await self._run_agent(selected_agent, task)
            elapsed = (datetime.now() - start_time).total_seconds()
            
            # Actualizar métricas
            self.agents[selected_agent]["tasks_completed"] += 1
            old_avg = self.agents[selected_agent]["avg_response_time"]
            new_count = self.agents[selected_agent]["tasks_completed"]
            self.agents[selected_agent]["avg_response_time"] = (old_avg * (new_count-1) + elapsed) / new_count
            
            return {
                "agent": selected_agent,
                "result": result,
                "time": elapsed,
                "timestamp": fecha_actual()
            }
        except Exception as e:
            return {"error": str(e), "agent": selected_agent}
    
    async def _run_agent(self, agent_name: str, task: str):
        """Ejecuta un agente específico"""
        # Ejecutar en hilo separado para no bloquear
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            self.thread_pool, 
            self.agents[agent_name]["handler"], 
            task
        )
        return result
    
    def parallel_execution(self, tasks: List[Dict]) -> List[Dict]:
        """Ejecuta múltiples tareas en paralelo"""
        results = []
        
        def execute_single(task_info):
            agent = task_info.get("agent")
            task = task_info.get("task")
            # Ejecución síncrona para parallel
            if agent and agent in self.agents:
                return self.agents[agent]["handler"](task)
            return None
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(execute_single, task) for task in tasks]
            for future in concurrent.futures.as_completed(futures):
                results.append(future.result())
        
        return results

# Instancia global
orchestrator = AgentOrchestrator()

def orchestrator_command(mensaje: str) -> str:
    """Comandos del orquestador multi-agente"""
    
    if mensaje.startswith("orquestador registrar agente"):
        # Registrar nuevo agente dinámicamente
        partes = mensaje.split()
        if len(partes) >= 4:
            nombre = partes[3]
            capacidades = partes[4:] if len(partes) > 4 else ["general"]
            # Handler por defecto
            def default_handler(msg): return f"Agente {nombre} procesó: {msg}"
            orchestrator.register_agent(nombre, default_handler, capacidades)
            return f"✅ Agente '{nombre}' registrado con capacidades: {capacidades}"
    
    if mensaje.startswith("orquestador ejecutar"):
        tarea = mensaje.replace("orquestador ejecutar", "").strip()
        # Ejecutar asíncrono
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        result = loop.run_until_complete(orchestrator.dispatch_task(tarea))
        return f"🎯 **Resultado del Orquestador**\nAgente: {result.get('agent')}\nTiempo: {result.get('time', 0):.2f}s\nResultado: {result.get('result')}"
    
    if mensaje == "orquestador estado":
        # Estado de todos los agentes
        resp = "🤖 **ESTADO DE AGENTES**\n\n"
        for name, info in orchestrator.agents.items():
            resp += f"**{name}**\n"
            resp += f"  Capacidades: {', '.join(info['capabilities'])}\n"
            resp += f"  Tareas completadas: {info['tasks_completed']}\n"
            resp += f"  Tiempo promedio: {info['avg_response_time']:.2f}s\n\n"
        return resp
    
    if mensaje == "orquestador paralelo ejemplo":
        # Demostración de ejecución paralela
        tasks = [
            {"agent": "inventario", "task": "listar"},
            {"agent": "nomina", "task": "calcula nómina salario 5000"},
            {"agent": "recordatorio", "task": "lista recordatorios"}
        ]
        results = orchestrator.parallel_execution(tasks)
        resp = "⚡ **Ejecución Paralela**\n"
        for i, r in enumerate(results):
            resp += f"Tarea {i+1}: {str(r)[:100]}...\n"
        return resp
    
    return """
🤖 **ORQUESTADOR MULTI-AGENTE**

Comandos:
• `orquestador registrar agente [nombre] [capacidades...]`
• `orquestador ejecutar [tarea]` - Ejecuta con mejor agente
• `orquestador estado` - Ver todos los agentes registrados
• `orquestador paralelo ejemplo` - Demo de ejecución paralela

Arquitectura compatible con PaperClip, Claude, AutoGPT, LangChain
"""

skill_orchestrator = orchestrator_command