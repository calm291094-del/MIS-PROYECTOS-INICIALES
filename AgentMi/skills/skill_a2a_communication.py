# skills/skill_a2a_communication.py
"""
Protocolo de Comunicación entre Agentes (A2A - Agent-to-Agent)
Permite que múltiples agentes se comuniquen directamente, deleguen tareas,
compartan contexto y coordinen acciones sin intervención humana.

Arquitectura:
- Message Bus: Central de mensajes con registro de agentes
- Protocolos: Request/Response, Publish/Subscribe, Broadcast
- Memoria Compartida: Contexto persistente entre agentes
- Discovery: Agentes pueden descubrir otros agentes por capacidad
"""

import json
import uuid
import asyncio
import threading
from datetime import datetime
from typing import Dict, List, Any, Callable, Optional, Union
from collections import defaultdict
from enum import Enum
import queue

from .skill_utils import guardar_json, cargar_json, fecha_actual

# ============================================================
# MODELOS DE DATOS
# ============================================================

class MessageType(Enum):
    REQUEST = "request"          # Solicitud de acción
    RESPONSE = "response"        # Respuesta a solicitud
    EVENT = "event"              # Evento notificado
    BROADCAST = "broadcast"      # Mensaje a todos
    SUBSCRIBE = "subscribe"      # Suscripción a eventos
    UNSUBSCRIBE = "unsubscribe"  # Cancelar suscripción
    PING = "ping"                # Heartbeat/descubrimiento
    PONG = "pong"                # Respuesta a ping

class MessagePriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3

class AgentStatus(Enum):
    OFFLINE = 0
    IDLE = 1
    BUSY = 2
    ERROR = 3

class A2AMessage:
    """Estructura estándar de mensaje entre agentes"""
    
    def __init__(self, 
                 sender: str,
                 receiver: str,
                 msg_type: MessageType,
                 payload: Any = None,
                 correlation_id: str = None,
                 priority: MessagePriority = MessagePriority.NORMAL,
                 ttl: int = 60):
        
        self.id = str(uuid.uuid4())
        self.sender = sender
        self.receiver = receiver
        self.msg_type = msg_type
        self.payload = payload or {}
        self.correlation_id = correlation_id or self.id
        self.priority = priority
        self.ttl = ttl
        self.timestamp = datetime.now().isoformat()
        self.delivery_attempts = 0
        
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "msg_type": self.msg_type.value,
            "payload": self.payload,
            "correlation_id": self.correlation_id,
            "priority": self.priority.value,
            "ttl": self.ttl,
            "timestamp": self.timestamp,
            "delivery_attempts": self.delivery_attempts
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'A2AMessage':
        msg = cls(
            sender=data["sender"],
            receiver=data["receiver"],
            msg_type=MessageType(data["msg_type"]),
            payload=data.get("payload", {}),
            correlation_id=data.get("correlation_id"),
            priority=MessagePriority(data.get("priority", 1)),
            ttl=data.get("ttl", 60)
        )
        msg.id = data["id"]
        msg.timestamp = data["timestamp"]
        msg.delivery_attempts = data.get("delivery_attempts", 0)
        return msg


# ============================================================
# MOTOR PRINCIPAL A2A
# ============================================================

