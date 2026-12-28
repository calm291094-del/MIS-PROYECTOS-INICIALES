"""
Paquete de agentes especializados para Ania
"""

from .agente_json import AgenteJSON
from .agente_modelo import AgenteModelo
from .coffee_agent import CoffeeAgent
from .anime_agent import AnimeAgent
from .zombie_agent import ZombieAgent
from .emotional_agent import EmotionalAgent
from .planner_agent import PlannerAgent
from .agente_documentos import AgenteDocumentos

__all__ = [
    'AgenteJSON',
    'AgenteModelo',
    'CoffeeAgent',
    'AnimeAgent',
    'ZombieAgent',
    'EmotionalAgent',
    'PlannerAgent',
    'AgenteDocumentos'
]