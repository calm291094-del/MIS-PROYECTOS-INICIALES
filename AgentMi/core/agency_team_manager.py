# core/agency_team_manager.py
from pathlib import Path
from typing import Dict, Any, Optional
from agents.agency_wrapper import load_agency_agents
from core.agent_team import AgentTeam
import logging

logger = logging.getLogger(__name__)


class AgencyTeamManager:
    """
    Gestor central de equipos de agentes de The Agency.
    Permite crear, coordinar y consultar equipos especializados.
    """
    
    def __init__(self, agency_root: Path):
        self.agency_root = agency_root
        self.all_agents = load_agency_agents(agency_root)
        self.teams: Dict[str, AgentTeam] = {}
        
        # Crear equipos predefinidos
        self._init_predefined_teams()
    
    def _init_predefined_teams(self):
        """Crea los equipos recomendados para tu proyecto."""
        
        # Equipo 1: Desarrollo Core
        engineering_agents = {
            name: self.all_agents[name] 
            for name in ['frontend-developer', 'backend-architect', 'code-reviewer', 
                        'devops-automator', 'security-engineer']
            if name in self.all_agents
        }
        if engineering_agents:
            self.teams["engineering"] = AgentTeam(
                name="Engineering Team",
                agents=engineering_agents,
                leader_name="backend-architect"
            )
            logger.info(f"✅ Equipo Engineering creado con {len(engineering_agents)} agentes")
        
        # Equipo 2: Marketing Digital
        marketing_agents = {
            name: self.all_agents[name]
            for name in ['growth-hacker', 'reddit-community-builder', 'seo-strategist',
                        'content-creator', 'tiktok-strategist', 'linkedin-influencer']
            if name in self.all_agents
        }
        if marketing_agents:
            self.teams["marketing"] = AgentTeam(
                name="Marketing Team",
                agents=marketing_agents,
                leader_name="growth-hacker"
            )
            logger.info(f"✅ Equipo Marketing creado con {len(marketing_agents)} agentes")
        
        # Equipo 3: QA y Testing
        testing_agents = {
            name: self.all_agents[name]
            for name in ['reality-checker', 'api-tester', 'performance-benchmarker']
            if name in self.all_agents
        }
        if testing_agents:
            self.teams["testing"] = AgentTeam(
                name="QA Team",
                agents=testing_agents,
                leader_name="reality-checker"
            )
            logger.info(f"✅ Equipo QA creado con {len(testing_agents)} agentes")
        
        # Equipo 4: Diseño
        design_agents = {
            name: self.all_agents[name]
            for name in ['ui-designer', 'ux-researcher', 'whimsy-injector']
            if name in self.all_agents
        }
        if design_agents:
            self.teams["design"] = AgentTeam(
                name="Design Team",
                agents=design_agents,
                leader_name="ui-designer"
            )
            logger.info(f"✅ Equipo Design creado con {len(design_agents)} agentes")
        
        # Equipo 5: Fantasía Oscura (Especial)
        fantasy_agents = {
            name: self.all_agents[name]
            for name in ['narrative-designer', 'world-builder', 'character-designer']
            if name in self.all_agents
        }
        if fantasy_agents:
            self.teams["dark_fantasy"] = AgentTeam(
                name="Dark Fantasy Team",
                agents=fantasy_agents,
                leader_name="narrative-designer"
            )
            logger.info(f"✅ Equipo Dark Fantasy creado con {len(fantasy_agents)} agentes")
    
    def get_team(self, team_name: str) -> Optional[AgentTeam]:
        """Obtiene un equipo por nombre."""
        return self.teams.get(team_name.lower())
    
    def list_teams(self) -> Dict[str, Dict]:
        """Lista todos los equipos disponibles."""
        return {name: team.get_team_status() for name, team in self.teams.items()}
    
    def execute_team_task(self, team_name: str, task: str, mode: str = "sequential") -> Dict[str, Any]:
        """Ejecuta una tarea con un equipo específico."""
        team = self.get_team(team_name)
        if not team:
            return {"error": f"Equipo '{team_name}' no encontrado"}
        
        team.set_collaboration_mode(mode)
        
        if mode == "sequential":
            return team.process_sequential(task)
        elif mode == "parallel":
            return team.process_parallel(task)
        else:
            return {"error": f"Modo '{mode}' no soportado"}
    
    def agent_chat(self, team_name: str, topic: str, rounds: int = 2) :
        """Inicia una conversación entre los agentes de un equipo."""
        team = self.get_team(team_name)
        if team:
            return team.chat_between_agents(topic, rounds)
        return [{"error": f"Equipo '{team_name}' no encontrado"}]
    
    def get_agent(self, agent_name: str):
        """Obtiene un agente individual por nombre."""
        return self.all_agents.get(agent_name.lower())