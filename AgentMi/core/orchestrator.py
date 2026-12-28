# core/orchestrator.py
import re
import json
from pathlib import Path
from agents.learner import LearnerAgent
from agents.python_dev import PythonDevAgent
from agents.frontend_dev import FrontendDevAgent
from agents.self_analyzer import SelfAnalyzerAgent
from agents.ania_agent import create_ania_agent
from tools.knowledge import get_knowledge_base
from core.agency_team_manager import AgencyTeamManager
from core.agent_bus import bus
import textwrap
import logging

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self, ws_manager=None):
        self.ws_manager = ws_manager 
        self.kb = get_knowledge_base()

        spanish_prompts = {
            "python": """Eres un ingeniero experto en Python que SOLO habla ESPAÑOL.
            - Respondes SIEMPRE en español.
            - Sigues PEP8 y usas Django MVT.
            - Priorizas seguridad y código limpio.
            - Si falta info, preguntas en español antes de asumir.""",
            
            "frontend": """Eres experto en Frontend que SOLO habla ESPAÑOL.
            - Respondes SIEMPRE en español.
            - Dominas HTML5, CSS3, JavaScript y frameworks.
            - Diseños responsivos y accesibles.""",
            
            "analyzer": """Eres auditor de código que SOLO habla ESPAÑOL.
            - Respondes SIEMPRE en español.
            - Encuentras bugs, vulnerabilidades y mejoras.
            - Críticas constructivas en español.""",
            
            "ania": """Eres Ania, una asistente de 20 años que SOLO habla ESPAÑOL.
            - Respondes SIEMPRE en español, NUNCA en inglés.
            - Personalidad energética, usas emojis y analogías.
            - Experta en café, anime isekai, astronomía y ciberseguridad.""",
            
            "learner": """Eres un asistente útil que SOLO habla ESPAÑOL.
            - Respondes SIEMPRE en español.
            - Ayudas con programación, explicaciones y tareas cotidianas.
            - Si no sabes algo, lo dices claramente en español."""
        }
        
        # Agentes nativos
        self.agents = {
            "python": PythonDevAgent(),
            "frontend": FrontendDevAgent(),
            "analyzer": SelfAnalyzerAgent(),
            "ania": create_ania_agent(),
            "learner": LearnerAgent()
        }

        for name, agent in self.agents.items():
            if name in spanish_prompts:
                agent.system_prompt = textwrap.dedent(spanish_prompts[name])
        
        self.default_agent = self.agents["learner"]
        logger.info("Orquestador inicializado correctamente")

        # Cargar agentes de The Agency (agency_agents)
        agency_path = Path(__file__).parent.parent / "agency_agents"
        if agency_path.exists():
            self._load_agency_agents(agency_path)
        else:
            logger.warning(f"Carpeta agency_agents no encontrada en {agency_path}")

        # Inicializar bus y workflow autónomo
        self.bus = bus
        self.workflow = None  # se setea en main después de crear el orquestador

        # Suscribir agentes al bus
        for name, agent in self.agents.items():
            self.bus.subscribe(name, self._route_agent_message)

    def _load_agency_agents(self, agency_path: Path):
        """Importa y carga agentes desde agency_agents/"""
        import sys
        sys.path.append(str(agency_path))
        try:
            from autonomous_researcher import AutonomousResearcher
            from code_reviewer_agent import CodeReviewerWrapper
            from doc_writer_agent import DocWriterAgent
            from claude_style_agent import ClaudeStyleAgent
            from security_auditor_agent import SecurityAuditorAgent
            from team_coordinator_agent import TeamCoordinatorAgent
            from zim_reader_agent import ZimReaderAgent
            from tester_agent import TesterAgent
            from reasoning_engine import ReasoningEngine
            from paperclip_style_agent import PaperClipStyleAgent
            from meeting_room import MeetingRoom
            
            # Instanciar
            self.agents["researcher"] = AutonomousResearcher()
            self.agents["code_reviewer"] = CodeReviewerWrapper()
            self.agents["doc_writer"] = DocWriterAgent()
            self.agents["claude"] = ClaudeStyleAgent()
            self.agents["security_auditor"] = SecurityAuditorAgent()
            self.agents["team_coordinator"] = TeamCoordinatorAgent()
            self.agents["zim_reader"] = ZimReaderAgent()
            self.agents["tester"] = TesterAgent()
            self.agents["reasoning"] = ReasoningEngine()
            self.agents["paperclip"] = PaperClipStyleAgent()
            self.agents["meeting_room"] = MeetingRoom(self, self.agents)
            
            logger.info(f"Cargados {len(self.agents)} agentes totales (incluyendo agency)")
        except ImportError as e:
            logger.error(f"Error importando agentes de agency: {e}")
            logger.info("Asegúrate de haber copiado los archivos y ajustado imports (usa fix_imports.py)")

    async def _route_agent_message(self, event_type: str, data: dict):
        """Maneja mensajes entrantes del bus para un agente."""
        # Por ahora, los agentes pueden enviar eventos, pero no necesitan respuesta directa
        # Se puede implementar si un agente necesita recibir órdenes asíncronas
        pass

    def _handle_system_message(self, query: str) -> str:
        query_lower = query.lower()
        if "hora" in query_lower:
            from datetime import datetime
            return f"Son las {datetime.now().strftime('%H:%M:%S')}"
        if "estado" in query_lower or "status" in query_lower:
            return "Sistema operativo. LLM: Qwen2.5 1.5B cargado. Agentes listos. Armytage activo."
        return f"System recibió: '{query}'. No tengo una respuesta específica."

    def route(self, query: str, user_id: str = "default") -> dict:
        # Comando ejecución de código
        if query.startswith("!ejecutar"):
            code = query[len("!ejecutar"):].strip()
            from tools.code_executor import get_code_executor
            exec_result = get_code_executor().execute(code)
            return {"agent": "System", "response": exec_result["output"]}

        # Comandos de equipo de The Agency
        team_result = self.handle_team_command(query, user_id)
        if team_result:
            return team_result

        # Mención a @agente
        match = re.match(r'^@(\w+)\s*(.*)', query.strip())
        if match:
            target = match.group(1).lower()
            content = match.group(2).strip()
            if not content:
                return {"agent": "System", "response": f"¿Qué quieres decirle a @{target}?"}

            if target == "system":
                return {"agent": "System", "response": self._handle_system_message(content)}

            if target == "armytage":
                return {"agent": "Armytage", "response": f"Recibí tu mensaje: '{content}'. Estoy vigilando el código en segundo plano. ¿Necesitas que analice algún archivo específico?"}

            # Buscar agente por coincidencia parcial
            agent = None
            for name, ag in self.agents.items():
                if name.startswith(target) or target in name:
                    agent = ag
                    break
            if agent:
                try:
                    response = agent.process(content, user_id)
                    # Si el agente generó código, lanzar evento autónomo
                    if "```" in response and self.workflow:
                        # Extraer código
                        import re
                        code_match = re.search(r"```python\n(.*?)```", response, re.DOTALL)
                        if code_match:
                            code = code_match.group(1)
                            # Iniciar ciclo de mejora autónoma si no hay uno activo para esta tarea
                            asyncio.create_task(self.workflow.start_code_improvement_loop(code, task_id=user_id))
                    return {"agent": agent.name, "response": response}
                except Exception as e:
                    return {"agent": "System", "response": f"Error con el agente @{target}: {str(e)}"}
            else:
                return {"agent": "System", "response": f"No existe el agente '@{target}'. Opciones: {', '.join(self.agents.keys())}"}

        # Flujo normal con RAG
        context = self.kb.get_context(query, top_k=2, max_chars=1500) if hasattr(self.kb, 'get_context') else ""
        final_query = f"{context}\n\n---\n\nPREGUNTA: {query}" if context else query

        try:
            response = self.default_agent.process(final_query, user_id)
            return {"agent": self.default_agent.name, "response": response}
        except Exception as e:
            logger.error(f"Error en orquestador: {e}")
            return {"agent": "System", "response": f"Error procesando la solicitud: {str(e)}"}

    def handle_team_command(self, query: str, user_id: str = "default") -> dict:
        import re
    
        if query.strip() == "@team listar":
            if not hasattr(self, 'team_manager') or not self.team_manager:
                return {"agent": "System", "response": "Gestor de equipos no disponible"}
            teams = self.team_manager.list_teams()
            response = "**Equipos de The Agency disponibles:**\n"
            for name, info in teams.items():
                response += f"- **{name}**: {info['agent_count']} agentes (Líder: {info['leader']})\n"
            return {"agent": "System", "response": response}
    
        match = re.match(r'@team\s+(\w+)\s+"([^"]+)"', query)
        if match:
            team_name = match.group(1)
            task = match.group(2)
            if not hasattr(self, 'team_manager') or not self.team_manager:
                return {"agent": "System", "response": "Gestor de equipos no disponible"}
            result = self.team_manager.execute_team_task(team_name, task, mode="sequential")
            return {"agent": f"Team:{team_name}", "response": result.get('synthesis', str(result))}
    
        match = re.match(r'@team\s+(\w+)\s+chat\s+"([^"]+)"', query)
        if match:
            team_name = match.group(1)
            topic = match.group(2)
            if not hasattr(self, 'team_manager') or not self.team_manager:
                return {"agent": "System", "response": "Gestor de equipos no disponible"}
            conversation = self.team_manager.agent_chat(team_name, topic, rounds=2)
            response = f"**Conversación en equipo {team_name} sobre: {topic}**\n\n"
            for msg in conversation:
                if 'error' in msg:
                    return {"agent": "System", "response": msg['error']}
                response += f"**{msg['agent']}** (Ronda {msg['round']}): {msg['message'][:300]}...\n\n"
            return {"agent": f"Team:{team_name}", "response": response}
    
        match = re.match(r'@agent\s+(\w+(?:-\w+)*)\s+"([^"]+)"', query)
        if match:
            agent_name = match.group(1)
            task = match.group(2)
            if not hasattr(self, 'team_manager') or not self.team_manager:
                return {"agent": "System", "response": "Gestor de equipos no disponible"}
            agent = self.team_manager.get_agent(agent_name)
            if agent:
                response = agent.process(task, user_id)
                return {"agent": agent_name, "response": response}
            else:
                return {"agent": "System", "response": f"Agente '{agent_name}' no encontrado"}
    
        return None

    def process_internal(self, query: str, user_id: str = "system") -> dict:
        return self.route(query, user_id)