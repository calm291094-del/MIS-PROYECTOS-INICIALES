# AgentTrabajadores/meeting_room.py
"""
Sistema de reuniones entre agentes con debate realista y generación de informes
"""

import asyncio
import random
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
import json


class MeetingRoom:
    """
    Sala de reuniones donde los agentes pueden:
    - Tener debates estructurados
    - Asignar roles (moderador, presentador, crítico)
    - Generar informes detallados al final
    - Votar y llegar a conclusiones
    """
    
    def __init__(self, ceo_agent, agents: Dict[str, Any]):
        self.ceo = ceo_agent
        self.agents = agents
        self.meeting_history = []
        self.meeting_reports = []
        
        # Roles posibles en una reunión
        self.roles = {
            "moderador": "Dirige la reunión, da la palabra, controla tiempos",
            "presentador": "Expone el tema principal y datos clave",
            "critico": "Cuestiona y busca puntos débiles en argumentos",
            "analista": "Aporta datos y análisis objetivos",
            "sintetizador": "Resume conclusiones y propone acciones"
        }
    
    async def conduct_meeting(self, topic: str, duration_minutes: int = 15, 
                               agents_to_include: List[str] = None) -> Dict[str, Any]:
        """
        Conduce una reunión entre agentes sobre un tema específico
        """
        print(f"\n{'='*60}")
        print(f"📋 INICIANDO REUNIÓN: {topic.upper()}")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏱️ Duración estimada: {duration_minutes} minutos")
        print(f"{'='*60}\n")
        
        # Seleccionar agentes participantes
        if agents_to_include:
            participants = [self.agents[a] for a in agents_to_include if a in self.agents]
        else:
            # Seleccionar agentes relevantes al tema
            participants = await self._select_relevant_agents(topic)
        
        # Asignar roles aleatoriamente
        assignment = self._assign_roles(participants)
        
        # Registrar inicio de reunión
        meeting_record = {
            "topic": topic,
            "start_time": datetime.now().isoformat(),
            "participants": [p.name for p in participants],
            "roles": {p.name: role for p, role in assignment.items()},
            "duration_minutes": duration_minutes,
            "discussion_points": [],
            "conclusions": [],
            "final_report": ""
        }
        
        # Fase 1: Apertura del moderador
        moderator = self._get_agent_by_role(assignment, "moderador")
        if moderator:
            opening = await self._generate_meeting_opening(moderator, topic)
            print(f"🎙️ {moderator.name} (Moderador): {opening}")
            meeting_record["discussion_points"].append({"speaker": moderator.name, "role": "moderador", "content": opening})
        
        # Fase 2: Presentación del tema
        presenter = self._get_agent_by_role(assignment, "presentador")
        if presenter:
            presentation = await self._generate_presentation(presenter, topic)
            print(f"📊 {presenter.name} (Presentador): {presentation}")
            meeting_record["discussion_points"].append({"speaker": presenter.name, "role": "presentador", "content": presentation})
        
        # Fase 3: Debate abierto (todos participan)
        print(f"\n💬 DEBATE ABIERTO:\n{'-'*40}")
        
        debate_points = []
        for i in range(min(duration_minutes // 2, 5)):  # Máximo 5 intervenciones para demo
            for agent in participants:
                if agent.name == moderator.name:
                    continue
                
                # Cada agente da su opinión
                role = assignment.get(agent, "participante")
                opinion = await self._generate_opinion(agent, topic, role)
                print(f"🗣️ {agent.name} ({role}): {opinion[:200]}...")
                debate_points.append({"speaker": agent.name, "role": role, "opinion": opinion})
                
                await asyncio.sleep(random.uniform(1, 2))
        
        meeting_record["discussion_points"].extend(debate_points)
        
        # Fase 4: Síntesis y conclusiones
        synthesizer = self._get_agent_by_role(assignment, "sintetizador")
        if synthesizer:
            synthesis = await self._generate_synthesis(synthesizer, debate_points, topic)
            print(f"\n📝 {synthesizer.name} (Sintetizador): {synthesis}")
            meeting_record["conclusions"].append(synthesis)
        
        # Fase 5: Cierre del moderador
        if moderator:
            closing = await self._generate_meeting_closing(moderator, topic, debate_points)
            print(f"\n🎙️ {moderator.name} (Moderador): {closing}")
            meeting_record["discussion_points"].append({"speaker": moderator.name, "role": "moderador", "content": closing})
        
        # Generar informe final detallado
        final_report = await self._generate_final_report(meeting_record, debate_points)
        meeting_record["final_report"] = final_report
        
        # Guardar reunión
        self.meeting_history.append(meeting_record)
        self.meeting_reports.append(final_report)
        
        # Guardar en archivo
        self._save_meeting_report(meeting_record)
        
        print(f"\n{'='*60}")
        print(f"✅ REUNIÓN FINALIZADA")
        print(f"{'='*60}\n")
        
        return meeting_record
    
    async def _select_relevant_agents(self, topic: str) -> List[Any]:
        """Selecciona agentes relevantes para el tema"""
        topic_lower = topic.lower()
        relevant = []
        
        # Mapeo de temas a agentes
        topic_agent_mapping = {
            "laboral": ["Yamila Pérez", "Roberto Carballo"],
            "economia": ["Alejandro Fuentes", "Isabel Montero", "Yamila Pérez"],
            "inversion": ["Alejandro Fuentes", "Isabel Montero"],
            "tecnologia": ["Carlos Rodríguez", "Ania", "Luis Enrique Toledo"],
            "ciberseguridad": ["Luis Enrique Toledo", "Carlos Rodríguez", "Daniel Herrera"],
            "redes": ["Marta Capote", "Carlos Rodríguez"],
            "legal": ["Roberto Carballo", "Yamila Pérez"],
            "cafe": ["Ania"],
            "anime": ["Ania"],
            "astronomia": ["Ania"]
        }
        
        # Buscar agentes por tema
        for keyword, agent_names in topic_agent_mapping.items():
            if keyword in topic_lower:
                for name in agent_names:
                    if name in self.agents:
                        relevant.append(self.agents[name])
                break
        
        # Agregar CEO si no hay suficientes
        if len(relevant) < 3:
            relevant.append(self.ceo)
        
        # Agregar Aprendiz Hiperactivo como apoyo
        if "Aprendiz Hiperactivo" in self.agents and self.agents["Aprendiz Hiperactivo"] not in relevant:
            relevant.append(self.agents["Aprendiz Hiperactivo"])
        
        return relevant[:6]  # Máximo 6 participantes
    
    def _assign_roles(self, participants: List[Any]) -> Dict[Any, str]:
        """Asigna roles a los participantes"""
        assignment = {}
        roles_copy = list(self.roles.keys())
        
        for i, participant in enumerate(participants):
            if i == 0 and len(participants) > 1:
                assignment[participant] = "moderador"
                roles_copy.remove("moderador")
            elif i == 1:
                assignment[participant] = "presentador"
                if "presentador" in roles_copy:
                    roles_copy.remove("presentador")
            elif i == 2:
                assignment[participant] = "critico"
                if "critico" in roles_copy:
                    roles_copy.remove("critico")
            elif roles_copy:
                assignment[participant] = roles_copy.pop(0)
            else:
                assignment[participant] = "participante"
        
        return assignment
    
    def _get_agent_by_role(self, assignment: Dict, role: str) -> Optional[Any]:
        """Obtiene agente por rol"""
        for agent, assigned_role in assignment.items():
            if assigned_role == role:
                return agent
        return None
    
    async def _generate_meeting_opening(self, agent, topic: str) -> str:
        """Genera apertura de reunión"""
        openings = [
            f"Buenos días a todos. Hoy nos reunimos para analizar {topic}. Agradezco su participación.",
            f"Iniciamos esta sesión. El tema de hoy es {topic}. ¿Alguien tiene algún comentario inicial?",
            f"Damos inicio a la reunión. Trataremos {topic}. Por favor, mantengamos un debate constructivo."
        ]
        return random.choice(openings)
    
    async def _generate_presentation(self, agent, topic: str) -> str:
        """Genera presentación del tema"""
        # Obtener conocimiento relevante del agente
        knowledge = AGENT_KNOWLEDGE.get(agent.name, {}).get("conocimientos", {})
        
        presentation = f"Voy a presentar el contexto sobre {topic}. "
        
        # Añadir datos específicos según especialidad
        if "economia" in topic.lower() and hasattr(agent, 'name'):
            presentation += "Según datos económicos recientes, el PIB cubano muestra tendencias variables..."
        elif "laboral" in topic.lower():
            presentation += "El Código de Trabajo cubano establece las normas fundamentales..."
        elif "tecnologia" in topic.lower():
            presentation += "En tecnología, las tendencias actuales apuntan a la inteligencia artificial..."
        else:
            presentation += "He preparado un análisis preliminar basado en documentos disponibles..."
        
        return presentation
    
    async def _generate_opinion(self, agent, topic: str, role: str) -> str:
        """Genera opinión de un agente según su rol"""
        templates_by_role = {
            "critico": [
                f"Punto importante a considerar: creo que falta considerar (sin mencionar) en este análisis...",
                f"Desde mi perspectiva como {agent.role}, creo que hay un aspecto que no se ha mencionado..."
            ],
            "analista": [
                f"Según los datos que manejamos, esto es consistente con...",
                f"Analizando objetivamente, los factores clave son..."
            ],
            "presentador": [
                f"Para complementar lo dicho, hay evidencia de que...",
                f"Un dato relevante que no mencioné antes..."
            ],
            "participante": [
                f"Me parece un tema importante porque...",
                f"En mi experiencia, esto afecta directamente a..."
            ]
        }
        
        templates = templates_by_role.get(role, templates_by_role["participante"])
        base_opinion = random.choice(templates)
        
        # Personalizar con especialidad del agente
        specialties = {
            "Recursos Humanos": "Desde RRHH, el impacto principal es en el clima laboral y la productividad.",
            "Inversiones": "Como asesor de inversiones, el retorno económico es el factor determinante.",
            "Economista": "Económicamente, los incentivos y la estructura de mercado son clave.",
            "Abogado": "Legalmente, hay que considerar el marco normativo aplicable.",
            "Técnico": "Técnicamente, la viabilidad depende de la infraestructura disponible."
        }
        
        specialty_opinion = specialties.get(agent.role, "")
        if specialty_opinion and random.random() < 0.5:
            return f"{specialty_opinion} {base_opinion}"
        
        return base_opinion
    
    async def _generate_synthesis(self, agent, debate_points: List, topic: str) -> str:
        """Genera síntesis del debate"""
        synthesis = f"Resumiendo el debate sobre {topic}: "
        
        # Extraer puntos principales del debate
        main_points = []
        for point in debate_points[-3:]:  # Últimas 3 intervenciones
            opinion = point.get("opinion", "")[:100]
            if opinion:
                main_points.append(f"• {opinion}...")
        
        if main_points:
            synthesis += "\n" + "\n".join(main_points)
        else:
            synthesis += "Hemos tenido un intercambio productivo de ideas. "
        
        synthesis += "\n¿Alguien quiere añadir algo más antes de cerrar?"
        
        return synthesis
    
    async def _generate_meeting_closing(self, agent, topic: str, debate_points: List) -> str:
        """Genera cierre de reunión"""
        closings = [
            f"Gracias a todos por su participación. Para la próxima reunión, profundizaremos en los aspectos que quedaron pendientes.",
            f"Cierro esta sesión. Ha sido productiva. Se enviará un informe con las conclusiones.",
            f"Con esto damos por terminada la reunión. Felicito al equipo por su aporte."
        ]
        return random.choice(closings)
    
    async def _generate_final_report(self, meeting_record: Dict, debate_points: List) -> str:
        """Genera informe final detallado de la reunión"""
        topic = meeting_record["topic"]
        participants = meeting_record["participants"]
        conclusions = meeting_record.get("conclusions", [])
        
        # Extraer puntos clave de debate
        key_points = []
        for point in debate_points:
            opinion = point.get("opinion", "")
            if len(opinion) > 20:
                key_points.append(opinion[:150] + ("..." if len(opinion) > 150 else ""))
        
        # Generar recomendaciones
        recommendations = self._generate_recommendations(topic, debate_points)
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📋 INFORME DE REUNIÓN                          ║
╠══════════════════════════════════════════════════════════════════╣
║ Tema: {topic.upper():<52} ║
║ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):<52} ║
║ Participantes: {', '.join(participants):<41} ║
╠══════════════════════════════════════════════════════════════════╣
║                          RESUMEN EJECUTIVO                        ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ Se realizó un análisis exhaustivo de {topic}.                     ║
║ Los participantes coincidieron en la importancia del tema y       ║
║ la necesidad de profundizar en aspectos específicos.              ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                          PUNTOS CLAVE                              ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
{self._format_key_points(key_points)}
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                       CONCLUSIONES PRINCIPALES                     ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
{self._format_conclusions(conclusions)}
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                       RECOMENDACIONES                              ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
{self._format_recommendations(recommendations)}
║                                                                   ║
╚══════════════════════════════════════════════════════════════════╝
"""
        return report
    
    def _format_key_points(self, points: List[str]) -> str:
        """Formatea puntos clave para informe"""
        if not points:
            return "║ • No se registraron puntos concluyentes                       ║"
        
        formatted = []
        for point in points[:5]:
            # Dividir punto en líneas de 55 caracteres
            lines = [point[i:i+55] for i in range(0, len(point), 55)]
            formatted.append(f"║ • {lines[0]:<55} ║")
            for line in lines[1:]:
                formatted.append(f"║   {line:<55} ║")
        return "\n".join(formatted)
    
    def _format_conclusions(self, conclusions: List[str]) -> str:
        """Formatea conclusiones para informe"""
        if not conclusions:
            return "║ • Se requiere análisis adicional para conclusiones firmes      ║"
        
        formatted = []
        for conc in conclusions[:3]:
            lines = [conc[i:i+55] for i in range(0, len(conc), 55)]
            formatted.append(f"║ • {lines[0]:<55} ║")
            for line in lines[1:]:
                formatted.append(f"║   {line:<55} ║")
        return "\n".join(formatted)
    
    def _format_recommendations(self, recommendations: List[str]) -> str:
        """Formatea recomendaciones para informe"""
        if not recommendations:
            return "║ • Continuar monitoreando el tema para futuras reuniones        ║"
        
        formatted = []
        for rec in recommendations[:3]:
            lines = [rec[i:i+55] for i in range(0, len(rec), 55)]
            formatted.append(f"║ • {lines[0]:<55} ║")
            for line in lines[1:]:
                formatted.append(f"║   {line:<55} ║")
        return "\n".join(formatted)
    
    def _generate_recommendations(self, topic: str, debate_points: List) -> List[str]:
        """Genera recomendaciones basadas en el debate"""
        recommendations = [
            f"Implementar un seguimiento sistemático de {topic}",
            "Crear un grupo de trabajo para profundizar en aspectos específicos",
            "Documentar las mejores prácticas identificadas"
        ]
        return recommendations[:3]
    
    def _save_meeting_report(self, meeting_record: Dict):
        """Guarda informe de reunión en archivo"""
        report_file = Path(f"./data/meetings/meeting_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        report_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(meeting_record, f, indent=2, ensure_ascii=False)
    
    def get_meeting_report(self, last_n: int = 1) -> str:
        """Obtiene el último informe de reunión"""
        if not self.meeting_reports:
            return "No hay informes de reuniones disponibles."
        
        return self.meeting_reports[-1]


# Importar la base de conocimiento global
from agency_agents.knowledge_base import AGENT_KNOWLEDGE