class A2ABus:
    """Bus central de comunicación entre agentes"""
    
    def __init__(self):
        # Registro de agentes
        self.agents: Dict[str, Dict] = {}
        
        # Colas de mensajes por agente
        self.message_queues: Dict[str, queue.Queue] = defaultdict(queue.Queue)
        
        # Suscripciones: tipo_evento -> [agentes_suscriptos]
        self.subscriptions: Dict[str, List[str]] = defaultdict(list)
        
        # Historial de mensajes (persistencia)
        self.message_history: List[Dict] = []
        self.max_history = 1000
        
        # Callbacks para eventos del sistema
        self.system_callbacks: Dict[str, List[Callable]] = defaultdict(list)
        
        # Estado de ejecución
        self.running = False
        self.worker_threads = []
        
        # Lock para operaciones concurrentes
        self._lock = threading.Lock()
        
    # ============================================================
    # REGISTRO Y DESCUBRIMIENTO
    # ============================================================
    
    def register_agent(self, 
                       agent_id: str, 
                       capabilities: List[str],
                       metadata: Dict = None,
                       auto_subscribe: List[str] = None) -> bool:
        """
        Registra un agente en el bus
        """
        with self._lock:
            if agent_id in self.agents:
                return False
            
            self.agents[agent_id] = {
                "id": agent_id,
                "capabilities": capabilities,
                "metadata": metadata or {},
                "status": AgentStatus.IDLE.value,
                "registered_at": datetime.now().isoformat(),
                "last_heartbeat": datetime.now().isoformat()
            }
            
            # Crear cola de mensajes para este agente
            self.message_queues[agent_id] = queue.Queue()
            
            # Auto-suscribir a eventos
            if auto_subscribe:
                for event in auto_subscribe:
                    self.subscribe(agent_id, event)
            
            # Notificar registro
            self._emit_system_event("agent_registered", {
                "agent_id": agent_id,
                "capabilities": capabilities
            })
            
            return True
    
    def unregister_agent(self, agent_id: str) -> bool:
        """Elimina un agente del bus"""
        with self._lock:
            if agent_id not in self.agents:
                return False
            
            # Limpiar suscripciones
            for event_type, subscribers in self.subscriptions.items():
                if agent_id in subscribers:
                    subscribers.remove(agent_id)
            
            # Eliminar cola
            if agent_id in self.message_queues:
                del self.message_queues[agent_id]
            
            # Eliminar agente
            del self.agents[agent_id]
            
            self._emit_system_event("agent_unregistered", {"agent_id": agent_id})
            return True
    
    def discover_agents(self, 
                        capability: str = None, 
                        status: AgentStatus = None) -> List[Dict]:
        """Descubre agentes por capacidad y/o estado"""
        with self._lock:
            results = []
            for agent_id, agent_info in self.agents.items():
                if capability and capability not in agent_info["capabilities"]:
                    continue
                if status and agent_info["status"] != status.value:
                    continue
                results.append({
                    "id": agent_id,
                    "capabilities": agent_info["capabilities"],
                    "status": agent_info["status"],
                    "metadata": agent_info["metadata"]
                })
            return results
    
    def update_status(self, agent_id: str, status: AgentStatus, details: str = None):
        """Actualiza el estado de un agente"""
        with self._lock:
            if agent_id in self.agents:
                self.agents[agent_id]["status"] = status.value
                self.agents[agent_id]["last_heartbeat"] = datetime.now().isoformat()
                if details:
                    self.agents[agent_id]["last_status_details"] = details
                
                self._emit_system_event("agent_status_changed", {
                    "agent_id": agent_id,
                    "status": status.value,
                    "details": details
                })
    
    # ============================================================
    # SUSCRIPCIONES
    # ============================================================
    
    def subscribe(self, agent_id: str, event_type: str) -> bool:
        """Suscribe un agente a un tipo de evento"""
        with self._lock:
            if agent_id not in self.agents:
                return False
            
            if event_type not in self.subscriptions:
                self.subscriptions[event_type] = []
            
            if agent_id not in self.subscriptions[event_type]:
                self.subscriptions[event_type].append(agent_id)
            
            return True
    
    def unsubscribe(self, agent_id: str, event_type: str) -> bool:
        """Cancela suscripción"""
        with self._lock:
            if event_type in self.subscriptions and agent_id in self.subscriptions[event_type]:
                self.subscriptions[event_type].remove(agent_id)
                return True
            return False
    
    # ============================================================
    # ENVÍO DE MENSAJES
    # ============================================================
    
    def send_message(self, message: A2AMessage) -> bool:
        """Envía un mensaje a otro agente"""
        with self._lock:
            # Verificar que el receptor existe
            if message.receiver != "broadcast" and message.receiver not in self.agents:
                return False
            
            # Verificar TTL
            if message.ttl <= 0:
                return False
            
            # Guardar en historial
            self.message_history.append(message.to_dict())
            if len(self.message_history) > self.max_history:
                self.message_history.pop(0)
            
            # Persistir mensajes críticos
            if message.priority == MessagePriority.CRITICAL:
                self._persist_message(message)
            
            # Notificar sistema
            self._emit_system_event("message_sent", {
                "id": message.id,
                "sender": message.sender,
                "receiver": message.receiver,
                "type": message.msg_type.value
            })
            
            # Encolar mensaje
            if message.receiver == "broadcast":
                # Broadcast a todos los agentes excepto el emisor
                for agent_id in self.agents:
                    if agent_id != message.sender:
                        self.message_queues[agent_id].put(message)
            else:
                self.message_queues[message.receiver].put(message)
            
            return True
    
    def request(self, 
                sender: str, 
                receiver: str, 
                action: str, 
                params: Dict = None,
                timeout: float = 30) -> Optional[A2AMessage]:
        """
        Envía una solicitud y espera respuesta (síncrono)
        """
        # Crear mensaje de solicitud
        msg_id = str(uuid.uuid4())
        request_msg = A2AMessage(
            sender=sender,
            receiver=receiver,
            msg_type=MessageType.REQUEST,
            payload={
                "action": action,
                "params": params or {},
                "request_id": msg_id
            },
            correlation_id=msg_id
        )
        
        # Cola para esperar respuesta
        response_queue = queue.Queue()
        
        # Callback temporal para la respuesta
        def response_callback(response_msg: A2AMessage):
            if response_msg.correlation_id == msg_id:
                response_queue.put(response_msg)
        
        # Registrar callback
        self.register_callback(sender, "response", response_callback)
        
        # Enviar solicitud
        self.send_message(request_msg)
        
        # Esperar respuesta con timeout
        try:
            response = response_queue.get(timeout=timeout)
            return response
        except queue.Empty:
            return None
        finally:
            self.unregister_callback(sender, "response", response_callback)
    
    def respond(self, 
                original_msg: A2AMessage, 
                result: Any, 
                success: bool = True,
                error: str = None) -> bool:
        """
        Responde a una solicitud recibida
        """
        response_msg = A2AMessage(
            sender=original_msg.receiver,
            receiver=original_msg.sender,
            msg_type=MessageType.RESPONSE,
            payload={
                "result": result,
                "success": success,
                "error": error,
                "original_request_id": original_msg.id
            },
            correlation_id=original_msg.correlation_id
        )
        return self.send_message(response_msg)
    
    def publish_event(self, sender: str, event_type: str, data: Any) -> List[str]:
        """
        Publica un evento a todos los suscriptores
        """
        delivered_to = []
        
        with self._lock:
            subscribers = self.subscriptions.get(event_type, [])
            
            for subscriber in subscribers:
                if subscriber != sender:
                    event_msg = A2AMessage(
                        sender=sender,
                        receiver=subscriber,
                        msg_type=MessageType.EVENT,
                        payload={
                            "event_type": event_type,
                            "data": data
                        }
                    )
                    if self.send_message(event_msg):
                        delivered_to.append(subscriber)
        
        return delivered_to
    
    # ============================================================
    # RECEPCIÓN DE MENSAJES
    # ============================================================
    
    def receive_message(self, agent_id: str, block: bool = False, timeout: float = None) -> Optional[A2AMessage]:
        """
        Recibe el siguiente mensaje para un agente
        """
        if agent_id not in self.message_queues:
            return None
        
        try:
            if block:
                msg = self.message_queues[agent_id].get(timeout=timeout)
            else:
                msg = self.message_queues[agent_id].get_nowait()
            return msg
        except queue.Empty:
            return None
    
    def process_messages(self, agent_id: str, handler: Callable):
        """
        Procesa mensajes entrantes para un agente (loop continuo)
        """
        while self.running:
            msg = self.receive_message(agent_id, block=True, timeout=1)
            if msg:
                try:
                    # Actualizar contador de intentos
                    msg.delivery_attempts += 1
                    
                    # Procesar con el handler del agente
                    handler(msg)
                    
                    # Notificar procesamiento exitoso
                    self._emit_system_event("message_processed", {
                        "agent_id": agent_id,
                        "message_id": msg.id
                    })
                except Exception as e:
                    # Error en procesamiento
                    if msg.delivery_attempts < 3:
                        # Reintentar
                        self.send_message(msg)
                    else:
                        self._emit_system_event("message_failed", {
                            "agent_id": agent_id,
                            "message_id": msg.id,
                            "error": str(e)
                        })
    
    # ============================================================
    # CALLBACKS
    # ============================================================
    
    def register_callback(self, agent_id: str, event_type: str, callback: Callable):
        """Registra callback para eventos específicos del agente"""
        key = f"{agent_id}:{event_type}"
        self.system_callbacks[key].append(callback)
    
    def unregister_callback(self, agent_id: str, event_type: str, callback: Callable):
        """Elimina callback"""
        key = f"{agent_id}:{event_type}"
        if callback in self.system_callbacks[key]:
            self.system_callbacks[key].remove(callback)
    
    def _emit_system_event(self, event_type: str, data: Dict):
        """Emite evento interno del sistema"""
        key = f"system:{event_type}"
        for callback in self.system_callbacks.get(key, []):
            try:
                callback(event_type, data)
            except Exception:
                pass
    
    # ============================================================
    # PERSISTENCIA
    # ============================================================
    
    def _persist_message(self, message: A2AMessage):
        """Guarda mensajes críticos en disco"""
        history = cargar_json("a2a_history", default={"messages": []})
        history["messages"].append({
            "message": message.to_dict(),
            "persisted_at": fecha_actual()
        })
        # Limitar historial persistido
        if len(history["messages"]) > 100:
            history["messages"] = history["messages"][-100:]
        guardar_json("a2a_history", history)
    
    def load_persisted_state(self):
        """Carga estado persistido"""
        data = cargar_json("a2a_agents", default={})
        with self._lock:
            for agent_id, agent_data in data.get("agents", {}).items():
                if agent_id not in self.agents:
                    self.agents[agent_id] = agent_data
                    self.message_queues[agent_id] = queue.Queue()
            
            self.subscriptions = defaultdict(list, data.get("subscriptions", {}))
    
    def save_state(self):
        """Guarda estado actual"""
        with self._lock:
            state = {
                "agents": self.agents,
                "subscriptions": dict(self.subscriptions),
                "saved_at": fecha_actual()
            }
            guardar_json("a2a_agents", state)
    
    # ============================================================
    # CONTROL DEL BUS
    # ============================================================
    
    def start(self):
        """Inicia el bus de comunicación"""
        self.running = True
        self.load_persisted_state()
        
    def stop(self):
        """Detiene el bus"""
        self.running = False
        self.save_state()
    
    def get_stats(self) -> Dict:
        """Estadísticas del bus"""
        with self._lock:
            return {
                "total_agents": len(self.agents),
                "active_agents": len([a for a in self.agents.values() if a["status"] == AgentStatus.IDLE.value or a["status"] == AgentStatus.BUSY.value]),
                "total_subscriptions": sum(len(s) for s in self.subscriptions.values()),
                "message_history_size": len(self.message_history),
                "queued_messages": sum(q.qsize() for q in self.message_queues.values())
            }


