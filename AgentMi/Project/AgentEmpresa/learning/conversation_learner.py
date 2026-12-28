# learning/conversation_learner.py
"""
Sistema de aprendizaje automático para mejorar conversaciones
Aprende de interacciones exitosas y fracasos
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict


class ConversationLearner:
    """
    Aprende de conversaciones para mejorar respuestas futuras
    """
    
    def __init__(self):
        self.learning_file = Path("./data/conversation_learning.json")
        self.learning_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Datos de aprendizaje
        self.successful_responses: Dict[str, List[str]] = defaultdict(list)
        self.failed_patterns: Dict[str, int] = defaultdict(int)
        self.response_templates: Dict[str, List[str]] = {}
        
        self._load()
    
    def _load(self):
        if self.learning_file.exists():
            try:
                data = json.loads(self.learning_file.read_text(encoding='utf-8'))
                self.successful_responses = defaultdict(list, data.get("successful", {}))
                self.failed_patterns = defaultdict(int, data.get("failed", {}))
                self.response_templates = data.get("templates", {})
            except:
                pass
    
    def _save(self):
        data = {
            "successful": dict(self.successful_responses),
            "failed": dict(self.failed_patterns),
            "templates": self.response_templates,
            "last_update": datetime.now().isoformat()
        }
        self.learning_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def mark_success(self, intent: str, response: str):
        """Marca una respuesta como exitosa"""
        self.successful_responses[intent].append(response)
        # Mantener solo las últimas 10 por intento
        if len(self.successful_responses[intent]) > 10:
            self.successful_responses[intent] = self.successful_responses[intent][-10:]
        self._save()
    
    def mark_failure(self, pattern: str):
        """Registra un patrón de fallo"""
        self.failed_patterns[pattern] += 1
        self._save()
    
    def get_best_response(self, intent: str) -> Optional[str]:
        """Obtiene la mejor respuesta para un intento"""
        if intent in self.successful_responses and self.successful_responses[intent]:
            # Priorizar respuestas que han funcionado bien
            return self.successful_responses[intent][-1]  # La más reciente exitosa
        return None
    
    def get_templates(self, intent: str) -> List[str]:
        """Obtiene plantillas para un intento"""
        return self.response_templates.get(intent, [])
    
    def add_template(self, intent: str, template: str):
        """Agrega una plantilla de respuesta"""
        if intent not in self.response_templates:
            self.response_templates[intent] = []
        if template not in self.response_templates[intent]:
            self.response_templates[intent].append(template)
        self._save()