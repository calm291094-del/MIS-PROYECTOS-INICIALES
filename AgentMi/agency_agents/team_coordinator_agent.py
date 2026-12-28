# AgentTrabajadores/team_coordinator_agent.py
"""
Agente Coordinador de Equipo de Desarrollo
Organiza tareas, gestiona sprints, facilita comunicación
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict
import random


class TeamCoordinator:
    """
    Agente Coordinador de Equipo
    Capacidades:
    - Gestión de sprints y tareas
    - Asignación de tareas a agentes
    - Seguimiento de progreso
    - Facilitación de comunicación entre agentes
    - Generación de reportes de equipo
    """
    
    def __init__(self, name: str = "TeamCoordinator"):
        self.name = name
        self.role = "Team Coordinator / Project Manager"
        
        # Estado del equipo
        self.team_members = {
            "PythonDev": {"especialidad": "programación", "estado": "disponible", "tareas": []},
            "CodeReviewer": {"especialidad": "revisión", "estado": "disponible", "tareas": []},
            "Tester": {"especialidad": "testing", "estado": "disponible", "tareas": []},
            "Architect": {"especialidad": "arquitectura", "estado": "disponible", "tareas": []},
            "DocWriter": {"especialidad": "documentación", "estado": "disponible", "tareas": []},
            "DevOps": {"especialidad": "infraestructura", "estado": "disponible", "tareas": []},
            "LearningAgent": {"especialidad": "aprendizaje", "estado": "disponible", "tareas": []}
        }
        
        # Proyectos activos
        self.active_projects = []
        
        # Sprints
        self.sprints = []
        
        # Reuniones de equipo
        self.team_meetings = []
        
        # Historial de decisiones
        self.decision_log = []
    
    async def plan_sprint(self, project_name: str, tasks: List[Dict],
                          sprint_duration_days: int = 14) -> Dict:
        """
        Planifica un sprint completo
        """
        print(f"📋 {self.name}: Planificando sprint para {project_name}...")
        
        # Validar tareas
        validated_tasks = self._validate_tasks(tasks)
        
        # Calcular capacidad del equipo
        team_capacity = self._calculate_team_capacity()
        
        # Asignar tareas a miembros del equipo
        assignments = self._assign_tasks_to_team(validated_tasks)
        
        # Calcular fechas
        start_date = datetime.now()
        end_date = start_date + timedelta(days=sprint_duration_days)
        
        sprint = {
            "id": len(self.sprints) + 1,
            "project": project_name,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "tasks": validated_tasks,
            "assignments": assignments,
            "total_points": sum(t.get("points", 1) for t in validated_tasks),
            "team_capacity": team_capacity,
            "status": "planning",
            "daily_standups": []
        }
        
        self.sprints.append(sprint)
        
        # Generar reporte del sprint
        report = self._generate_sprint_report(sprint)
        
        return {
            "sprint": sprint,
            "report": report,
            "recommendations": self._generate_sprint_recommendations(sprint)
        }
    
    def _validate_tasks(self, tasks: List[Dict]) -> List[Dict]:
        """Valida y normaliza tareas"""
        validated = []
        
        for task in tasks:
            validated_task = {
                "id": task.get("id", f"TASK-{len(validated)+1}"),
                "title": task.get("title", "Tarea sin título"),
                "description": task.get("description", ""),
                "points": max(1, min(13, task.get("points", 3))),  # Fibonacci 1-13
                "priority": task.get("priority", "media"),
                "type": task.get("type", "feature"),  # feature, bug, chore, docs
                "dependencies": task.get("dependencies", []),
                "assigned_to": None,
                "status": "pending",
                "created_at": datetime.now().isoformat()
            }
            validated.append(validated_task)
        
        return validated
    
    def _calculate_team_capacity(self) -> int:
        """Calcula capacidad total del equipo (puntos por sprint)"""
        capacity = 0
        
        # Capacidad base por miembro (puntos por sprint)
        base_capacity = {
            "PythonDev": 12,
            "CodeReviewer": 8,
            "Tester": 10,
            "Architect": 6,
            "DocWriter": 5,
            "DevOps": 7,
            "LearningAgent": 4
        }
        
        for member, data in self.team_members.items():
            if data["estado"] == "disponible":
                capacity += base_capacity.get(member, 5)
        
        return capacity
    
    def _assign_tasks_to_team(self, tasks: List[Dict]) -> Dict:
        """Asigna tareas a miembros del equipo según especialidad"""
        assignments = defaultdict(list)
        
        # Mapeo de tipo de tarea a especialidad
        task_to_specialty = {
            "feature": "programación",
            "bug": "programación",
            "review": "revisión",
            "test": "testing",
            "docs": "documentación",
            "infra": "infraestructura",
            "design": "arquitectura",
            "learning": "aprendizaje"
        }
        
        # Encontrar miembro por especialidad
        def find_member_for_specialty(specialty):
            for name, data in self.team_members.items():
                if data["especialidad"] == specialty and data["estado"] == "disponible":
                    return name
            return None
        
        for task in tasks:
            specialty = task_to_specialty.get(task.get("type", "feature"), "programación")
            member = find_member_for_specialty(specialty)
            
            if member:
                assignments[member].append(task["id"])
                task["assigned_to"] = member
        
        return dict(assignments)
    
    def _generate_sprint_report(self, sprint: Dict) -> str:
        """Genera reporte del sprint"""
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📋 PLANIFICACIÓN DE SPRINT                    ║
╠══════════════════════════════════════════════════════════════════╣
║ Sprint #{sprint['id']}: {sprint['project']:<52} ║
║ Fechas: {sprint['start_date'][:10]} → {sprint['end_date'][:10]}                              ║
╠══════════════════════════════════════════════════════════════════╣
║                         TAREAS PLANIFICADAS                       ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for task in sprint["tasks"]:
            report += f"║ 📌 {task['id']} {task['title'][:50]:<50} ║\n"
            report += f"║    Prioridad: {task['priority']} | Puntos: {task['points']} | Tipo: {task['type']}        ║\n"
            if task.get('assigned_to'):
                report += f"║    👤 Asignado a: {task['assigned_to']:<38} ║\n"
            report += "║                                                                   ║\n"
        
        report += f"""