# ============================================================
# CLASE BASE PARA AGENTES A2A
# ============================================================

class A2AAgent:
    """Clase base para crear agentes que se comunican vía A2A"""
    
    def __init__(self, 
                 agent_id: str, 
                 capabilities: List[str],
                 bus: A2ABus,
                 metadata: Dict = None):
        
        self.agent_id = agent_id
        self.capabilities = capabilities
        self.bus = bus
        self.metadata = metadata or {}
        self.running = False
        
        # Registrarse en el bus
        self.bus.register_agent(agent_id, capabilities, metadata)
        
        # Handlers de mensajes
        self.message_handlers = {
            MessageType.REQUEST: self._handle_request,
            MessageType.RESPONSE: self._handle_response,
            MessageType.EVENT: self._handle_event,
            MessageType.PING: self._handle_ping,
            MessageType.PONG: self._handle_pong
        }
    
    def start(self):
        """Inicia el agente"""
        self.running = True
        self.bus.update_status(self.agent_id, AgentStatus.IDLE)
        
        # Iniciar thread de procesamiento
        self._processing_thread = threading.Thread(
            target=self._process_loop,
            daemon=True
        )
        self._processing_thread.start()
    
    def stop(self):
        """Detiene el agente"""
        self.running = False
        self.bus.update_status(self.agent_id, AgentStatus.OFFLINE)
    
    def _process_loop(self):
        """Loop principal de procesamiento de mensajes"""
        while self.running:
            msg = self.bus.receive_message(self.agent_id, block=True, timeout=1)
            if msg:
                handler = self.message_handlers.get(msg.msg_type)
                if handler:
                    self.bus.update_status(self.agent_id, AgentStatus.BUSY)
                    try:
                        handler(msg)
                    except Exception as e:
                        self.on_error(msg, e)
                    finally:
                        self.bus.update_status(self.agent_id, AgentStatus.IDLE)
    
    # ============================================================
    # HANDLERS POR DEFECTO
    # ============================================================
    
    def _handle_request(self, msg: A2AMessage):
        """Maneja solicitudes entrantes"""
        action = msg.payload.get("action")
        params = msg.payload.get("params", {})
        
        # Buscar método handler para la acción
        handler_method = getattr(self, f"on_{action}", None)
        
        if handler_method:
            try:
                result = handler_method(params)
                self.bus.respond(msg, result, success=True)
            except Exception as e:
                self.bus.respond(msg, None, success=False, error=str(e))
        else:
            self.bus.respond(msg, None, success=False, error=f"Unknown action: {action}")
    
    def _handle_response(self, msg: A2AMessage):
        """Maneja respuestas a solicitudes propias"""
        self.on_response(msg)
    
    def _handle_event(self, msg: A2AMessage):
        """Maneja eventos recibidos"""
        event_type = msg.payload.get("event_type")
        data = msg.payload.get("data")
        self.on_event(event_type, data, msg.sender)
    
    def _handle_ping(self, msg: A2AMessage):
        """Responde a ping"""
        pong_msg = A2AMessage(
            sender=self.agent_id,
            receiver=msg.sender,
            msg_type=MessageType.PONG,
            payload={"timestamp": datetime.now().isoformat()}
        )
        self.bus.send_message(pong_msg)
    
    def _handle_pong(self, msg: A2AMessage):
        """Procesa pong recibido"""
        self.on_pong(msg.sender, msg.payload)
    
    # ============================================================
    # MÉTODOS QUE PUEDEN SER SOBRESCRITOS
    # ============================================================
    
    def on_response(self, msg: A2AMessage):
        """Procesa respuestas a solicitudes propias"""
        pass
    
    def on_event(self, event_type: str, data: Any, sender: str):
        """Procesa eventos recibidos"""
        pass
    
    def on_pong(self, sender: str, payload: Dict):
        """Procesa respuesta a ping"""
        pass
    
    def on_error(self, msg: A2AMessage, error: Exception):
        """Maneja errores en procesamiento de mensajes"""
        pass
    
    # ============================================================
    # MÉTODOS DE UTILIDAD
    # ============================================================
    
    def send_request(self, 
                     target_agent: str, 
                     action: str, 
                     params: Dict = None,
                     timeout: float = 30) -> Optional[Dict]:
        """Envía solicitud síncrona a otro agente"""
        self.bus.update_status(self.agent_id, AgentStatus.BUSY)
        try:
            response = self.bus.request(
                sender=self.agent_id,
                receiver=target_agent,
                action=action,
                params=params,
                timeout=timeout
            )
            if response and response.payload.get("success"):
                return response.payload.get("result")
            return None
        finally:
            self.bus.update_status(self.agent_id, AgentStatus.IDLE)
    
    def publish_event(self, event_type: str, data: Any):
        """Publica evento a suscriptores"""
        return self.bus.publish_event(self.agent_id, event_type, data)
    
    def discover_agents(self, capability: str = None) -> List[Dict]:
        """Descubre otros agentes"""
        return self.bus.discover_agents(capability)
    
    def ping_agent(self, agent_id: str, timeout: float = 5) -> bool:
        """Verifica si otro agente está activo"""
        ping_msg = A2AMessage(
            sender=self.agent_id,
            receiver=agent_id,
            msg_type=MessageType.PING,
            payload={}
        )
        return self.bus.send_message(ping_msg)


