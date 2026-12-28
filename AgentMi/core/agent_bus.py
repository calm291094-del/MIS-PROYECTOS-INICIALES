# core/agent_bus.py
import asyncio
import logging
from typing import Dict, List, Callable, Any, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)

class AgentBus:
    """
    Bus de comunicación entre agentes.
    Permite enviar mensajes asíncronos y eventos entre agentes sin acoplamiento.
    """
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._event_queue = asyncio.Queue()
        self._running = False
        self._worker_task = None

    def subscribe(self, agent_name: str, callback: Callable):
        """Suscribe un agente a mensajes dirigidos a él."""
        if callback not in self._subscribers[agent_name]:
            self._subscribers[agent_name].append(callback)
            logger.info(f"Agente {agent_name} suscrito al bus")

    def unsubscribe(self, agent_name: str, callback: Callable):
        if callback in self._subscribers[agent_name]:
            self._subscribers[agent_name].remove(callback)

    async def publish(self, event_type: str, data: Any, target_agent: Optional[str] = None):
        """
        Publica un evento.
        Si target_agent es None, se envía a todos los agentes.
        """
        msg = {
            "type": event_type,
            "data": data,
            "timestamp": asyncio.get_event_loop().time()
        }
        if target_agent:
            logger.debug(f"Enviando {event_type} a {target_agent}")
            await self._send_to_agent(target_agent, msg)
        else:
            logger.debug(f"Broadcast {event_type} a todos")
            await self._broadcast(msg)

    async def _send_to_agent(self, agent_name: str, msg: dict):
        for callback in self._subscribers.get(agent_name, []):
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(msg["type"], msg["data"])
                else:
                    callback(msg["type"], msg["data"])
            except Exception as e:
                logger.error(f"Error enviando mensaje a {agent_name}: {e}")

    async def _broadcast(self, msg: dict):
        tasks = []
        for agent_name, callbacks in self._subscribers.items():
            for cb in callbacks:
                if asyncio.iscoroutinefunction(cb):
                    tasks.append(cb(msg["type"], msg["data"]))
                else:
                    # ejecutar en hilo si es síncrono
                    tasks.append(asyncio.to_thread(cb, msg["type"], msg["data"]))
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def start(self):
        """Inicia el bus (por ahora solo registro, sin worker extra)."""
        self._running = True
        logger.info("AgentBus iniciado")

    def stop(self):
        self._running = False

# Instancia global
bus = AgentBus()