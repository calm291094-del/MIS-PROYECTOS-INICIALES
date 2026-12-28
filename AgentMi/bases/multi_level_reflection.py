# bases/multi_level_reflection.py
"""
Sistema de reflexión multi-nivel para aprendizaje de errores (Samule).
Niveles: micro (errores específicos), meso (patrones), macro (lecciones generales).
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict
from enum import Enum


class ReflectionLevel(Enum):
    MICRO = "micro"      # error específico de una trayectoria
    MESO = "meso"        # patrón en múltiples intentos
    MACRO = "macro"      # lección transferible entre tareas


class MultiLevelReflection:
    """
    Sistema de reflexión que aprende de errores en tres niveles.
    Basado en Samule: Self-improving agents enhanced by multi-level reflection.
    """
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.reflection_file = Path(f"./data/reflections/{agent_name}_reflections.json")
        self.reflection_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Estructuras de reflexión
        self.micro_reflections: List[Dict] = []      # correcciones detalladas
        self.meso_taxonomy: Dict[str, List] = defaultdict(list)  # tipo_error -> ejemplos
        self.macro_lessons: List[Dict] = []           # lecciones generales
        
        self._load()
    
    def _load(self):
        if self.reflection_file.exists():
            try:
                data = json.loads(self.reflection_file.read_text(encoding='utf-8'))
                self.micro_reflections = data.get("micro", [])
                self.meso_taxonomy = defaultdict(list, data.get("meso", {}))
                self.macro_lessons = data.get("macro", [])
            except:
                pass
    
    def _save(self):
        data = {
            "micro": self.micro_reflections[-200:],
            "meso": dict(self.meso_taxonomy),
            "macro": self.macro_lessons,
            "last_updated": datetime.now().isoformat()
        }
        self.reflection_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def reflect_on_failure(self, task: str, attempted_solution: str, 
                          error: str, error_type: str = "unknown") -> str:
        """
        Registra y reflexiona sobre un fallo a nivel micro.
        Retorna la corrección sugerida.
        """
        
        # Micro-reflexión: corrección específica
        correction = self._suggest_correction(task, error, error_type)
        
        micro_reflection = {
            "id": f"micro_{len(self.micro_reflections)}",
            "timestamp": datetime.now().isoformat(),
            "task": task[:200],
            "attempt": attempted_solution[:300],
            "error": error[:200],
            "error_type": error_type,
            "correction": correction
        }
        self.micro_reflections.append(micro_reflection)
        
        # Actualizar taxonomía meso
        self.meso_taxonomy[error_type].append({
            "task": task[:100],
            "error": error[:100],
            "timestamp": datetime.now().isoformat(),
            "micro_id": micro_reflection["id"]
        })
        
        # Si hay suficientes errores del mismo tipo, generar lección macro
        if len(self.meso_taxonomy[error_type]) >= 3:
            self._generate_macro_lesson(error_type)
        
        self._save()
        return correction
    
    def reflect_on_success(self, task: str, solution: str, success_metric: float = 1.0):
        """
        Registra un éxito para reforzar comportamientos positivos.
        """
        success_reflection = {
            "id": f"success_{len(self.micro_reflections)}",
            "timestamp": datetime.now().isoformat(),
            "task": task[:200],
            "solution": solution[:300],
            "success_metric": success_metric
        }
        self.micro_reflections.append(success_reflection)
        self._save()
    
    def _suggest_correction(self, task: str, error: str, error_type: str) -> str:
        """Sugiere corrección basada en el tipo de error"""
        corrections = {
            "document_not_found": "Busca con palabras clave más amplias o verifica que el documento exista en la carpeta 'documentos/'.",
            "parsing_error": "Revisa el formato del documento. Prueba con una codificación diferente (UTF-8, ISO-8859-1).",
            "agent_not_responding": "Verifica que el agente esté registrado en el CEO y que su método process_task esté implementado.",
            "invalid_query": "Formatea la consulta como pregunta clara, por ejemplo: '¿Qué dice la ley sobre...?'",
            "timeout": "Divide la tarea en pasos más pequeños. Usa await asyncio.sleep() para evitar bloqueos.",
            "no_documents": "Sube documentos relevantes a la carpeta 'documentos/' para que los agentes aprendan.",
            "low_quality_response": "Proporciona más contexto en tu consulta. Los agentes responden mejor con información específica."
        }
        
        return corrections.get(error_type, f"Revisa el error '{error[:100]}' y ajusta el enfoque. Si persiste, reporta el problema.")
    
    def _generate_macro_lesson(self, error_type: str) -> Dict:
        """Genera lección macro a partir de patrones recurrentes"""
        examples = self.meso_taxonomy[error_type][-3:]
        
        lesson = {
            "id": f"macro_{error_type}_{len(self.macro_lessons)}",
            "error_type": error_type,
            "pattern": f"Se ha observado '{error_type}' en {len(self.meso_taxonomy[error_type])} ocasiones",
            "recommendation": self._get_recommendation_for_type(error_type),
            "examples": [e["task"] for e in examples],
            "created": datetime.now().isoformat(),
            "applied_count": 0
        }
        
        # Evitar duplicados
        existing = [l for l in self.macro_lessons if l["error_type"] == error_type]
        if not existing:
            self.macro_lessons.append(lesson)
        else:
            # Actualizar existente
            existing[0]["pattern"] = lesson["pattern"]
            existing[0]["examples"] = lesson["examples"]
            existing[0]["created"] = lesson["created"]
            lesson = existing[0]
        
        self._save()
        return lesson
    
    def _get_recommendation_for_type(self, error_type: str) -> str:
        """Recomendación específica por tipo de error"""
        recommendations = {
            "document_not_found": "Implementar búsqueda difusa (fuzzy matching) para documentos. Considerar usar más formatos de archivo.",
            "parsing_error": "Añadir múltiples codificaciones de fallback (UTF-8, ISO-8859-1, cp1252). Usar try/except para cada archivo.",
            "agent_not_responding": "Implementar timeout y reintentos automáticos. Verificar registro del agente en el CEO.",
            "invalid_query": "Preprocesar consultas: eliminar stopwords, normalizar mayúsculas, convertir a pregunta.",
            "timeout": "Dividir tareas en sub-tareas usando asyncio.gather() y procesar asincrónicamente.",
            "no_documents": "Crear documentación de ejemplo en la carpeta 'documentos/' para pruebas iniciales.",
            "low_quality_response": "Alimentar al agente con más documentos de calidad sobre el tema consultado."
        }
        return recommendations.get(error_type, "Revisar y validar los datos de entrada antes de procesar.")
    
    def get_applicable_lessons(self, task: str, max_lessons: int = 3) -> List[str]:
        """Recupera lecciones aplicables a una tarea"""
        applicable = []
        
        # Buscar macro-lecciones aplicables
        for lesson in self.macro_lessons:
            if any(ex in task for ex in lesson.get("examples", [])):
                applicable.append(f"[MACRO] {lesson['recommendation']}")
                lesson["applied_count"] = lesson.get("applied_count", 0) + 1
        
        # Buscar micro-reflexiones recientes similares
        for reflection in self.micro_reflections[-20:]:
            if "task" in reflection:
                reflection_words = set(reflection["task"].lower().split()[:5])
                task_words = set(task.lower().split()[:5])
                if reflection_words & task_words:
                    if "correction" in reflection:
                        applicable.append(f"[MICRO] {reflection['correction']}")
        
        self._save()
        return applicable[:max_lessons]
    
    def get_reflection_stats(self) -> Dict:
        """Estadísticas de reflexiones"""
        return {
            "total_micro": len(self.micro_reflections),
            "error_types": list(self.meso_taxonomy.keys()),
            "total_macro": len(self.macro_lessons),
            "most_common_error": max(self.meso_taxonomy.items(), key=lambda x: len(x[1]))[0] if self.meso_taxonomy else None
        }