# ============================================================
# INTERFAZ PARA COMANDOS DEL USUARIO
# ============================================================

# Instancia global del bus
_a2a_bus = None

def get_bus() -> A2ABus:
    global _a2a_bus
    if _a2a_bus is None:
        _a2a_bus = A2ABus()
        _a2a_bus.start()
    return _a2a_bus

def a2a_command(mensaje: str) -> str:
    """Comandos para comunicación entre agentes"""
    
    bus = get_bus()
    
    # Registrar agente
    if mensaje.startswith("registrar agente"):
        import re
        id_match = re.search(r'id\s+(\w+)', mensaje)
        caps_match = re.search(r'capacidades\s+(.+?)(?:\s+metadata|\s*$)', mensaje)
        
        if id_match:
            agent_id = id_match.group(1)
            capabilities = caps_match.group(1).split(",") if caps_match else ["general"]
            caps = [c.strip() for c in capabilities]
            
            success = bus.register_agent(agent_id, caps)
            if success:
                return f"✅ Agente '{agent_id}' registrado con capacidades: {caps}"
            else:
                return f"❌ No se pudo registrar '{agent_id}' (¿ya existe?)"
        return "❌ Uso: registrar agente id [nombre] capacidades [cap1,cap2,...]"
    
    # Listar agentes
    if mensaje == "lista agentes" or mensaje == "agentes":
        agents = bus.discover_agents()
        if not agents:
            return "No hay agentes registrados"
        
        resp = "🤖 **AGENTES REGISTRADOS**\n\n"
        for agent in agents:
            status_icon = "🟢" if agent["status"] == 1 else "🟡" if agent["status"] == 2 else "🔴"
            resp += f"{status_icon} **{agent['id']}**\n"
            resp += f"   Capacidades: {', '.join(agent['capabilities'])}\n"
            resp += f"   Estado: {['OFFLINE', 'IDLE', 'BUSY', 'ERROR'][agent['status']]}\n\n"
        return resp
    
    # Suscribir a evento
    if mensaje.startswith("suscribir"):
        parts = mensaje.split()
        if len(parts) >= 3:
            agent_id = parts[1]
            event_type = parts[2]
            success = bus.subscribe(agent_id, event_type)
            if success:
                return f"✅ Agente '{agent_id}' suscrito a evento '{event_type}'"
        return "❌ Uso: suscribir [agente_id] [evento]"
    
    # Publicar evento
    if mensaje.startswith("publicar evento"):
        import re
        event_match = re.search(r'evento\s+(\w+)', mensaje)
        data_match = re.search(r'data\s+(.+)', mensaje)
        
        if event_match:
            event_type = event_match.group(1)
            data = data_match.group(1) if data_match else {}
            
            delivered = bus.publish_event("system", event_type, {"message": data})
            return f"📡 Evento '{event_type}' publicado. Entregado a {len(delivered)} agente(s): {delivered}"
        return "❌ Uso: publicar evento [tipo] data [contenido]"
    
    # Enviar mensaje directo
    if mensaje.startswith("enviar mensaje"):
        import re
        to_match = re.search(r'para\s+(\w+)', mensaje)
        msg_match = re.search(r'mensaje\s+(.+)', mensaje)
        
        if to_match and msg_match:
            receiver = to_match.group(1)
            content = msg_match.group(1)
            
            msg = A2AMessage(
                sender="usuario",
                receiver=receiver,
                msg_type=MessageType.EVENT,
                payload={"text": content}
            )
            success = bus.send_message(msg)
            if success:
                return f"✅ Mensaje enviado a '{receiver}'"
        return "❌ Uso: enviar mensaje para [agente] mensaje [texto]"
    
    # Estadísticas del bus
    if mensaje == "bus stats" or mensaje == "estadisticas bus":
        stats = bus.get_stats()
        return f"""
📊 **ESTADÍSTICAS DEL BUS A2A**

• Agentes totales: {stats['total_agents']}
• Agentes activos: {stats['active_agents']}
• Suscripciones activas: {stats['total_subscriptions']}
• Mensajes en historial: {stats['message_history_size']}
• Mensajes en cola: {stats['queued_messages']}
"""
    
    return """
🤝 **COMUNICACIÓN ENTRE AGENTES (A2A)**

Comandos:
• `registrar agente id [nombre] capacidades [cap1,cap2,...]` - Registra nuevo agente
• `lista agentes` - Ver todos los agentes registrados
• `suscribir [agente_id] [evento]` - Suscribe agente a eventos
• `publicar evento [tipo] data [contenido]` - Publica evento a suscriptores
• `enviar mensaje para [agente] mensaje [texto]` - Mensaje directo
• `bus stats` - Estadísticas del bus

Para crear agentes personalizados, extiende la clase A2AAgent
"""

skill_a2a = a2a_command