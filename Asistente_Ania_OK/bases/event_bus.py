# bases/event_bus.py
from typing import Callable, Dict, List

class EventBus:
    """Sistema simple de eventos para desacoplar componentes."""
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}

    def subscribe(self, event: str, handler: Callable) -> None:
        if event not in self._handlers:
            self._handlers[event] = []
        self._handlers[event].append(handler)

    def unsubscribe(self, event: str, handler: Callable) -> None:
        if event in self._handlers:
            try:
                self._handlers[event].remove(handler)
            except ValueError:
                pass

    def emit(self, event: str, data: any = None) -> None:
        if event in self._handlers:
            for handler in self._handlers[event]:
                handler(data)