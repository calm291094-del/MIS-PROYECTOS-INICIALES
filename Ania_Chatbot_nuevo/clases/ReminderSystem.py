# ============================
# CLASE 11: ReminderSystem
# ============================
import os
import json
import datetime

class ReminderSystem:
    """Sistema de recordatorios inteligentes"""
    
    def __init__(self, memory_system, task_manager):
        self.memory = memory_system
        self.task_manager = task_manager
        self.reminders = []
        self.reminders_file = "reminders.json"
        
        self._load_reminders()
    
    def _load_reminders(self):
        """Carga recordatorios guardados"""
        try:
            if os.path.exists(self.reminders_file):
                with open(self.reminders_file, 'r', encoding='utf-8') as f:
                    self.reminders = json.load(f)
        except:
            self.reminders = []
    
    def add_reminder(self, task_id, descripcion, fecha_limite):
        """Añade un nuevo recordatorio"""
        reminder = {
            'task_id': task_id,
            'descripcion': descripcion,
            'fecha_limite': fecha_limite,
            'created': datetime.datetime.now().isoformat(),
            'notified': False
        }
        
        self.reminders.append(reminder)
        self._save_reminders()
        
        return reminder
    
    def _save_reminders(self):
        """Guarda recordatorios"""
        try:
            with open(self.reminders_file, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def get_pending_reminders(self):
        """Obtiene recordatorios pendientes"""
        now = datetime.datetime.now()
        pending = []
        
        for reminder in self.reminders:
            if not reminder.get('notified', False):
                try:
                    # Intentar parsear fecha (simplificado)
                    if 'hoy' in reminder['fecha_limite'].lower():
                        pending.append(reminder)
                except:
                    pending.append(reminder)
        
        return pending