╠══════════════════════════════════════════════════════════════════╣
║                         ASIGNACIONES                              ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for member, tasks in sprint["assignments"].items():
            report += f"║ 👨‍💻 {member}: {len(tasks)} tarea(s) asignadas                        ║\n"
        
        report += f"""
╠══════════════════════════════════════════════════════════════════╣
║                         ESTADÍSTICAS                              ║
╠══════════════════════════════════════════════════════════════════╣
║ • Total puntos: {sprint['total_points']:<48} ║
║ • Capacidad equipo: {sprint['team_capacity']:<48} ║
║ • Utilización: {(sprint['total_points']/sprint['team_capacity']*100):.0f}%{' ' * 48}║
╚══════════════════════════════════════════════════════════════════╝
"""
        return report
    
    def _generate_sprint_recommendations(self, sprint: Dict) -> List[str]:
        """Genera recomendaciones para el sprint"""
        recommendations = []
        
        utilization = (sprint['total_points'] / sprint['team_capacity'] * 100)
        
        if utilization > 100:
            recommendations.append("⚠️ Capacidad excedida - considerar mover tareas a próximo sprint")
        elif utilization < 60:
            recommendations.append("📝 Capacidad disponible - se pueden agregar más tareas")
        
        # Verificar tareas sin asignar
        unassigned = [t for t in sprint["tasks"] if not t.get("assigned_to")]
        if unassigned:
            recommendations.append(f"⚠️ {len(unassigned)} tareas sin asignar - revisar asignaciones")
        
        # Verificar dependencias
        tasks_with_deps = [t for t in sprint["tasks"] if t.get("dependencies")]
        if tasks_with_deps:
            recommendations.append("🔗 Considerar orden de ejecución según dependencias")
        
        recommendations.append("📅 Planificar daily standups diarios a las 10:00")
        recommendations.append("🎯 Revisar progreso a mitad de sprint")
        
        return recommendations
    
    async def daily_standup(self, sprint_id: int) -> str:
        """
        Genera reporte de daily standup
        """
        sprint = next((s for s in self.sprints if s["id"] == sprint_id), None)
        if not sprint:
            return f"Sprint #{sprint_id} no encontrado"
        
        # Simular estado de tareas
        completed = random.randint(0, len(sprint["tasks"]) // 2)
        in_progress = random.randint(1, len(sprint["tasks"]) - completed)
        blocked = random.randint(0, 2)
        
        standup = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📅 DAILY STANDUP #{len(sprint['daily_standups']) + 1}                    ║
╠══════════════════════════════════════════════════════════════════╣
║ Sprint #{sprint_id}: {sprint['project']}                                          ║
║ Fecha: {datetime.now().strftime('%Y-%m-%d')}                                       ║
╠══════════════════════════════════════════════════════════════════╣
║                          PROGRESO                                 ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ ✅ Completadas: {completed}/{len(sprint['tasks'])} tareas                                  ║
║ 🔄 En progreso: {in_progress} tareas{' ' * 48} ║
║ 🚫 Bloqueadas: {blocked} tareas{' ' * 48} ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                       ACTUALIZACIONES                             ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for member in list(self.team_members.keys())[:4]:
            standup += f"║ • {member}: Trabajando en tareas asignadas                       ║\n"
        
        standup += """
╠══════════════════════════════════════════════════════════════════╣
║                        BLOQUEOS                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        if blocked > 0:
            standup += "║ ⚠️ Hay tareas bloqueadas. Se requiere revisión.                   ║\n"
        else:
            standup += "║ ✅ Sin bloqueos reportados                                        ║\n"
        
        standup += """
╚══════════════════════════════════════════════════════════════════╝
"""
        # Registrar daily
        sprint["daily_standups"].append({
            "date": datetime.now().isoformat(),
            "completed": completed,
            "in_progress": in_progress,
            "blocked": blocked
        })
        
        return standup
    
    async def retrospectiva(self, sprint_id: int) -> str:
        """
        Genera retrospectiva del sprint
        """
        sprint = next((s for s in self.sprints if s["id"] == sprint_id), None)
        if not sprint:
            return f"Sprint #{sprint_id} no encontrado"
        
        # Analizar rendimiento
        total_tasks = len(sprint["tasks"])
        completed = len([t for t in sprint["tasks"] if t.get("status") == "completed"])
        
        # Análisis aleatorio pero realista
        improvements = [
            "Mejorar estimación de tiempos",
            "Automatizar pruebas repetitivas",
            "Documentar decisiones técnicas",
            "Reducir deuda técnica",
            "Mejorar comunicación entre equipos"
        ]
        
        successes = [
            "Cumplimiento de fechas",
            "Calidad del código entregado",
            "Colaboración efectiva",
            "Resolución rápida de bloqueos"
        ]
        
        retro = f"""
╔══════════════════════════════════════════════════════════════════╗
║                   🔄 RETROSPECTIVA DE SPRINT                     ║
╠══════════════════════════════════════════════════════════════════╣
║ Sprint #{sprint_id}: {sprint['project']}                                          ║
╠══════════════════════════════════════════════════════════════════╣
║                         RESULTADOS                                ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ 📊 Tareas completadas: {completed}/{total_tasks} ({completed/total_tasks*100:.0f}%)                        ║
║ ⭐ Velocidad promedio: {round(sprint['total_points']/14, 1)} puntos/día                          ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                      ✓ LO QUE SALIÓ BIEN                          ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for success in random.sample(successes, min(3, len(successes))):
            retro += f"║ • {success:<55} ║\n"
        
        retro += """
╠══════════════════════════════════════════════════════════════════╣
║                      ⚠️ ÁREAS DE MEJORA                          ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for imp in random.sample(improvements, min(3, len(improvements))):
            retro += f"║ • {imp:<55} ║\n"
        
        retro += """
╠══════════════════════════════════════════════════════════════════╣
║                      🎯 PRÓXIMOS PASOS                            ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ 1. Implementar acciones de mejora identificadas                  ║
║ 2. Planificar próximo sprint                                     ║
║ 3. Compartir aprendizajes con el equipo                          ║
║                                                                   ║
╚══════════════════════════════════════════════════════════════════╝
"""
        return retro
    
    async def assign_task(self, task_description: str, task_type: str = "feature") -> Dict:
        """
        Asigna una tarea al miembro más adecuado del equipo
        """
        # Determinar especialidad requerida
        specialty_map = {
            "feature": "programación",
            "bug": "programación",
            "review": "revisión",
            "test": "testing",
            "docs": "documentación",
            "infra": "infraestructura"
        }
        
        required_specialty = specialty_map.get(task_type, "programación")
        
        # Encontrar miembro disponible
        available_members = [
            (name, data) for name, data in self.team_members.items()
            if data["especialidad"] == required_specialty and data["estado"] == "disponible"
        ]
        
        if not available_members:
            return {
                "success": False,
                "error": f"No hay miembros disponibles con especialidad {required_specialty}"
            }
        
        assigned_member = random.choice(available_members)
        
        # Crear tarea
        task_id = f"TASK-{len(self.active_projects) + 1 if self.active_projects else 1}"
        
        task = {
            "id": task_id,
            "title": task_description[:50],
            "description": task_description,
            "type": task_type,
            "assigned_to": assigned_member[0],
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        # Actualizar estado del miembro
        self.team_members[assigned_member[0]]["tareas"].append(task)
        
        # Registrar decisión
        self.decision_log.append({
            "timestamp": datetime.now().isoformat(),
            "type": "task_assignment",
            "task_id": task_id,
            "assigned_to": assigned_member[0],
            "reason": f"Especialidad requerida: {required_specialty}"
        })
        
        return {
            "success": True,
            "task": task,
            "recommendation": f"Tarea asignada a {assigned_member[0]} (especialista en {required_specialty})"
        }
    
    async def team_status_report(self) -> str:
        """
        Genera reporte de estado del equipo
        """
        total_tasks = sum(len(m["tareas"]) for m in self.team_members.values())
        total_members = len(self.team_members)
        active_members = len([m for m in self.team_members.values() if m["estado"] == "disponible"])
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    👥 REPORTE DE EQUIPO                          ║
╠══════════════════════════════════════════════════════════════════╣
║ Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}                                 ║
╠══════════════════════════════════════════════════════════════════╣
║                          ESTADÍSTICAS                             ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║ 👥 Miembros totales: {total_members:<48} ║
║ 🟢 Disponibles: {active_members}/{total_members} ({active_members/total_members*100:.0f}%){' ' * 48}║
║ 📋 Tareas activas: {total_tasks:<48} ║
║                                                                   ║
╠══════════════════════════════════════════════════════════════════╣
║                      PERFIL DE MIEMBROS                           ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                   ║
"""
        for name, data in self.team_members.items():
            status_icon = "🟢" if data["estado"] == "disponible" else "🔴"
            report += f"║ {status_icon} {name:<10} - {data['especialidad']:<15} - {len(data['tareas'])} tareas    ║\n"
        
        report += """
╠══════════════════════════════════════════════════════════════════╣
║                      PROYECTOS ACTIVOS                           ║
╠══════════════════════════════════════════════════════════════════╣
"""
        if self.active_projects:
            for proj in self.active_projects[:3]:
                report += f"║ • {proj['name'][:55]:<55} ║\n"
        else:
            report += "║ • Ningún proyecto activo                                         ║\n"
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report


# Wrapper para sistema multiagente
class TeamCoordinatorAgent(TeamCoordinator):
    """Wrapper para usar como agente normal"""
    
    def __init__(self):
        super().__init__(name="TeamCoordinator")
        self.keywords = ["equipo", "sprint", "tarea", "daily", "retrospectiva", "asignar"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
        
        if "planifica sprint" in task_lower or "sprint" in task_lower:
            project = context.get("project", "Nuevo Proyecto") if context else "Nuevo Proyecto"
            tasks = context.get("tasks", [
                {"title": "Configuración inicial", "points": 3},
                {"title": "Implementar API", "points": 5},
                {"title": "Pruebas unitarias", "points": 2}
            ]) if context else []
            
            result = await self.plan_sprint(project, tasks)
            return f"{result['report']}\n\n**Recomendaciones:**\n" + "\n".join(f"  • {r}" for r in result['recommendations'])
        
        elif "daily" in task_lower or "standup" in task_lower:
            sprint_id = context.get("sprint_id", 1) if context else 1
            return await self.daily_standup(sprint_id)
        
        elif "retrospectiva" in task_lower:
            sprint_id = context.get("sprint_id", 1) if context else 1
            return await self.retrospectiva(sprint_id)
        
        elif "asigna" in task_lower or "asignar" in task_lower:
            task_desc = task_lower.replace("asigna", "").replace("asignar", "").strip()
            task_type = context.get("task_type", "feature") if context else "feature"
            
            result = await self.assign_task(task_desc, task_type)
            if result["success"]:
                return f"✅ {result['recommendation']}\n\n📋 **Tarea:**\n  ID: {result['task']['id']}\n  Título: {result['task']['title']}\n  Tipo: {result['task']['type']}"
            else:
                return f"❌ {result['error']}"
        
        elif "estado" in task_lower or "status" in task_lower:
            return await self.team_status_report()
        
        else:
            return f"""👥 **Agente Coordinador de Equipo**

Puedo ayudarte a gestionar tu equipo de desarrollo:

📋 **Planificar Sprint:**
  "Planifica sprint para Proyecto X con tareas: [lista de tareas]"

📅 **Daily Standup:**
  "Genera daily standup para sprint 1"

🔄 **Retrospectiva:**
  "Genera retrospectiva para sprint 1"

🎯 **Asignar Tareas:**
  "Asigna tarea de revisar código a CodeReviewer"

📊 **Reporte de Estado:**
  "Muestra estado del equipo"

¿Cómo puedo ayudarte a organizar el trabajo hoy?"""