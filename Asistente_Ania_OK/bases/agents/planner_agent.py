"""
bases/agents/planner_agent.py
Agente planificador que coordina tareas y sugiere workflows.
"""

from typing import Dict, List, Any, Optional
import re
from datetime import datetime, timedelta
from .base_agent import BaseAgent

class PlannerAgent(BaseAgent):
    """
    Agente planificador que orquesta tareas complejas
    y sugiere flujos de trabajo multi-agente.
    """
    
    def __init__(self, data_dir):
        super().__init__(
            agent_id="planner_001",
            name="Ania-Planificadora 📋",
            description="Coordina tareas complejas y sugiere flujos multi-agente",
            capabilities=[
                "planificación", "orquestación", "coordinación",
                "workflows", "tareas complejas", "organización",
                "sugerencias multi-agente"
            ],
            data_dir=data_dir
        )
        
        # Conocimiento de workflows
        self.workflows = self._load_workflows()
        
    def _load_workflows(self) -> Dict:
        """Cargar workflows predefinidos"""
        return {
            "noche_anime": {
                "nombre": "🍿 Noche de Anime Perfecta",
                "descripcion": "Organizar una noche temática de anime",
                "steps": [
                    {"agent": "anime_agent", "task": "recomendar_anime", "params": {"genre": "isekai"}},
                    {"agent": "coffee_agent", "task": "sugerir_snacks", "params": {"type": "anime_night"}},
                    {"agent": "emotional_agent", "task": "crear_ambiente", "params": {"mood": "acogedor"}}
                ],
                "estimated_time": "3-4 horas",
                "completion_message": "¡Listo! Tienes anime, snacks y el ambiente perfecto. ¡A disfrutar! 🎌"
            },
            "mañana_productiva": {
                "nombre": "☀️ Mañana Productiva",
                "descripcion": "Planificar una mañana de trabajo enfocado",
                "steps": [
                    {"agent": "coffee_agent", "task": "preparar_cafe", "params": {"method": "pour_over", "intensity": "alta"}},
                    {"agent": "planner_agent", "task": "organizar_tareas", "params": {"priorities": ["importante", "urgente"]}},
                    {"agent": "emotional_agent", "task": "motivacion_inicial", "params": {}}
                ],
                "estimated_time": "4 horas",
                "completion_message": "Café listo, tareas organizadas, mentalidad positiva. ¡A por ello! 💪"
            },
            "momento_relax": {
                "nombre": "🧘 Momento de Relax",
                "descripcion": "Crear un espacio de calma y bienestar",
                "steps": [
                    {"agent": "coffee_agent", "task": "preparar_infusion", "params": {"type": "relajante"}},
                    {"agent": "emotional_agent", "task": "ejercicio_respiracion", "params": {"duracion": 5}},
                    {"agent": "emotional_agent", "task": "practicar_gratitud", "params": {}}
                ],
                "estimated_time": "30 minutos",
                "completion_message": "Momento de calma creado. Respira, siente, agradece. 🌿"
            },
            "aprender_tema": {
                "nombre": "📚 Sesión de Aprendizaje",
                "descripcion": "Aprender sobre un tema específico",
                "steps": [
                    {"agent": "planner_agent", "task": "estructurar_aprendizaje", "params": {"tema": "auto"}},
                    {"agent": "emotional_agent", "task": "motivacion_aprendizaje", "params": {}},
                    {"agent": "coffee_agent", "task": "sugerir_bebida_estudio", "params": {}}
                ],
                "estimated_time": "1-2 horas",
                "completion_message": "Estructura lista, motivación alta, bebida preparada. ¡A aprender! 📖"
            }
        }
    
    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar solicitud de planificación
        """
        request_lower = request.lower()
        response_data = {
            "response": "",
            "confidence": 0.0,
            "requires_collaboration": True,
            "suggested_agents": [],
            "data": {}
        }
        
        # Detectar tipo de planificación
        if "noche" in request_lower and "anime" in request_lower:
            response_data = self._plan_workflow("noche_anime", context)
            
        elif "mañana" in request_lower and ("productiva" in request_lower or "trabajo" in request_lower):
            response_data = self._plan_workflow("mañana_productiva", context)
            
        elif "relax" in request_lower or "calma" in request_lower or "descanso" in request_lower:
            response_data = self._plan_workflow("momento_relax", context)
            
        elif "aprender" in request_lower or "estudiar" in request_lower:
            response_data = self._plan_workflow("aprender_tema", context)
            
        elif "organizar" in request_lower or "planificar" in request_lower:
            response_data = self._handle_custom_planning(request_lower, context)
            
        else:
            response_data = self._handle_general_planning(request_lower, context)
        
        return response_data
    
    def _plan_workflow(self, workflow_id: str, context: Dict) -> Dict:
        """Planificar un workflow predefinido"""
        workflow = self.workflows.get(workflow_id)
        
        if not workflow:
            return self._handle_general_planning("", context)
        
        # Personalizar según contexto
        user_name = context.get("user_name", "")
        user_emotion = context.get("user_emotion", "neutral")
        
        response = f"**{workflow['nombre']}**\n"
        response += f"_{workflow['descripcion']}_\n\n"
        response += "**Pasos sugeridos:**\n"
        
        for i, step in enumerate(workflow["steps"], 1):
            agent_name = step["agent"].replace("_agent", "").capitalize()
            response += f"{i}. 🤖 **{agent_name}**: {step['task'].replace('_', ' ')}\n"
        
        response += f"\n⏱️ Tiempo estimado: {workflow['estimated_time']}\n"
        
        if user_name:
            response += f"\n{user_name}, ¿quieres que empecemos? Puedo ir guiándote paso a paso."
        else:
            response += "\n¿Quieres que empecemos? Puedo ir guiándote paso a paso."
        
        # Extraer agentes sugeridos del workflow
        suggested_agents = list(set([step["agent"] for step in workflow["steps"]]))
        
        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": True,
            "suggested_agents": suggested_agents,
            "data": {"workflow": workflow},
            "type": "workflow_plan"
        }
    
    def _handle_custom_planning(self, query: str, context: Dict) -> Dict:
        """Manejar planificación personalizada"""
        response = "📋 **Planificación personalizada**\n\n"
        
        # Extraer posibles elementos del query
        has_time = re.search(r'(\d+)\s*(hora|minuto|min)', query)
        has_topic = any(word in query for word in ["anime", "café", "trabajo", "estudio", "relax"])
        
        if has_time:
            time_num = has_time.group(1)
            time_unit = has_time.group(2)
            response += f"Entiendo que tienes {time_num} {time_unit}(s) disponibles.\n\n"
        
        if has_topic:
            response += "Basado en tu interés, podría sugerirte:\n"
            if "anime" in query:
                response += "• Ver un par de episodios de un anime recomendado\n"
                response += "• Preparar snacks temáticos\n"
                response += "• Compartir impresiones después\n"
            if "café" in query:
                response += "• Preparar un café con método manual\n"
                response += "• Aprender sobre el origen de los granos\n"
                response += "• Hornear algo para acompañar\n"
        else:
            response += "Cuéntame más sobre qué te gustaría planificar. ¿Es para trabajo, estudio, relax o entretenimiento?\n"
            response += "Puedo ayudarte a organizar casi cualquier actividad."
        
        return {
            "response": response,
            "confidence": 0.7,
            "requires_collaboration": True,
            "suggested_agents": ["emotional_agent"],
            "data": {"custom_query": query},
            "type": "custom_planning"
        }
    
    def _handle_general_planning(self, query: str, context: Dict) -> Dict:
        """Manejar consultas generales de planificación"""
        response = "🤔 **¿Necesitas ayuda con algo específico?**\n\n"
        response += "Puedo ayudarte a planificar:\n"
        response += "• 🎌 **Noche de anime**: Elige género, prepara snacks, crea ambiente\n"
        response += "• ☕ **Mañana productiva**: Café perfecto, organización de tareas, motivación\n"
        response += "• 🧘 **Momento relax**: Infusión, ejercicios de respiración, gratitud\n"
        response += "• 📚 **Sesión de estudio**: Estructura, motivación, bebida adecuada\n\n"
        response += "¿Cuál de estos te interesa? O dime qué tienes en mente y lo adaptamos."
        
        return {
            "response": response,
            "confidence": 0.8,
            "requires_collaboration": True,
            "suggested_agents": list(self.workflows.keys()),
            "data": {},
            "type": "general_planning"
        }
    
    def get_specialization_info(self) -> Dict[str, Any]:
        """Obtener información de especialización"""
        return {
            "available_workflows": len(self.workflows),
            "workflow_names": [w["nombre"] for w in self.workflows.values()],
            "coordination_accuracy": self.confidence_levels.get("coordination", 0.6)
        }