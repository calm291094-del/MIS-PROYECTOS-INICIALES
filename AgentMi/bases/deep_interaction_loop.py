# bases/deep_interaction_loop.py
import asyncio
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable
from enum import Enum

class InteractionState(Enum):
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    REFINING = "refining"
    COMPLETED = "completed"

class DeepInteractionLoop:
    """
    Agente con capacidad de interacción profunda (hasta 600 pasos)
    Basado en MiroThinker - escalado de interacción.
    """
    
    def __init__(self, ceo_agent, max_steps: int = 100):
        self.ceo = ceo_agent
        self.max_steps = max_steps
        self.step_count = 0
        self.tool_usage = []
        self.observations = []
        self.state = InteractionState.THINKING
        self.current_task = None
        self.tool_history = []
        
        # Herramientas disponibles
        self.tools = {
            "search": self._tool_search,
            "browse": self._tool_browse,
            "summarize": self._tool_summarize,
            "analyze": self._tool_analyze,
            "query_documents": self._tool_query_documents,
            "ask_agent": self._tool_ask_agent
        }
    
    async def execute_task(self, task: str, context: Dict = None) -> Dict[str, Any]:
        """
        Ejecuta una tarea con interacción profunda
        """
        self.current_task = task
        self.step_count = 0
        self.tool_usage = []
        self.observations = []
        self.tool_history = []
        self.state = InteractionState.THINKING
        
        print(f"🔄 [DeepInteraction] Iniciando ejecución de: {task[:100]}...")
        
        # Variables de estado
        current_info = {}
        hypothesis = task
        last_action_result = None
        
        while self.step_count < self.max_steps and self.state != InteractionState.COMPLETED:
            self.step_count += 1
            
            # 1. THINKING - Evaluar situación
            self.state = InteractionState.THINKING
            next_action = await self._reason_next_action(hypothesis, current_info, last_action_result)
            
            if next_action.get("type") == "completed":
                self.state = InteractionState.COMPLETED
                break
            
            # 2. ACTING - Ejecutar acción
            self.state = InteractionState.ACTING
            tool_name = next_action.get("tool")
            tool_params = next_action.get("params", {})
            
            if tool_name and tool_name in self.tools:
                action_start = datetime.now()
                tool_result = await self.tools[tool_name](tool_params, current_info)
                action_duration = (datetime.now() - action_start).total_seconds()
                
                self.tool_usage.append({
                    "step": self.step_count,
                    "tool": tool_name,
                    "params": tool_params,
                    "duration": action_duration,
                    "success": tool_result.get("success", False)
                })
                
                last_action_result = tool_result
                
                # 3. OBSERVING - Registrar observación
                self.state = InteractionState.OBSERVING
                observation = await self._make_observation(tool_result, hypothesis)
                self.observations.append(observation)
                
                # Actualizar información
                if tool_result.get("success"):
                    if "content" in tool_result:
                        current_info[tool_name] = tool_result["content"]
                    if "answer" in tool_result:
                        hypothesis = tool_result["answer"]
                
                print(f"   [{self.step_count}/{self.max_steps}] {tool_name} → {tool_result.get('summary', 'OK')[:50]}")
            else:
                # No hay acción válida - tal vez completado
                self.state = InteractionState.COMPLETED
                break
        
        # Generar respuesta final
        final_answer = await self._synthesize_answer(task, self.observations, self.tool_usage)
        
        return {
            "task": task,
            "answer": final_answer,
            "total_steps": self.step_count,
            "tools_used": len(set(u["tool"] for u in self.tool_usage)),
            "total_calls": len(self.tool_usage),
            "success_rate": sum(1 for u in self.tool_usage if u.get("success")) / max(len(self.tool_usage), 1),
            "observations": self.observations[-5:]  # últimas 5
        }
    
    async def _reason_next_action(self, hypothesis: str, current_info: Dict, last_result: Any) -> Dict:
        """Razona cuál es la siguiente acción (simulado - se puede expandir con LLM)"""
        
        # Lógica de decisión simple basada en el estado
        if not current_info:
            # Primera acción - buscar información básica
            return {"type": "action", "tool": "search", "params": {"query": hypothesis}}
        
        if "search" in current_info and "analyze" not in current_info:
            # Ya tenemos información, ahora analizar
            return {"type": "action", "tool": "analyze", "params": {"data": current_info.get("search", "")[:500]}}
        
        if last_result and not last_result.get("success"):
            # Falló, intentar con query_documents
            return {"type": "action", "tool": "query_documents", "params": {"query": hypothesis}}
        
        # Si ya tenemos análisis, podemos completar
        if "analyze" in current_info:
            return {"type": "completed", "result": current_info["analyze"]}
        
        # Acción por defecto
        return {"type": "action", "tool": "query_documents", "params": {"query": hypothesis}}
    
    async def _make_observation(self, tool_result: Dict, hypothesis: str) -> str:
        """Convierte resultado de herramienta en observación"""
        if tool_result.get("success"):
            content = tool_result.get("content", tool_result.get("answer", "Información obtenida"))
            return f"Observación: {content[:150]}"
        else:
            return f"Observación: No se pudo obtener información - {tool_result.get('error', 'error desconocido')}"
    
    async def _synthesize_answer(self, task: str, observations: List[str], tool_usage: List[Dict]) -> str:
        """Sintetiza la respuesta final basada en todas las observaciones"""
        if not observations:
            return f"No pude obtener suficiente información para responder a: {task}"
        
        # Extraer información más relevante
        relevant_obs = []
        for obs in observations:
            if "Ley" in obs or "Código" in obs or "artículo" in obs.lower():
                relevant_obs.insert(0, obs)  # priorizar leyes cubanas
            else:
                relevant_obs.append(obs)
        
        answer = f"🔍 **Investigación completada**\n"
        answer += f"   Pasos realizados: {len(tool_usage)}\n"
        answer += f"   Herramientas utilizadas: {', '.join(set(u['tool'] for u in tool_usage))}\n\n"
        answer += f"**Respuesta:**\n"
        
        for obs in relevant_obs[:3]:
            answer += f"• {obs}\n"
        
        return answer
    
    # Implementación de herramientas
    async def _tool_search(self, params: Dict, context: Dict) -> Dict:
        """Busca en documentos"""
        query = params.get("query", "")
        from bases.dynamic_rag_agent import DynamicRAGAgent
        rag = DynamicRAGAgent()
        results = await rag.smart_retrieve(query)
        
        if results["results"]:
            return {
                "success": True,
                "content": results["results"][0]["content"],
                "summary": f"Encontrado en {results['results'][0]['file']}"
            }
        return {"success": False, "error": "No se encontraron resultados"}
    
    async def _tool_analyze(self, params: Dict, context: Dict) -> Dict:
        """Analiza datos"""
        data = params.get("data", "")
        if len(data) > 10:
            return {
                "success": True,
                "content": f"Análisis completado. Extrayendo información clave: {data[:200]}...",
                "answer": data[:300]
            }
        return {"success": False, "error": "Datos insuficientes para analizar"}
    
    async def _tool_query_documents(self, params: Dict, context: Dict) -> Dict:
        """Consulta documentos directamente"""
        from bases.document_processor import DocumentProcessor
        from bases.adaptive_memory import AdaptiveMemory
        
        query = params.get("query", "")
        doc_proc = DocumentProcessor()
        
        # Buscar en documentos
        docs_folder = Path("./documentos")
        results = []
        
        if docs_folder.exists():
            for file_path in docs_folder.glob("*"):
                if file_path.suffix.lower() in ['.txt', '.md']:
                    try:
                        text = file_path.read_text(encoding='utf-8', errors='ignore')
                        if query.lower() in text.lower():
                            results.append({"file": file_path.name, "content": text[:500]})
                    except:
                        continue
        
        if results:
            return {
                "success": True,
                "content": results[0]["content"],
                "summary": f"Encontrado en {results[0]['file']}"
            }
        return {"success": False, "error": f"No se encontró '{query}' en documentos"}
    
    async def _tool_ask_agent(self, params: Dict, context: Dict) -> Dict:
        """Consulta a otro agente del sistema"""
        agent_name = params.get("agent", "CEO")
        question = params.get("question", "")
        
        if agent_name in self.ceo.subordinates:
            agent = self.ceo.subordinates[agent_name]
            try:
                response = await agent.process_task(question)
                return {
                    "success": True,
                    "content": response,
                    "summary": f"{agent_name} respondió"
                }
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": f"Agente {agent_name} no encontrado"}
    
    async def _tool_browse(self, params: Dict, context: Dict) -> Dict:
        """Navegación (simulada)"""
        # Para implementación local, simular
        return {"success": True, "content": "Contenido navegado", "summary": "OK"}
    
    async def _tool_summarize(self, params: Dict, context: Dict) -> Dict:
        """Resumir contenido"""
        content = params.get("content", "")
        if len(content) > 100:
            summary = content[:200] + "..." if len(content) > 200 else content
            return {"success": True, "content": summary, "answer": summary}
        return {"success": False, "error": "Contenido muy corto para resumir"}