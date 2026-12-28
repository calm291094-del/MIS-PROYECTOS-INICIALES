"""
agent_orchestrator.py - Orquestador de agentes con sistema de activación
Permite activar/desactivar agentes individualmente
"""

import logging
import json
from datetime import datetime
from pathlib import Path
import threading
import time


class AgentOrchestrator:
    """
    Orquestador de agentes - Versión con agentes activables
    
    CARACTERÍSTICAS:
    - Los agentes pueden activarse/desactivarse individualmente
    - La configuración se guarda en archivo
    - Interfaz para control desde el chat
    """
    
    def __init__(self, data_dir="data", config_dir="config"):
        """
        Inicializar el orquestador
        
        Args:
            data_dir: Directorio para datos persistentes
            config_dir: Directorio para archivos de configuración
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Archivo de configuración de agentes
        self.config_file = self.config_dir / "agentes_config.json"
        
        # Lista de agentes registrados (cada agente tiene un estado "enabled")
        self.agents = []
        
        # Estadísticas
        self.stats = {
            "total_messages": 0,
            "usage_by_agent": {},
            "collaborations": 0,
            "last_agent": None,
            "start_time": datetime.now().isoformat()
        }
        
        # Memoria de conversaciones
        self.memory = []
        self.memory_file = self.data_dir / "agent_memory.json"
        
        # Logger
        self.logger = logging.getLogger("AgentOrchestrator")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Cargar memoria y configuración
        self._load_memory()
        self._load_config()
        
        self.logger.info("=" * 50)
        self.logger.info("🤖 AGENT ORCHESTRATOR INICIALIZADO")
        self.logger.info("=" * 50)
    
    def _load_memory(self):
        """Cargar memoria de conversaciones anteriores"""
        try:
            if self.memory_file.exists():
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    self.memory = json.load(f)
                self.logger.info(f"📂 Memoria cargada: {len(self.memory)} conversaciones")
        except Exception as e:
            self.logger.error(f"Error cargando memoria: {e}")
            self.memory = []
    
    def _save_memory(self):
        """Guardar memoria en archivo"""
        try:
            # Limitar memoria a las últimas 100 conversaciones
            memory_to_save = self.memory[-100:]
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory_to_save, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando memoria: {e}")
    
    def _load_config(self):
        """Cargar configuración de agentes (qué agentes están activos)"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                    # No aplicamos la configuración todavía (los agentes no están registrados)
                    # Guardamos para aplicar cuando se registren
                    self.pending_config = config.get("enabled_agents", {})
                    self.logger.info(f"📂 Configuración cargada: {len(self.pending_config)} agentes configurados")
            else:
                self.pending_config = {}
        except Exception as e:
            self.logger.error(f"Error cargando configuración: {e}")
            self.pending_config = {}
    
    def _save_config(self):
        """Guardar configuración de agentes"""
        try:
            config = {
                "enabled_agents": {
                    agent["name"]: agent["enabled"] 
                    for agent in self.agents
                },
                "last_updated": datetime.now().isoformat()
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.logger.info("💾 Configuración guardada")
        except Exception as e:
            self.logger.error(f"Error guardando configuración: {e}")
    
    # ==================== REGISTRO DE AGENTES ====================
    
    def register_agent(self, agent_instance, name=None, priority=1, 
                       agent_type="specialized", enabled_by_default=True):
        """
        Registrar un agente en el orquestador
        
        Args:
            agent_instance: Instancia del agente
            name: Nombre para identificar el agente
            priority: Prioridad (1-10, mayor = más prioridad)
            agent_type: Tipo de agente
            enabled_by_default: Si el agente debe estar activo por defecto
        
        Returns:
            bool: True si se registró correctamente
        """
        if not name:
            # Intentar obtener nombre del agente
            if hasattr(agent_instance, 'name'):
                name = agent_instance.name
            elif hasattr(agent_instance, 'agent_id'):
                name = agent_instance.agent_id
            else:
                name = f"Agent_{len(self.agents)}"
        
        # Verificar si ya existe
        for a in self.agents:
            if a["name"] == name:
                self.logger.warning(f"⚠️ Agente {name} ya registrado")
                return False
        
        # Determinar si el agente debe estar activo
        # Prioridad: 1. Config guardada, 2. enabled_by_default
        enabled = enabled_by_default
        if hasattr(self, 'pending_config') and name in self.pending_config:
            enabled = self.pending_config[name]
        
        # Registrar agente
        self.agents.append({
            "instance": agent_instance,
            "name": name,
            "priority": priority,
            "type": agent_type,
            "enabled": enabled,  # NUEVO: estado activo/inactivo
            "uses": 0,
            "register_date": datetime.now().isoformat(),
            "last_use": None,
            "success_rate": 0.5,
            "total_responses": 0,
            "successful_responses": 0
        })
        
        self.stats["usage_by_agent"][name] = 0
        
        estado = "ACTIVO" if enabled else "INACTIVO"
        self.logger.info(f"✅ Agente registrado: {name} ({estado}) [tipo: {agent_type}, prioridad: {priority}]")
        
        # Guardar configuración actualizada
        self._save_config()
        
        return True
    
    # ==================== CONTROL DE ACTIVACIÓN ====================
    
    def enable_agent(self, name):
        """
        Activar un agente
        
        Args:
            name: Nombre del agente
            
        Returns:
            bool: True si se activó correctamente
        """
        for agent in self.agents:
            if agent["name"] == name:
                if not agent["enabled"]:
                    agent["enabled"] = True
                    self.logger.info(f"✅ Agente '{name}' ACTIVADO")
                    self._save_config()
                    return True
                else:
                    self.logger.info(f"ℹ️ Agente '{name}' ya estaba activo")
                    return True
        self.logger.warning(f"⚠️ Agente '{name}' no encontrado")
        return False
    
    def disable_agent(self, name):
        """
        Desactivar un agente
        
        Args:
            name: Nombre del agente
            
        Returns:
            bool: True si se desactivó correctamente
        """
        for agent in self.agents:
            if agent["name"] == name:
                if agent["enabled"]:
                    agent["enabled"] = False
                    self.logger.info(f"⏸️ Agente '{name}' DESACTIVADO")
                    self._save_config()
                    return True
                else:
                    self.logger.info(f"ℹ️ Agente '{name}' ya estaba inactivo")
                    return True
        self.logger.warning(f"⚠️ Agente '{name}' no encontrado")
        return False
    
    def toggle_agent(self, name):
        """
        Cambiar estado de un agente (activo ↔ inactivo)
        
        Args:
            name: Nombre del agente
            
        Returns:
            bool: Nuevo estado (True=activo, False=inactivo)
        """
        for agent in self.agents:
            if agent["name"] == name:
                agent["enabled"] = not agent["enabled"]
                estado = "ACTIVADO" if agent["enabled"] else "DESACTIVADO"
                self.logger.info(f"🔄 Agente '{name}' {estado}")
                self._save_config()
                return agent["enabled"]
        self.logger.warning(f"⚠️ Agente '{name}' no encontrado")
        return False
    
    def get_enabled_agents(self):
        """
        Obtener lista de agentes activos
        
        Returns:
            list: Agentes activos
        """
        return [a for a in self.agents if a["enabled"]]
    
    def get_disabled_agents(self):
        """
        Obtener lista de agentes inactivos
        
        Returns:
            list: Agentes inactivos
        """
        return [a for a in self.agents if not a["enabled"]]
    
    # ==================== PROCESAMIENTO DE MENSAJES ====================
    
    def process_request(self, message, context=None, mode="intelligent"):
        """
        Procesar un mensaje usando SOLO los agentes ACTIVOS
        
        Args:
            message: Texto del usuario
            context: Diccionario con contexto adicional
            mode: "intelligent", "collaborative", "fast"
        
        Returns:
            dict: Resultado con respuesta y metadata
        """
        self.stats["total_messages"] += 1
        
        # Filtrar solo agentes ACTIVOS
        active_agents = self.get_enabled_agents()
        
        if not active_agents:
            return self._response_no_active_agents()
        
        self.logger.info(f"📨 Procesando mensaje con {len(active_agents)} agente(s) activo(s)")
        
        # Según el modo, procesar diferente
        if mode == "fast":
            return self._process_fast(message, context, active_agents)
        elif mode == "collaborative":
            return self._process_collaborative(message, context, active_agents)
        else:  # intelligent
            return self._process_intelligent(message, context, active_agents)
    
    def _process_intelligent(self, message, context, active_agents):
        """
        Modo inteligente con agentes activos
        """
        results = []
        
        for agent_info in active_agents:
            agent = agent_info["instance"]
            name = agent_info["name"]
            
            try:
                confidence = self._calculate_agent_confidence(agent, agent_info, message)
                result = self._process_agent_message(agent, message, context)
                
                if result and "response" in result:
                    results.append({
                        "name": name,
                        "response": result["response"],
                        "confidence": confidence,
                        "priority": agent_info["priority"],
                        "score": confidence * agent_info["priority"],
                        "metadata": result,
                        "agent_info": agent_info
                    })
                    
            except Exception as e:
                self.logger.error(f"Error con agente {name}: {e}")
        
        if not results:
            return self._response_no_results()
        
        best = max(results, key=lambda x: x["score"])
        
        # Actualizar estadísticas
        self.stats["usage_by_agent"][best["name"]] = self.stats["usage_by_agent"].get(best["name"], 0) + 1
        self.stats["last_agent"] = best["name"]
        
        for agent_info in self.agents:
            if agent_info["name"] == best["name"]:
                agent_info["uses"] += 1
                agent_info["last_use"] = datetime.now().isoformat()
                agent_info["total_responses"] += 1
                agent_info["successful_responses"] += 1
                agent_info["success_rate"] = agent_info["successful_responses"] / agent_info["total_responses"]
        
        # Guardar en memoria
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "response": best["response"],
            "agent": best["name"],
            "confidence": best["confidence"],
            "mode": "intelligent"
        })
        
        self._save_memory()
        
        self.logger.info(f"🤖 Mejor agente: {best['name']} (confianza: {best['confidence']:.2f})")
        
        return {
            "type": "single_agent",
            "primary_agent": best["name"],
            "response": best["response"],
            "confidence": best["confidence"],
            "agents_involved": [best["name"]],
            "mode": "intelligent",
            "data": best["metadata"]
        }
    
    def _process_collaborative(self, message, context, active_agents):
        """
        Modo colaborativo con agentes activos
        """
        self.stats["collaborations"] += 1
        
        responses = []
        
        for agent_info in active_agents:
            agent = agent_info["instance"]
            name = agent_info["name"]
            
            try:
                result = self._process_agent_message(agent, message, context)
                
                if result and "response" in result:
                    confidence = self._calculate_agent_confidence(agent, agent_info, message)
                    
                    responses.append({
                        "name": name,
                        "response": result["response"],
                        "confidence": confidence
                    })
                    
                    agent_info["uses"] += 1
                    agent_info["total_responses"] += 1
                    
            except Exception as e:
                self.logger.error(f"Error en colaboración con {name}: {e}")
        
        if not responses:
            return self._response_no_results()
        
        if len(responses) == 1:
            final_response = responses[0]["response"]
            agents_involved = [responses[0]["name"]]
        else:
            responses.sort(key=lambda x: x["confidence"], reverse=True)
            final_response = f"{responses[0]['response']}\n\n"
            final_response += "*También...*\n"
            for r in responses[1:4]:
                final_response += f"• {r['response']}\n"
            agents_involved = [r["name"] for r in responses]
        
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "response": final_response,
            "agents": agents_involved,
            "mode": "collaborative"
        })
        
        self._save_memory()
        
        return {
            "type": "collaborative",
            "agents_involved": agents_involved,
            "response": final_response,
            "mode": "collaborative",
            "agent_responses": responses[:3]
        }
    
    def _process_fast(self, message, context, active_agents):
        """
        Modo rápido con agentes activos
        """
        sorted_agents = sorted(active_agents, key=lambda x: x["priority"], reverse=True)
        
        for agent_info in sorted_agents:
            agent = agent_info["instance"]
            name = agent_info["name"]
            
            try:
                result = self._process_agent_message(agent, message, context)
                
                if result and "response" in result:
                    self.stats["usage_by_agent"][name] = self.stats["usage_by_agent"].get(name, 0) + 1
                    agent_info["uses"] += 1
                    agent_info["last_use"] = datetime.now().isoformat()
                    agent_info["total_responses"] += 1
                    
                    return {
                        "type": "single_agent",
                        "primary_agent": name,
                        "response": result["response"],
                        "confidence": result.get("confidence", 0.5),
                        "agents_involved": [name],
                        "mode": "fast"
                    }
            except:
                continue
        
        return self._response_no_results()
    
    def _process_agent_message(self, agent, message, context):
        """
        Procesar mensaje con un agente específico - VERSIÓN CORREGIDA
        """
        try:
            # Intentar diferentes métodos que pueden tener los agentes
            if hasattr(agent, 'process_request'):
                result = agent.process_request(message, context or {})
            elif hasattr(agent, 'procesar_mensaje'):
                result = agent.procesar_mensaje(message, context)
            elif hasattr(agent, 'generate_response'):
                result = {"response": agent.generate_response(message)}
            elif hasattr(agent, 'buscar_respuesta'):
                result = {"response": agent.buscar_respuesta(message)}
            else:
                self.logger.warning(f"⚠️ Agente {agent} no tiene método reconocido")
                return None
        
            # Verificar que el resultado tenga el campo 'response'
            if result and isinstance(result, dict):
                if 'response' in result:
                    return result
                else:
                    # Si no tiene 'response' pero tiene otro campo, convertirlo
                    self.logger.warning(f"⚠️ Agente devolvió resultado sin 'response': {result.keys()}")
                    # Intentar extraer respuesta de otros campos comunes
                    if 'respuesta' in result:
                        return {'response': result['respuesta']}
                    elif 'text' in result:
                        return {'response': result['text']}
                    elif 'message' in result:
                        return {'response': result['message']}
                    else:
                        # Último recurso: convertir todo a string
                        return {'response': str(result)}
        
            return None
            
        except Exception as e:
            self.logger.error(f"Error procesando mensaje con agente: {e}")
            return None
    
    def _calculate_agent_confidence(self, agent, agent_info, message=None):
        """Calcular confianza de un agente"""
        if hasattr(agent, 'get_confidence'):
            return agent.get_confidence()
        if hasattr(agent, 'get_confianza'):
            return agent.get_confianza()
        
        if agent_info["total_responses"] > 0:
            base_confidence = agent_info["success_rate"]
        else:
            base_confidence = 0.5
        
        usage_factor = min(0.3, agent_info["uses"] / 100)
        return min(0.95, base_confidence + usage_factor)
    
    def _response_no_active_agents(self):
        """Respuesta cuando no hay agentes activos"""
        return {
            "type": "error",
            "response": "No hay agentes activos. Usa el comando /agentes para ver y activar agentes.",
            "primary_agent": None,
            "confidence": 0,
            "agents_involved": []
        }
    
    def _response_no_results(self):
        """Respuesta cuando ningún agente pudo procesar"""
        return {
            "type": "error",
            "response": "Lo siento, ningún agente activo pudo procesar tu mensaje. Asegúrate de que al menos el agente JSON esté activo.",
            "primary_agent": None,
            "confidence": 0,
            "agents_involved": []
        }
    
    # ==================== MÉTODOS DE CONSULTA ====================
    
    def get_agent_status(self):
        """
        Obtener estado detallado de todos los agentes (activos e inactivos)
        """
        status = {}
        
        for agent_info in self.agents:
            agent = agent_info["instance"]
            name = agent_info["name"]
            
            confidence = self._calculate_agent_confidence(agent, agent_info)
            
            # Determinar estado visual
            if not agent_info["enabled"]:
                status_emoji = "⏸️"
                state = "disabled"
            elif confidence > 0.7:
                status_emoji = "✅"
                state = "active"
            elif confidence > 0.4:
                status_emoji = "⚠️"
                state = "limited"
            else:
                status_emoji = "⚪"
                state = "inactive"
            
            # Obtener estadísticas del agente
            agent_stats = {}
            if hasattr(agent, 'get_statistics'):
                try:
                    agent_stats = agent.get_statistics()
                except:
                    pass
            elif hasattr(agent, 'get_estadisticas'):
                try:
                    agent_stats = agent.get_estadisticas()
                except:
                    pass
            
            # Obtener descripción
            description = "Sin descripción"
            if hasattr(agent, 'description'):
                description = agent.description
            elif hasattr(agent, 'descripcion'):
                description = agent.descripcion
            
            # Obtener capacidades
            capabilities = []
            if hasattr(agent, 'capabilities'):
                capabilities = agent.capabilities
            elif hasattr(agent, 'get_specialization_info'):
                try:
                    spec = agent.get_specialization_info()
                    if isinstance(spec, dict):
                        capabilities = list(spec.keys())
                except:
                    pass
            
            status[name] = {
                "name": name,
                "type": agent_info["type"],
                "priority": agent_info["priority"],
                "enabled": agent_info["enabled"],
                "uses": agent_info["uses"],
                "confidence": round(confidence, 2),
                "confidence_percent": round(confidence * 100, 1),
                "state": state,
                "status_emoji": status_emoji,
                "last_use": agent_info["last_use"],
                "register_date": agent_info["register_date"],
                "success_rate": round(agent_info["success_rate"] * 100, 1),
                "statistics": agent_stats,
                "description": description,
                "capabilities": capabilities[:5]
            }
        
        return status
    
    def get_statistics(self):
        """Obtener estadísticas del orquestador"""
        start = datetime.fromisoformat(self.stats["start_time"])
        active_time = (datetime.now() - start).total_seconds()
        hours = int(active_time // 3600)
        minutes = int((active_time % 3600) // 60)
        
        enabled_count = len(self.get_enabled_agents())
        disabled_count = len(self.get_disabled_agents())
        
        return {
            "total_messages": self.stats["total_messages"],
            "agents_registered": len(self.agents),
            "agents_enabled": enabled_count,
            "agents_disabled": disabled_count,
            "usage_by_agent": self.stats["usage_by_agent"],
            "collaborations": self.stats["collaborations"],
            "last_agent": self.stats["last_agent"],
            "active_memory": len(self.memory),
            "active_time": f"{hours}h {minutes}m",
            "start_time": self.stats["start_time"]
        }
    
    # ==================== MÉTODOS DE PERSISTENCIA ====================
    
    def save_state(self):
        """Guardar estado del orquestador"""
        try:
            state_file = self.data_dir / "orchestrator_state.json"
            state = {
                "stats": self.stats,
                "agents": [
                    {
                        "name": a["name"],
                        "priority": a["priority"],
                        "type": a["type"],
                        "enabled": a["enabled"],
                        "uses": a["uses"],
                        "register_date": a["register_date"],
                        "last_use": a["last_use"],
                        "success_rate": a["success_rate"],
                        "total_responses": a["total_responses"],
                        "successful_responses": a["successful_responses"]
                    }
                    for a in self.agents
                ]
            }
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
            self.logger.info("💾 Estado guardado")
            return True
        except Exception as e:
            self.logger.error(f"Error guardando estado: {e}")
            return False
    
    def stop(self):
        """Detener el orquestador"""
        self.save_state()
        self._save_memory()
        self._save_config()
        self.logger.info("🛑 Agent Orchestrator detenido")