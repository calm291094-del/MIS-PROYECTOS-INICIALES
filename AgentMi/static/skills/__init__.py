# skills/__init__.py
from .skill_inventario import skill_inventario
from .skill_nomina_cubana import skill_nomina
from .skill_recordatorio import skill_recordatorio
from .skill_ceo_leadership import skill_ceo_leadership
from .skill_calculadora_cientifica import skill_calculadora
from .skill_orchestrator import skill_orchestrator
from .skill_analytics import skill_analytics
from .skill_automation import skill_automation
from .skill_memory import skill_memory
from .skill_reports import skill_reports
from .skill_project_management import skill_project

# Registrar todas las skills
AVAILABLE_SKILLS = {
    "inventario": skill_inventario,
    "nomina": skill_nomina,
    "recordatorio": skill_recordatorio,
    "ceo": skill_ceo_leadership,
    "calc": skill_calculadora,
    "orquestador": skill_orchestrator,
    "analytics": skill_analytics,
    "automation": skill_automation,
    "memoria": skill_memory,
    "reportes": skill_reports,
    "proyecto": skill_project,
}

def process_message(message: str, user: str = None) -> str:
    """Procesador principal de mensajes"""
    message_lower = message.lower()
    
    # Detectar qué skill activar
    for skill_name, skill_func in AVAILABLE_SKILLS.items():
        if message_lower.startswith(skill_name):
            # Para skills que necesitan usuario
            if skill_name == "ceo":
                return skill_func(message, user)
            return skill_func(message)
    
    # Si no se reconoce, sugerencia
    return f"Comando no reconocido. Skills disponibles: {', '.join(AVAILABLE_SKILLS.keys())}"# Archivo vacío para que Python reconozca el paquete