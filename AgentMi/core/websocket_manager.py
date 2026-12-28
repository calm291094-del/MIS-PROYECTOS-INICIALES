# core/websocket_manager.py
import json
import logging
import re
from typing import Dict, List
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: Dict[str, WebSocket] = {}
        logger.info("ConnectionManager inicializado")

    async def connect(self, websocket: WebSocket, user_id: str):
        try:
            await websocket.accept()
            self.active_connections.append(websocket)
            self.user_connections[user_id] = websocket
            logger.info(f"✅ Conexión WebSocket aceptada para usuario: {user_id} (Total activas: {len(self.active_connections)})")
        except Exception as e:
            logger.error(f"Error al aceptar conexión para {user_id}: {e}")

    def disconnect(self, websocket: WebSocket, user_id: str):
        try:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
            if user_id in self.user_connections:
                del self.user_connections[user_id]
            logger.info(f"🔌 Desconectado usuario: {user_id} (Restantes: {len(self.active_connections)})")
        except Exception as e:
            logger.error(f"Error en disconnect para {user_id}: {e}")

    async def send_personal_message(self, message: dict, user_id: str):
        ws = self.user_connections.get(user_id)
        if ws:
            try:
                await ws.send_text(json.dumps(message))
                logger.debug(f"Mensaje enviado a {user_id}: {message.get('agent')}")
            except Exception as e:
                logger.error(f"Error enviando mensaje personal a {user_id}: {e}")
                self.disconnect(ws, user_id)
        else:
            logger.warning(f"No se encontró conexión para {user_id}")

    async def broadcast(self, message: dict):
        """Envía un mensaje a todos los clientes conectados. Maneja desconexiones."""
        disconnected = []
        logger.debug(f"Broadcast a {len(self.active_connections)} conexiones: {message.get('type', 'unknown')}")
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                logger.warning(f"Error enviando broadcast a una conexión: {e}")
                disconnected.append(connection)
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)
                # Buscar el user_id asociado para log
                user_id = next((uid for uid, ws in self.user_connections.items() if ws == conn), None)
                if user_id:
                    logger.info(f"Eliminada conexión muerta de {user_id}")
                    del self.user_connections[user_id]