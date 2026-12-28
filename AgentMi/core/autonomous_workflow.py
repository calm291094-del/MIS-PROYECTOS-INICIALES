# core/autonomous_workflow.py
import asyncio
import logging
import re
from typing import Optional, Dict, Any, List

from core.agent_bus import bus

logger = logging.getLogger(__name__)

class AutonomousWorkflow:
    def __init__(self, orchestrator):
        self.orch = orchestrator
        self.active_iterations = {}
        # Registrar handlers automáticamente
        bus.subscribe("code_ready", self.on_code_ready)
        bus.subscribe("code_needs_fix", self.on_code_needs_fix)
        logger.info("Workflow autónomo inicializado")

    async def start_code_improvement_loop(self, initial_code: str, task_id: str = "default"):
        """Inicia un ciclo de mejora continua de código."""
        self.active_iterations[task_id] = {
            "code": initial_code,
            "iteration": 0,
            "history": []
        }
        await bus.publish("code_ready", {
            "code": initial_code,
            "task_id": task_id,
            "iteration": 0
        })
        logger.info(f"Ciclo de mejora iniciado para tarea {task_id}")

    async def on_code_ready(self, event_type: str, data: dict):
        """Handler para evento code_ready - envía a revisión."""
        task_id = data.get("task_id")
        code = data.get("code")
        iteration = data.get("iteration", 0)
        logger.info(f"Code ready (iter {iteration}) para tarea {task_id}")

        # Buscar revisor
        reviewer = self.orch.agents.get("code_reviewer")
        if not reviewer:
            logger.warning("No hay code_reviewer disponible")
            return

        # Realizar revisión
        try:
            if hasattr(reviewer, 'review_code'):
                if asyncio.iscoroutinefunction(reviewer.review_code):
                    review_result = await reviewer.review_code(code)
                else:
                    review_result = reviewer.review_code(code)
            else:
                logger.error("reviewer no tiene método review_code")
                return
        except Exception as e:
            logger.error(f"Error en review: {e}")
            return

        issues = review_result.get("issues", [])
        if issues:
            await bus.publish("code_needs_fix", {
                "code": code,
                "issues": issues,
                "task_id": task_id,
                "iteration": iteration
            })
        else:
            logger.info(f"Código final alcanzado en iteración {iteration}")
            if self.orch.ws_manager:
                await self.orch.ws_manager.broadcast({
                    "type": "code_final",
                    "task_id": task_id,
                    "code": code,
                    "message": f"✅ Código mejorado tras {iteration} iteraciones"
                })
            if task_id in self.active_iterations:
                del self.active_iterations[task_id]

    async def on_code_needs_fix(self, event_type: str, data: dict):
        """Handler para code_needs_fix - intenta corregir el código."""
        code = data["code"]
        issues = data["issues"]
        task_id = data["task_id"]
        iteration = data["iteration"]

        # Buscar agente que pueda corregir
        fixer = self.orch.agents.get("claude")
        if not fixer:
            fixer = self.orch.agents.get("python")
        if not fixer:
            logger.warning("No hay agente para corregir código")
            return

        # Construir prompt
        issues_text = "\n".join([f"- {i.get('message', str(i))}" for i in issues[:5]])
        prompt = f"""El siguiente código tiene problemas. Corrígelo.

Código original:
{code}

Problemas:
{issues_text}

Devuelve SOLO el código corregido, sin explicaciones.
"""

        # Intentar corregir
        try:
            if hasattr(fixer, 'process'):
                if asyncio.iscoroutinefunction(fixer.process):
                    response = await fixer.process(prompt)
                else:
                    response = fixer.process(prompt)
            elif hasattr(fixer, 'process_task'):
                if asyncio.iscoroutinefunction(fixer.process_task):
                    response = await fixer.process_task(prompt)
                else:
                    response = fixer.process_task(prompt)
            else:
                return

            # Extraer código corregido
            fixed_code = self._extract_code(response)
            if fixed_code and fixed_code != code:
                await bus.publish("code_ready", {
                    "code": fixed_code,
                    "task_id": task_id,
                    "iteration": iteration + 1
                })
        except Exception as e:
            logger.error(f"Error al corregir: {e}")

    def _extract_code(self, text: str) -> Optional[str]:
        """Extrae código Python de una respuesta."""
        if not text:
            return None
        
        # Buscar bloque de código python
        match = re.search(r"```python\n(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # Buscar bloque genérico
        match = re.search(r"```\n(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # Si no hay bloque, buscar líneas que parezcan código
        lines = text.split('\n')
        code_lines = []
        for line in lines:
            if line.strip().startswith(('def ', 'class ', 'import ', 'from ')):
                code_lines.append(line)
            elif code_lines and line.strip():
                code_lines.append(line)
            elif code_lines and not line.strip():
                break
        
        if code_lines:
            return '\n'.join(code_lines).strip()
        
        return None