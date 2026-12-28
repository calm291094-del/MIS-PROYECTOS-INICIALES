# core/agent_team.py
import json
import threading
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AgentTeam:
    """
    Un equipo de agentes que pueden colaborar entre sí.
    Cada equipo tiene un líder que coordina y sintetiza respuestas.
    """
    
    def __init__(self, name: str, agents: Dict[str, Any], leader_name: str = None):
        self.name = name
        self.agents = agents
        self.leader = agents.get(leader_name) if leader_name else list(agents.values())[0]
        self.leader_name = leader_name or list(agents.keys())[0]
        self.conversation_history: List[Dict] = []
        self.collaboration_mode = "sequential"  # sequential, parallel, consensus
    
    def set_collaboration_mode(self, mode: str):
        """sequential: uno tras otro | parallel: todos simultáneo | consensus: votación"""
        self.collaboration_mode = mode
    
    def process_sequential(self, task: str, context: str = "") -> Dict[str, Any]:
        """Modo secuencial: cada agente recibe el resultado del anterior."""
        current_context = context or task
        results = {}
        
        for name, agent in self.agents.items():
            prompt = f"""
            Contexto de la conversación anterior:
            {current_context}
            
            Tu tarea específica como {name} dentro del equipo {self.name}:
            {task}
            
            Responde en español.
            """
            response = agent.process(prompt)
            results[name] = response
            current_context += f"\n\n--- Respuesta de {name} ---\n{response}\n"
            
            # Registrar en historial
            self.conversation_history.append({
                "team": self.name,
                "agent": name,
                "response": response,
                "timestamp": datetime.now().isoformat()
            })
        
        return {
            "team": self.name,
            "collaboration_mode": "sequential",
            "results": results,
            "synthesis": self.leader.process(f"Sintetiza estas respuestas en un plan de acción coherente:\n{current_context}")
        }
    
    def process_parallel(self, task: str) -> Dict[str, Any]:
        """Modo paralelo: todos los agentes trabajan simultáneamente."""
        results = {}
        threads = []
        result_lock = threading.Lock()
        
        def run_agent(name: str, agent: Any):
            response = agent.process(f"Tarea para {name} del equipo {self.name}: {task}\nResponde en español.")
            with result_lock:
                results[name] = response
                self.conversation_history.append({
                    "team": self.name,
                    "agent": name,
                    "response": response,
                    "timestamp": datetime.now().isoformat()
                })
        
        # Lanzar todos los agentes en paralelo
        for name, agent in self.agents.items():
            thread = threading.Thread(target=run_agent, args=(name, agent))
            thread.start()
            threads.append(thread)
        
        # Esperar a que terminen todos
        for thread in threads:
            thread.join()
        
        return {
            "team": self.name,
            "collaboration_mode": "parallel",
            "results": results,
            "synthesis": self.leader.process(f"Sintetiza estas respuestas paralelas en un resumen ejecutivo:\n{json.dumps(results, indent=2)}")
        }
    
    def chat_between_agents(self, topic: str, rounds: int = 2) -> List[Dict]:
        """
        Simula una conversación/debate entre los agentes del equipo.
        Útil para refinar ideas o resolver problemas complejos.
        """
        conversation = []
        current_message = topic
        
        for round_num in range(rounds):
            round_messages = []
            for name, agent in self.agents.items():
                prompt = f"""
                Tema de discusión: {topic}
                
                Conversación hasta ahora:
                {current_message}
                
                Como {name}, responde al punto anterior y añade tu perspectiva única.
                Si eres el líder ({self.leader_name}), busca consenso al final.
                """
                response = agent.process(prompt)
                round_messages.append({
                    "round": round_num + 1,
                    "agent": name,
                    "message": response
                })
                current_message += f"\n[{name}]: {response}\n"
            
            conversation.extend(round_messages)
        
        return conversation
    
    def get_team_status(self) -> Dict:
        """Devuelve estadísticas del equipo."""
        return {
            "name": self.name,
            "agent_count": len(self.agents),
            "leader": self.leader_name,
            "collaboration_mode": self.collaboration_mode,
            "history_length": len(self.conversation_history),
            "agents": list(self.agents.keys())
        }