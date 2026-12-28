# bases/visual_memory.py
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import json

class VisualMemory:
    """
    Sistema de memoria visual para mostrar estadísticas y progreso.
    """
    
    def __init__(self, ceo_agent):
        self.ceo = ceo_agent
        self.stats_file = Path("./data/stats/system_stats.json")
        self.stats_file.parent.mkdir(parents=True, exist_ok=True)
    
    def generate_agent_card(self, agent_name: str) -> str:
        """Genera una tarjeta visual de un agente"""
        agent = self.ceo.subordinates.get(agent_name)
        if not agent:
            return f"Agente {agent_name} no encontrado"
        
        level = getattr(agent, "level", 1)
        knowledge = getattr(agent, "knowledge_areas", {})
        
        card = f"""
┌─────────────────────────────────────────────────────────────┐
│ {agent_name:<55} │
├─────────────────────────────────────────────────────────────┤
│ 📊 Nivel: {level} │
│ 🧠 Conocimientos:                                           │
"""
        for topic, k_level in list(knowledge.items())[:3]:
            bar = "█" * int(k_level/5) + "░" * (20 - int(k_level/5))
            card += f"│    {topic[:20]:<20} [{bar}] {k_level}% │\n"
        
        card += f"└─────────────────────────────────────────────────────────────┘"
        return card
    
    def generate_system_dashboard(self) -> str:
        """Genera dashboard del sistema"""
        agents = self.ceo.subordinates
        total_agents = len(agents)
        total_knowledge = 0
        agents_with_level = []
        
        for name, agent in agents.items():
            level = getattr(agent, "level", 1)
            knowledge = getattr(agent, "knowledge_areas", {})
            total_knowledge += len(knowledge)
            agents_with_level.append((name, level))
        
        agents_with_level.sort(key=lambda x: x[1], reverse=True)
        
        dashboard = f"""
┌─────────────────────────────────────────────────────────────┐
│                    📊 DASHBOARD AGENTEMPRESA                │
├─────────────────────────────────────────────────────────────┤
│ 🤖 Agentes activos: {total_agents:<43} │
│ 📚 Áreas de conocimiento: {total_knowledge:<41} │
│ 🏆 Top aprendices:                                         │
"""
        for name, level in agents_with_level[:3]:
            dashboard += f"│    • {name[:30]:<30} (Nivel {level:<3}){' ' * 12}│\n"
        
        dashboard += f"└─────────────────────────────────────────────────────────────┘"
        return dashboard