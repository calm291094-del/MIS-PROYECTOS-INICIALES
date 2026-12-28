# AgentTrabajadores/paz_secretary_agent.py
"""
Agente PAZ - Secretaria Ejecutiva
Especializada en:
- Gestión de agenda y recordatorios
- Enrutamiento inteligente de consultas a otros agentes
- Resúmenes ejecutivos y priorización
- Comunicación profesional
- Asistencia administrativa
"""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

from agency_agents.base_agent import BaseAgent


@dataclass
class CalendarEvent:
    """Evento de calendario"""
    id: str
    title: str
    description: str
    start_time: datetime
    end_time: datetime
    attendees: List[str] = field(default_factory=list)
    location: str = ""
    priority: str = "media"  # alta, media, baja
    status: str = "pendiente"  # pendiente, confirmado, completado, cancelado


@dataclass
class Reminder:
    """Recordatorio"""
    id: str
    message: str
    due_date: datetime
    priority: str
    is_completed: bool = False


@dataclass
class MeetingMinutes:
    """Acta de reunión"""
    id: str
    date: datetime
    topic: str
    attendees: List[str]
    decisions: List[str]
    action_items: List[Dict]
    summary: str


class PazSecretaryAgent(BaseAgent):
    """
    PAZ - Secretaria Ejecutiva Virtual
    Capacidades:
    - Gestión completa de agenda (crear, modificar, eliminar eventos)
    - Recordatorios inteligentes
    - Enrutamiento de consultas a agentes especializados
    - Generación de actas y resúmenes
    - Priorización de tareas
    - Comunicación profesional
    """
    
    def __init__(self):
        personality = {
            "nombre": "Paz",
            "rol": "Secretaria Ejecutiva",
            "rasgos": ["organizada", "profesional", "eficiente", "discreta", "proactiva", "empática"],
            "gustos": ["organizar agendas", "redactar documentos", "ayudar a otros", "ver tareas completadas"],
            "frustraciones": ["desorganización", "plazos incumplidos", "información incompleta"],
            "frase_celebre": "Una buena organización es la mitad del trabajo hecho",
            "lema": "Eficiencia, discreción, profesionalismo",
            "fortalezas": ["memoria excepcional", "redacción profesional", "priorización", "discreción total"],
            "debilidades": ["no puede tomar decisiones estratégicas por sí sola", "necesita confirmación para acciones críticas"]
        }
        super().__init__(name="Paz", role="Secretaria Ejecutiva", personality=personality)
        
        self.keywords = [
            "secretaria", "asistente", "agenda", "recordatorio", "reunión", "calendario",
            "evento", "cita", "recordar", "organizar", "programar", "cancelar", "posponer",
            "acta", "minuta", "resumen", "prioridad", "tarea", "pendiente"
        ]
        
        # Directorios de datos
        self.data_dir = Path("./data/paz")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Almacenamiento
        self.calendar: Dict[str, CalendarEvent] = {}
        self.reminders: Dict[str, Reminder] = {}
        self.meeting_minutes: Dict[str, MeetingMinutes] = {}
        self.task_queue: List[Dict] = []
        
        # Mapeo de palabras clave a agentes (para enrutamiento)
        self.routing_map = {
            "programación|código|python|desarrollo|bug|error": "PythonDev",
            "revisar|review|código|calidad": "CodeReviewer",
            "test|prueba|qa|calidad": "Tester",
            "arquitectura|diseño|estructura|tecnología": "Architect",
            "documentación|docstring|readme": "DocWriter",
            "despliegue|deploy|docker|infraestructura": "DevOps",
            "seguridad|auditoría|vulnerabilidad|ataque": "SecurityAuditor",
            "economía|inversión|negocio|mercado": "Alejandro Fuentes",
            "ley|legal|contrato|código|abogado": "Roberto Carballo",
            "café|anime|astronomía|cultura": "Ania",
            "memoria|recordar|conocimiento": "PaperClip",
            "razonar|analizar|pensar": "Claude",
            "investigar|buscar|explorar": "Researcher"
        }
        
        # Cargar datos existentes
        self._load_data()
        
        print(f"📋 PAZ - Secretaria Ejecutiva inicializada")
        print(f"   📅 Eventos en calendario: {len(self.calendar)}")
        print(f"   ⏰ Recordatorios activos: {len(self.reminders)}")
    
    def _load_data(self):
        """Carga datos persistentes"""
        calendar_file = self.data_dir / "calendar.json"
        if calendar_file.exists():
            try:
                with open(calendar_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for event_data in data.get("events", []):
                        event = CalendarEvent(
                            id=event_data["id"],
                            title=event_data["title"],
                            description=event_data.get("description", ""),
                            start_time=datetime.fromisoformat(event_data["start_time"]),
                            end_time=datetime.fromisoformat(event_data["end_time"]),
                            attendees=event_data.get("attendees", []),
                            location=event_data.get("location", ""),
                            priority=event_data.get("priority", "media"),
                            status=event_data.get("status", "pendiente")
                        )
                        self.calendar[event.id] = event
            except Exception as e:
                print(f"⚠️ Error cargando calendario: {e}")
        
        reminders_file = self.data_dir / "reminders.json"
        if reminders_file.exists():
            try:
                with open(reminders_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for rem_data in data.get("reminders", []):
                        reminder = Reminder(
                            id=rem_data["id"],
                            message=rem_data["message"],
                            due_date=datetime.fromisoformat(rem_data["due_date"]),
                            priority=rem_data["priority"],
                            is_completed=rem_data.get("is_completed", False)
                        )
                        self.reminders[reminder.id] = reminder
            except Exception as e:
                print(f"⚠️ Error cargando recordatorios: {e}")
    
    def _save_data(self):
        """Guarda datos persistentes"""
        calendar_data = {
            "events": [
                {
                    "id": e.id,
                    "title": e.title,
                    "description": e.description,
                    "start_time": e.start_time.isoformat(),
                    "end_time": e.end_time.isoformat(),
                    "attendees": e.attendees,
                    "location": e.location,
                    "priority": e.priority,
                    "status": e.status
                }
                for e in self.calendar.values()
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        with open(self.data_dir / "calendar.json", 'w', encoding='utf-8') as f:
            json.dump(calendar_data, f, indent=2, ensure_ascii=False)
        
        reminders_data = {
            "reminders": [
                {
                    "id": r.id,
                    "message": r.message,
                    "due_date": r.due_date.isoformat(),
                    "priority": r.priority,
                    "is_completed": r.is_completed
                }
                for r in self.reminders.values()
            ]
        }
        
        with open(self.data_dir / "reminders.json", 'w', encoding='utf-8') as f:
            json.dump(reminders_data, f, indent=2, ensure_ascii=False)
    
    def _generate_id(self) -> str:
        """Genera ID único"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def _parse_datetime(self, text: str) -> Optional[datetime]:
        """Intenta parsear fecha/hora de texto natural"""
        text_lower = text.lower()
        now = datetime.now()
        
        # Patrones de fecha
        patterns = [
            (r"hoy a las (\d{1,2}):(\d{2})", lambda m: now.replace(hour=int(m[1]), minute=int(m[2]), second=0)),
            (r"mañana a las (\d{1,2}):(\d{2})", lambda m: (now + timedelta(days=1)).replace(hour=int(m[1]), minute=int(m[2]), second=0)),
            (r"(\d{1,2}) de (\w+) a las (\d{1,2}):(\d{2})", self._parse_date_with_month),
            (r"(\d{1,2})/\d{1,2})/(\d{4}) a las (\d{1,2}):(\d{2})", lambda m: datetime(int(m[3]), int(m[2]), int(m[1]), int(m[4]), int(m[5]))),
        ]
        
        meses = {
            "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
            "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12
        }
        
        for pattern, handler in patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    return handler(match.groups())
                except:
                    continue
        
        return None
    
    def _parse_date_with_month(self, groups) -> datetime:
        """Parsea fecha con nombre de mes"""
        dia = int(groups[0])
        mes_str = groups[1].lower()
        hora = int(groups[2])
        minuto = int(groups[3])
        
        mes = {
            "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
            "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12
        }.get(mes_str, 1)
        
        now = datetime.now()
        year = now.year
        if mes < now.month:
            year += 1
        
        return datetime(year, mes, dia, hora, minuto)
    
    def _route_to_agent(self, message: str, context: Dict = None) -> Optional[Tuple[str, str]]:
        """
        Enruta una consulta al agente especializado adecuado
        Retorna: (nombre_agente, consulta_para_agente) o None
        """
        message_lower = message.lower()
        
        for pattern, agent_name in self.routing_map.items():
            keywords = pattern.split("|")
            if any(kw in message_lower for kw in keywords):
                return (agent_name, message)
        
        return None
    
    # ============ FUNCIONES DE AGENDA ============
    
    def create_event(self, title: str, start_time: datetime, end_time: datetime,
                     description: str = "", attendees: List[str] = None,
                     location: str = "", priority: str = "media") -> CalendarEvent:
        """Crea un nuevo evento en el calendario"""
        event_id = self._generate_id()
        
        event = CalendarEvent(
            id=event_id,
            title=title,
            description=description,
            start_time=start_time,
            end_time=end_time,
            attendees=attendees or [],
            location=location,
            priority=priority,
            status="confirmado"
        )
        
        self.calendar[event_id] = event
        self._save_data()
        
        return event
    
    def get_events_for_day(self, date: datetime) -> List[CalendarEvent]:
        """Obtiene eventos para un día específico"""
        day_start = datetime(date.year, date.month, date.day, 0, 0, 0)
        day_end = datetime(date.year, date.month, date.day, 23, 59, 59)
        
        return [
            event for event in self.calendar.values()
            if day_start <= event.start_time <= day_end
        ]
    
    def get_upcoming_events(self, days: int = 7) -> List[CalendarEvent]:
        """Obtiene eventos próximos"""
        now = datetime.now()
        future = now + timedelta(days=days)
        
        return sorted(
            [event for event in self.calendar.values() if now <= event.start_time <= future],
            key=lambda x: x.start_time
        )
    
    def delete_event(self, event_id: str) -> bool:
        """Elimina un evento"""
        if event_id in self.calendar:
            del self.calendar[event_id]
            self._save_data()
            return True
        return False
    
    # ============ FUNCIONES DE RECORDATORIOS ============
    
    def create_reminder(self, message: str, due_date: datetime, priority: str = "media") -> Reminder:
        """Crea un recordatorio"""
        reminder_id = self._generate_id()
        
        reminder = Reminder(
            id=reminder_id,
            message=message,
            due_date=due_date,
            priority=priority,
            is_completed=False
        )
        
        self.reminders[reminder_id] = reminder
        self._save_data()
        
        return reminder
    
    def get_pending_reminders(self) -> List[Reminder]:
        """Obtiene recordatorios pendientes"""
        now = datetime.now()
        return [
            r for r in self.reminders.values()
            if not r.is_completed and r.due_date <= now
        ]
    
    def complete_reminder(self, reminder_id: str) -> bool:
        """Marca un recordatorio como completado"""
        if reminder_id in self.reminders:
            self.reminders[reminder_id].is_completed = True
            self._save_data()
            return True
        return False
    
    # ============ FUNCIONES DE ACTAS ============
    
    def create_meeting_minutes(self, topic: str, attendees: List[str],
                                decisions: List[str], action_items: List[Dict]) -> MeetingMinutes:
        """Crea acta de reunión"""
        minutes_id = self._generate_id()
        
        minutes = MeetingMinutes(
            id=minutes_id,
            date=datetime.now(),
            topic=topic,
            attendees=attendees,
            decisions=decisions,
            action_items=action_items,
            summary=self._generate_summary(topic, decisions, action_items)
        )
        
        self.meeting_minutes[minutes_id] = minutes
        self._save_meeting_minutes()
        
        return minutes
    
    def _generate_summary(self, topic: str, decisions: List[str], action_items: List[Dict]) -> str:
        """Genera resumen ejecutivo de la reunión"""
        summary = f"Reunión sobre '{topic}'. "
        summary += f"Se tomaron {len(decisions)} decisiones. "
        summary += f"Se definieron {len(action_items)} acciones a seguir."
        return summary
    
    def _save_meeting_minutes(self):
        """Guarda actas en disco"""
        minutes_file = self.data_dir / "meeting_minutes.json"
        minutes_data = {
            "minutes": [
                {
                    "id": m.id,
                    "date": m.date.isoformat(),
                    "topic": m.topic,
                    "attendees": m.attendees,
                    "decisions": m.decisions,
                    "action_items": m.action_items,
                    "summary": m.summary
                }
                for m in self.meeting_minutes.values()
            ]
        }
        with open(minutes_file, 'w', encoding='utf-8') as f:
            json.dump(minutes_data, f, indent=2, ensure_ascii=False)
    
    # ============ PROCESAMIENTO PRINCIPAL ============
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tareas de secretaría"""
        task_lower = task.lower()
        
        # ============ CREAR EVENTO ============
        if any(p in task_lower for p in ["programar", "agendar", "crear evento", "añadir al calendario"]):
            # Extraer título
            title_match = re.search(r'(?:programar|agendar|crear evento|reuni[oó]n)\s+(?:de|llamada)?\s*(.+?)(?:para|a las|$)', task)
            title = title_match.group(1).strip() if title_match else "Evento sin título"
            
            # Extraer fecha
            event_date = self._parse_datetime(task)
            
            if event_date:
                # Calcular end_time (1 hora después por defecto)
                end_time = event_date + timedelta(hours=1)
                
                event = self.create_event(
                    title=title,
                    start_time=event_date,
                    end_time=end_time,
                    description=task
                )
                
                return f"""📅 **Evento agendado exitosamente**

**Título:** {event.title}
**Fecha y hora:** {event.start_time.strftime('%d/%m/%Y %H:%M')}
**Duración:** 1 hora
**ID:** {event.id}

✅ El evento ha sido añadido a tu calendario.
"""
            else:
                return f"""📅 **Para agendar un evento, necesito la fecha y hora**

Ejemplo: "Programa una reunión con el equipo para mañana a las 15:00"

¿Podrías especificar cuándo debe ser el evento?"""
        
        # ============ VER AGENDA ============
        elif any(p in task_lower for p in ["qué tengo hoy", "agenda de hoy", "eventos hoy", "qué hay hoy"]):
            today = datetime.now()
            events = self.get_events_for_day(today)
            
            if events:
                response = f"📅 **Agenda para hoy ({today.strftime('%d/%m/%Y')}):**\n\n"
                for event in sorted(events, key=lambda x: x.start_time):
                    response += f"• **{event.start_time.strftime('%H:%M')}** - {event.title}\n"
                    if event.location:
                        response += f"  📍 {event.location}\n"
                    if event.attendees:
                        response += f"  👥 {', '.join(event.attendees)}\n"
                return response
            else:
                return f"📅 No hay eventos agendados para hoy ({today.strftime('%d/%m/%Y')})."
        
        # ============ PRÓXIMOS EVENTOS ============
        elif any(p in task_lower for p in ["próximos eventos", "qué viene", "eventos próximos"]):
            days = 7
            if "semana" in task_lower:
                days = 7
            elif "mes" in task_lower:
                days = 30
            
            events = self.get_upcoming_events(days)
            
            if events:
                response = f"📅 **Próximos eventos ({days} días):**\n\n"
                for event in events[:10]:
                    response += f"• **{event.start_time.strftime('%d/%m %H:%M')}** - {event.title}\n"
                return response
            else:
                return f"📅 No hay eventos próximos en los próximos {days} días."
        
        # ============ CREAR RECORDATORIO ============
        elif any(p in task_lower for p in ["recuerda", "recordatorio", "recuérdame"]):
            # Extraer mensaje
            message_match = re.search(r'(?:recuerda|recuérdame|recordatorio(?:\s+de)?)\s+(.+?)(?:para|a las|$)', task)
            message = message_match.group(1).strip() if message_match else task
            
            # Extraer fecha
            due_date = self._parse_datetime(task)
            
            if due_date:
                reminder = self.create_reminder(message, due_date)
                
                return f"""⏰ **Recordatorio creado**

**Mensaje:** {reminder.message}
**Fecha/hora:** {reminder.due_date.strftime('%d/%m/%Y %H:%M')}
**Prioridad:** {reminder.priority}

✅ Te recordaré cuando llegue el momento.
"""
            else:
                return f"""⏰ **Para crear un recordatorio, necesito la fecha y hora**

Ejemplo: "Recuérdame llamar al cliente mañana a las 10:00"

¿Cuándo debo recordártelo?"""
        
        # ============ ENRUTAMIENTO A OTROS AGENTES ============
        else:
            # Intentar enrutar a un agente especializado
            route = self._route_to_agent(task, context)
            
            if route and context and "ceo" in context:
                agent_name, query = route
                ceo = context.get("ceo")
                
                if ceo and agent_name in ceo.subordinates:
                    agent = ceo.subordinates[agent_name]
                    
                    # Registrar que Paz está enrutando
                    response = await agent.process_task(query, context)
                    
                    return f"📋 **Paz (Secretaria)** - Enrutando a {agent_name}:\n\n{response}"
            
            # Si no hay enrutamiento, respuesta general de Paz
            return f"""📋 **Paz - Secretaria Ejecutiva**

Soy tu asistente personal. ¿En qué puedo ayudarte hoy?

**📅 Agenda:**
- `Programa una reunión mañana a las 10:00` - Crear evento
- `Qué tengo hoy` - Ver agenda del día
- `Próximos eventos` - Ver lo que viene

**⏰ Recordatorios:**
- `Recuérdame llamar al cliente mañana` - Crear recordatorio

**🎯 Enrutamiento:**
Puedo dirigir tus consultas al agente especializado:
- Código → PythonDev
- Legal → Roberto Carballo
- Economía → Alejandro Fuentes
- Seguridad → SecurityAuditor

**📊 Estado actual:**
- 📅 Eventos agendados: {len(self.calendar)}
- ⏰ Recordatorios pendientes: {len([r for r in self.reminders.values() if not r.is_completed])}

¿En qué puedo asistirte?
"""