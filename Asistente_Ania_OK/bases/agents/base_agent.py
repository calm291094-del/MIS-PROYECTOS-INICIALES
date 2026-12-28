"""
bases/agents/base_agent.py

Clase base para todos los agentes - VERSIÓN CORREGIDA
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import json
from pathlib import Path


class BaseAgent(ABC):
    """
    Clase base abstracta para todos los agentes.
    """

    def __init__(self,
                 agent_id: str,
                 name: str,
                 description: str,
                 capabilities: List[str],
                 data_dir: Path):
        """
        Inicializar agente base

        Args:
            agent_id: Identificador único
            name: Nombre del agente
            description: Descripción
            capabilities: Lista de capacidades
            data_dir: Directorio para datos
        """
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.capabilities = capabilities
        self.data_dir = data_dir / "agents"
        self.data_dir.mkdir(exist_ok=True, parents=True)

        # Estado
        self.context = {}
        self.memory = []
        self.last_active = None
        self.confidence_levels = {}

        # Logger
        self.logger = logging.getLogger(f"Agent.{name}")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Cargar estado
        self._load_state()

    @abstractmethod
    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Procesar solicitud"""
        pass

    @abstractmethod
    def get_specialization_info(self) -> Dict[str, Any]:
        """Obtener información de especialización"""
        pass

    def can_handle(self, topic: str, intent: str) -> float:
        """
        Evaluar si el agente puede manejar un tema - VERSIÓN CORREGIDA

        Args:
            topic: Tema del mensaje
            intent: Intención detectada

        Returns:
            float: Confianza (0-1)
        """
        topic_lower = topic.lower() if topic else ""
        
        # Buscar coincidencias en capacidades
        for capability in self.capabilities:
            if capability.lower() in topic_lower:
                return 0.8

        # Si no hay coincidencia directa, confianza baja
        return 0.2

    def update_context(self, new_context: Dict[str, Any]):
        """Actualizar contexto"""
        self.context.update(new_context)
        self.last_active = datetime.now().isoformat()

    def learn_from_interaction(self, request: str, response: str, feedback: float, tags: List[str]):
        """Aprender de interacción"""
        memory_entry = {
            "timestamp": datetime.now().isoformat(),
            "request": request,
            "response": response,
            "feedback": feedback,
            "tags": tags,
            "context": self.context.copy()
        }

        self.memory.append(memory_entry)

        if len(self.memory) > 100:
            self.memory = self.memory[-100:]

        # Actualizar confianza
        for tag in tags:
            if tag not in self.confidence_levels:
                self.confidence_levels[tag] = 0.5
            self.confidence_levels[tag] = self.confidence_levels[tag] * 0.9 + feedback * 0.1

        self._save_state()

    def _save_state(self):
        """Guardar estado"""
        try:
            state_file = self.data_dir / f"{self.agent_id}_state.json"
            state = {
                "agent_id": self.agent_id,
                "context": self.context,
                "memory": self.memory[-50:],
                "confidence_levels": self.confidence_levels,
                "last_active": self.last_active
            }
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando estado: {e}")

    def _load_state(self):
        """Cargar estado"""
        try:
            state_file = self.data_dir / f"{self.agent_id}_state.json"
            if state_file.exists():
                with open(state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    self.context = state.get("context", {})
                    self.memory = state.get("memory", [])
                    self.confidence_levels = state.get("confidence_levels", {})
                    self.last_active = state.get("last_active")
        except Exception as e:
            self.logger.error(f"Error cargando estado: {e}")

    def get_status(self) -> Dict[str, Any]:
        """Obtener estado actual"""
        # Calcular confianza promedio
        avg_confidence = 0.5
        if self.confidence_levels:
            avg_confidence = sum(self.confidence_levels.values()) / len(self.confidence_levels)

        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "capabilities": self.capabilities,
            "last_active": self.last_active,
            "memory_size": len(self.memory),
            "confidence_levels": self.confidence_levels,
            "avg_confidence": round(avg_confidence, 2),
            "specialization": self.get_specialization_info()
        }