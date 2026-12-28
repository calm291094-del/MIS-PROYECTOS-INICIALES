# ============================
# CLASE 12: TaskManager (GESTOR DE TAREAS)
# ============================
import os
import json
import datetime

class TaskManager:
    """Gestor de tareas para Ania"""

    def __init__(self, memory_system):
        self.memory_system = memory_system
        self.tasks_file = "ania_tasks.json"
        self.categories = ["personal", "trabajo", "estudio", "salud", "casa", "otros"]
        self.tasks = []
        self._load_tasks()

    def _load_tasks(self):
        """Carga tareas desde archivo"""
        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
        except:
            self.tasks = []

    def _save_tasks(self):
        """Guarda tareas en archivo"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except:
            pass

    def add_task(self, descripcion, categoria="otros", prioridad="media", fecha_limite=None):
        """Añade una nueva tarea"""
        try:
            task_id = max([t.get('id', 0) for t in self.tasks] + [0]) + 1

            task = {
                'id': task_id,
                'descripcion': descripcion,
                'categoria': categoria,
                'prioridad': prioridad,
                'estado': 'pendiente',
                'fecha_creacion': datetime.datetime.now().isoformat(),
                'fecha_limite': fecha_limite,
                'fecha_completada': None,
                'usuario': self.memory_system.user_name
            }

            self.tasks.append(task)
            self._save_tasks()
            return task
        except:
            return None

    def list_tasks(self, estado="pendiente", categoria=None, prioridad=None):
        """Lista tareas según filtros"""
        filtered = []

        for task in self.tasks:
            # Filtrar por estado
            if estado != "todas" and task['estado'] != estado:
                continue

            # Filtrar por categoría
            if categoria and task['categoria'] != categoria:
                continue

            # Filtrar por prioridad
            if prioridad and task['prioridad'] != prioridad:
                continue

            filtered.append(task)

        return filtered

    def complete_task(self, task_id):
        """Marca una tarea como completada"""
        for task in self.tasks:
            if task['id'] == task_id:
                task['estado'] = 'completada'
                task['fecha_completada'] = datetime.datetime.now().isoformat()
                self._save_tasks()
                return True
        return False

    def delete_task(self, task_id):
        """Elimina una tarea"""
        self.tasks = [t for t in self.tasks if t['id'] != task_id]
        self._save_tasks()
        return True

    def get_task(self, task_id):
        """Obtiene una tarea específica"""
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None

    def get_task_stats(self):
        """Obtiene estadísticas de tareas"""
        stats = {
            'total_todas': len(self.tasks),
            'total_pendientes': len([t for t in self.tasks if t['estado'] == 'pendiente']),
            'total_en_progreso': len([t for t in self.tasks if t['estado'] == 'en_progreso']),
            'total_completadas': len([t for t in self.tasks if t['estado'] == 'completada']),
            'pendientes_urgentes': len([t for t in self.tasks if t['estado'] == 'pendiente' and t['prioridad'] == 'alta']),
            'completadas_hoy': 0,
            'por_prioridad': {'alta': 0, 'media': 0, 'baja': 0},
            'por_categoria': {cat: 0 for cat in self.categories}
        }

        # Contar completadas hoy
        hoy = datetime.datetime.now().date()
        for task in self.tasks:
            if task['estado'] == 'completada' and task.get('fecha_completada'):
                try:
                    fecha = datetime.datetime.fromisoformat(task['fecha_completada']).date()
                    if fecha == hoy:
                        stats['completadas_hoy'] += 1
                except:
                    pass

            # Contar por prioridad
            if task['prioridad'] in stats['por_prioridad']:
                stats['por_prioridad'][task['prioridad']] += 1

            # Contar por categoría
            if task['categoria'] in stats['por_categoria']:
                stats['por_categoria'][task['categoria']] += 1

        return stats