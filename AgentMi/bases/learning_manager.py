# bases/learning_manager.py
import asyncio
from pathlib import Path
import json
from datetime import datetime
import random

class LearningManager:
    """Gestiona las dudas y solicitudes de aprendizaje de los agentes"""
    
    def __init__(self, ceo_agent, hyper_agent):
        self.ceo = ceo_agent
        self.hyper = hyper_agent
        self.pending_requests = []
        self.resolved_requests = []
        self.request_file = Path("./data/learning_requests.json")
        self.request_file.parent.mkdir(exist_ok=True)
        self._load_requests()
    
    def _load_requests(self):
        if self.request_file.exists():
            try:
                data = json.loads(self.request_file.read_text(encoding='utf-8'))
                self.pending_requests = data.get("pending", [])
                self.resolved_requests = data.get("resolved", [])
            except:
                pass
    
    def _save_requests(self):
        data = {
            "pending": self.pending_requests,
            "resolved": self.resolved_requests[-100:]  # mantener últimas 100
        }
        self.request_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def add_request(self, agent_name: str, topic: str, priority: int = 1):
        """Agrega solicitud de aprendizaje"""
        request = {
            "agent": agent_name,
            "topic": topic,
            "priority": priority,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"
        }
        self.pending_requests.append(request)
        self._save_requests()
        return f"📚 Solicitud de '{agent_name}' registrada: aprender sobre '{topic}'"
    
    async def process_requests(self):
        """Procesa solicitudes pendientes"""
        if not self.pending_requests:
            return
        
        # Ordenar por prioridad
        self.pending_requests.sort(key=lambda x: x.get("priority", 0), reverse=True)
        
        # Procesar hasta 3 solicitudes por ciclo
        for request in self.pending_requests[:3]:
            topic = request["topic"]
            agent_name = request["agent"]
            
            # Simular aprendizaje: buscar en documentos
            found = await self._search_in_documents(topic)
            
            if found:
                request["status"] = "resolved"
                request["resolved_at"] = datetime.now().isoformat()
                self.resolved_requests.append(request)
                self.pending_requests.remove(request)
                
                # Notificar al agente
                await self._notify_agent(agent_name, topic, found)
            else:
                request["priority"] += 1  # aumentar prioridad si no se encuentra
        
        self._save_requests()
    
    async def _search_in_documents(self, topic: str) -> str:
        """Busca información sobre el tema en documentos"""
        from bases.document_processor import DocumentProcessor
        doc_proc = DocumentProcessor()
        
        # Simulación de búsqueda en documentos
        docs_folder = Path("./documentos")
        if not docs_folder.exists():
            return None
        
        for file_path in docs_folder.glob("*"):
            if file_path.suffix in ['.txt', '.pdf', '.docx']:
                try:
                    text = doc_proc.extract_text(file_path)
                    if topic.lower() in text.lower():
                        # Extraer fragmento relevante
                        lines = text.split(".")
                        for line in lines:
                            if topic.lower() in line.lower():
                                return f"Encontrado en {file_path.name}: {line.strip()[:200]}..."
                except:
                    continue
        return None
    
    async def _notify_agent(self, agent_name: str, topic: str, information: str):
        """Notifica a un agente que encontró información"""
        # Buscar el agente en el CEO
        agent = self.ceo.subordinates.get(agent_name)
        if agent:
            # El agente aprende
            agent.learn_topic(topic, 20)
            agent.doubts = [d for d in agent.doubts if d != topic]
            agent.update_mood_based_on_learning(True, topic)
            print(f"📢 {agent_name} ha aprendido '{topic}' gracias a documentos: {information[:100]}...")