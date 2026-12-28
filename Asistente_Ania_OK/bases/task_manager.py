"""
bases/task_manager.py

Gestor de tareas y recordatorios - VERSIÓN COMPLETA
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
import re
import logging


class TaskManager:
    """
    Gestor de tareas y recordatorios
    """

    def __init__(self, tasks_file):
        """
        Inicializar gestor de tareas

        Args:
            tasks_file: Ruta al archivo JSON
        """
        self.tasks_file = Path(tasks_file)
        self.tasks = self._load_tasks()

        # Logger
        self.logger = logging.getLogger("TaskManager")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        self.logger.info(f"✅ TaskManager inicializado - {len(self.tasks)} tareas")

    def _load_tasks(self):
        """Cargar tareas desde archivo"""
        if self.tasks_file.exists():
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    tasks = json.load(f)
                    return tasks if isinstance(tasks, list) else []
            except Exception as e:
                self.logger.error(f"Error cargando tareas: {e}")
                return []
        return []

    def save_tasks(self):
        """Guardar tareas en archivo"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando tareas: {e}")
            return False

    def get_tasks(self):
        """Obtener todas las tareas"""
        return self.tasks.copy()

    def add_task(self, datetime_str, message, repeat_pattern=None):
        """
        Agregar nueva tarea

        Args:
            datetime_str: Fecha y hora "YYYY-MM-DD HH:MM"
            message: Mensaje del recordatorio
            repeat_pattern: Patrón de repetición

        Returns:
            bool: True si se agregó
        """
        try:
            # Validar fecha
            task_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")

            task = {
                "id": self._get_next_id(),
                "datetime": datetime_str,
                "message": message,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "repeat": repeat_pattern,
                "original_date": datetime_str if repeat_pattern else None,
                "completed_instances": [],
                "enabled": True,
                "last_triggered": None
            }

            self.tasks.append(task)
            self.tasks.sort(key=lambda x: x.get("datetime", "9999-12-31 23:59"))
            self.save_tasks()

            self.logger.info(f"✅ Tarea agregada: {datetime_str} - {message[:30]}...")
            return True

        except Exception as e:
            self.logger.error(f"Error agregando tarea: {e}")
            return False

    def add_recurring_task(self, time_str, message, days_of_week=None, days_of_month=None, start_date=None):
        """
        Agregar tarea recurrente avanzada

        Args:
            time_str: Hora "HH:MM"
            message: Mensaje
            days_of_week: Días de semana o "all"
            days_of_month: Días del mes
            start_date: Fecha inicio "YYYY-MM-DD"

        Returns:
            dict: Tarea creada o None
        """
        try:
            # Validar hora
            datetime.strptime(time_str, "%H:%M")

            if start_date:
                try:
                    datetime.strptime(start_date, "%Y-%m-%d")
                except:
                    start_date = datetime.now().strftime("%Y-%m-%d")
            else:
                start_date = datetime.now().strftime("%Y-%m-%d")

            # Si no hay días, es diario
            if not days_of_week and not days_of_month:
                days_of_week = "all"

            task = {
                "id": self._get_next_id(),
                "type": "recurring",
                "time": time_str,
                "message": message,
                "days_of_week": days_of_week if days_of_week else [],
                "days_of_month": days_of_month if days_of_month else [],
                "start_date": start_date,
                "enabled": True,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "last_triggered": None
            }

            self.tasks.append(task)
            self.save_tasks()

            self.logger.info(f"✅ Tarea recurrente agregada: {time_str}")
            return task

        except Exception as e:
            self.logger.error(f"Error agregando tarea recurrente: {e}")
            return None

    def _get_next_id(self):
        """Obtener siguiente ID disponible"""
        if not self.tasks:
            return 1
        return max(t.get("id", 0) for t in self.tasks) + 1

    def get_due_tasks(self):
        """
        Obtener tareas pendientes

        Returns:
            list: Tareas pendientes
        """
        now = datetime.now()
        due_tasks = []

        for task in self.tasks:
            if not task.get("enabled", True):
                continue

            try:
                # Tarea normal
                if "datetime" in task:
                    task_time_str = task.get("datetime")
                    if task_time_str and isinstance(task_time_str, str):
                        task_time = datetime.strptime(task_time_str, "%Y-%m-%d %H:%M")
                        # Si pasó hace menos de 5 minutos
                        if task_time <= now and (now - task_time).total_seconds() <= 300:
                            due_tasks.append(task)

                # Tarea recurrente
                elif "repeat" in task:
                    if self._is_recurring_due(task, now):
                        due_tasks.append(task)

                # Tarea recurrente avanzada
                elif task.get("type") == "recurring":
                    if self._is_advanced_recurring_due(task, now):
                        due_tasks.append(task)

            except Exception as e:
                self.logger.error(f"Error verificando tarea {task.get('id')}: {e}")
                continue

        return due_tasks

    def _is_recurring_due(self, task, now):
        """Verificar si una tarea recurrente está pendiente"""
        try:
            original_date = task.get("original_date")
            if not original_date or not isinstance(original_date, str):
                return False

            original_time = datetime.strptime(original_date, "%Y-%m-%d %H:%M")

            # Verificar hora
            if now.hour != original_time.hour or now.minute != original_time.minute:
                return False

            # Verificar si ya se disparó hoy
            last_triggered = task.get("last_triggered")
            if last_triggered and isinstance(last_triggered, str):
                try:
                    last_date = datetime.strptime(last_triggered[:10], "%Y-%m-%d")
                    if last_date.date() == now.date():
                        return False
                except:
                    pass

            # Verificar patrón
            repeat = task.get("repeat", "").lower()
            weekday = now.strftime("%A").lower()

            if repeat == "daily":
                return True
            elif repeat == "weekdays":
                return weekday in ["monday", "tuesday", "wednesday", "thursday", "friday"]
            elif repeat == "weekends":
                return weekday in ["saturday", "sunday"]
            elif "," in repeat:
                if re.match(r'^[a-z]+(,[a-z]+)*$', repeat):
                    days = [d.strip().lower() for d in repeat.split(",")]
                    return weekday in days
                elif re.match(r'^\d+(,\d+)*$', repeat):
                    days = [int(d.strip()) for d in repeat.split(",")]
                    return now.day in days

            return False

        except Exception as e:
            self.logger.error(f"Error en _is_recurring_due: {e}")
            return False

    def _is_advanced_recurring_due(self, task, now):
        """Verificar tarea recurrente avanzada"""
        try:
            time_str = task.get("time")
            if not time_str or not isinstance(time_str, str):
                return False

            task_time = datetime.strptime(time_str, "%H:%M").time()

            # Verificar hora
            if now.hour != task_time.hour or now.minute != task_time.minute:
                return False

            # Verificar si ya se disparó hoy
            last_triggered = task.get("last_triggered")
            if last_triggered and isinstance(last_triggered, str):
                try:
                    last_date = datetime.strptime(last_triggered[:10], "%Y-%m-%d")
                    if last_date.date() == now.date():
                        return False
                except:
                    pass

            # Verificar fecha inicio
            start_date_str = task.get("start_date")
            if start_date_str and isinstance(start_date_str, str):
                try:
                    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
                    if now.date() < start_date.date():
                        return False
                except:
                    pass

            # Verificar días semana
            days_of_week = task.get("days_of_week", [])
            if days_of_week:
                if days_of_week == "all":
                    pass
                else:
                    current_weekday = now.strftime("%A").lower()
                    if isinstance(days_of_week, list):
                        days_lower = [d.lower() for d in days_of_week]
                        if current_weekday not in days_lower:
                            return False

            # Verificar días del mes
            days_of_month = task.get("days_of_month", [])
            if days_of_month and isinstance(days_of_month, list):
                if now.day not in days_of_month:
                    return False

            # Marcar como disparada
            task["last_triggered"] = now.strftime("%Y-%m-%d %H:%M:%S")
            self.save_tasks()

            return True

        except Exception as e:
            self.logger.error(f"Error en _is_advanced_recurring_due: {e}")
            return False

    def get_tasks_by_date(self, date_str=None):
        """
        Obtener tareas para una fecha específica - NUEVO MÉTODO

        Args:
            date_str: Fecha "YYYY-MM-DD" (None para hoy)

        Returns:
            list: Tareas para esa fecha
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        tasks_for_date = []

        for task in self.tasks:
            if not task.get("enabled", True):
                continue

            # Tareas normales
            if "datetime" in task:
                task_date = task["datetime"][:10]
                if task_date == date_str:
                    tasks_for_date.append(task)

            # Tareas recurrentes
            elif task.get("type") == "recurring":
                task_date = datetime.strptime(date_str, "%Y-%m-%d")

                # Verificar días de semana
                days_of_week = task.get("days_of_week", [])
                if days_of_week:
                    if days_of_week == "all":
                        weekday_match = True
                    else:
                        current_weekday = task_date.strftime("%A").lower()
                        weekday_match = current_weekday in [d.lower() for d in days_of_week]
                else:
                    weekday_match = True

                # Verificar días del mes
                days_of_month = task.get("days_of_month", [])
                if days_of_month:
                    monthday_match = task_date.day in days_of_month
                else:
                    monthday_match = True

                # Verificar fecha inicio
                start_date_str = task.get("start_date")
                start_match = True
                if start_date_str:
                    try:
                        start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
                        start_match = task_date.date() >= start_date.date()
                    except:
                        pass

                if weekday_match and monthday_match and start_match:
                    tasks_for_date.append(task)

        return tasks_for_date

    def complete_task(self, task_id):
        """Marcar tarea como completada"""
        for i, task in enumerate(self.tasks):
            if task.get("id") == task_id:
                if "repeat" in task or task.get("type") == "recurring":
                    # Tarea recurrente: solo registrar
                    if "completed_instances" not in task:
                        task["completed_instances"] = []
                    task["completed_instances"].append({
                        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                    task["last_triggered"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self.save_tasks()
                    return True
                else:
                    # Tarea normal: eliminar
                    self.tasks.pop(i)
                    self.save_tasks()
                    return True
        return False

    def toggle_task(self, task_id, enabled=None):
        """
        Activar/desactivar tarea - NUEVO MÉTODO

        Args:
            task_id: ID de la tarea
            enabled: Estado deseado (None para toggle)

        Returns:
            bool: True si se cambió
        """
        for task in self.tasks:
            if task.get("id") == task_id:
                if enabled is not None:
                    task["enabled"] = enabled
                else:
                    task["enabled"] = not task.get("enabled", True)
                self.save_tasks()
                estado = "activada" if task["enabled"] else "desactivada"
                self.logger.info(f"Tarea {task_id} {estado}")
                return True
        return False

    def remove_task_by_id(self, task_id):
        """Eliminar tarea por ID"""
        original_len = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.get("id") != task_id]
        if len(self.tasks) < original_len:
            self.save_tasks()
            return True
        return False

    def clear_completed(self):
        """Eliminar tareas completadas (no recurrentes)"""
        now = datetime.now()
        new_tasks = []
        removed = 0

        for task in self.tasks:
            # Mantener recurrentes
            if "repeat" in task or task.get("type") == "recurring":
                new_tasks.append(task)
            # Mantener futuras
            elif "datetime" in task:
                try:
                    task_time = datetime.strptime(task["datetime"], "%Y-%m-%d %H:%M")
                    if task_time > now:
                        new_tasks.append(task)
                    else:
                        removed += 1
                except:
                    new_tasks.append(task)
            else:
                new_tasks.append(task)

        if removed > 0:
            self.tasks = new_tasks
            self.save_tasks()
            self.logger.info(f"{removed} tareas completadas eliminadas")

        return removed > 0

    def get_statistics(self):
        """Obtener estadísticas"""
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")

        return {
            "total_tasks": len(self.tasks),
            "recurring_tasks": len([t for t in self.tasks if "repeat" in t or t.get("type") == "recurring"]),
            "enabled_tasks": len([t for t in self.tasks if t.get("enabled", True)]),
            "today_tasks": len([t for t in self.tasks if t.get("datetime", "").startswith(today)]),
            "upcoming_tasks": len([
                t for t in self.tasks
                if "datetime" in t and t.get("datetime", "").startswith(today)
            ])
        }