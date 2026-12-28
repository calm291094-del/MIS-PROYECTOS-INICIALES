# learning/auto_trainer.py
"""
Entrenador automático que refuerza conversaciones exitosas
"""

import re
import random
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple


class AutoTrainer:
    """
    Analiza conversaciones y entrena al sistema automáticamente
    """
    
    def __init__(self, ceo_agent):
        self.ceo = ceo_agent
        self.conversation_log = Path("./data/conversations.json")
        self.training_log = Path("./data/training_log.json")
        
        # Plantillas para aprender
        self.saludos_aprendidos = []
        self.respuestas_aprendidas = []
        
        self._load_previous()
    
    def _load_previous(self):
        if self.training_log.exists():
            try:
                import json
                data = json.loads(self.training_log.read_text(encoding='utf-8'))
                self.saludos_aprendidos = data.get("saludos", [])
                self.respuestas_aprendidas = data.get("respuestas", [])
            except:
                pass
    
    def _save(self):
        import json
        data = {
            "saludos": self.saludos_aprendidos[-100:],
            "respuestas": self.respuestas_aprendidas[-100:],
            "last_update": datetime.now().isoformat()
        }
        self.training_log.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    
    def analyze_and_train(self, message: str, response: str, success: bool):
        """
        Analiza una interacción y entrena al sistema
        """
        if success:
            # Aprender de respuestas exitosas
            self._learn_successful_pattern(message, response)
        else:
            # Aprender de errores
            self._learn_from_error(message, response)
    
    def _learn_successful_pattern(self, message: str, response: str):
        """Aprende de patrones exitosos"""
        # Detectar si es un saludo
        if re.search(r"^(hola|buenas|hey|saludos)", message.lower()):
            if response not in self.saludos_aprendidos:
                self.saludos_aprendidos.append(response)
                self._save()
                print(f"📚 AutoTrainer: Aprendí nuevo saludo exitoso")
        
        # Detectar si es una despedida
        if re.search(r"(adiós|chao|nos vemos|hasta luego)", message.lower()):
            if response not in self.respuestas_aprendidas:
                self.respuestas_aprendidas.append(response)
                self._save()
                print(f"📚 AutoTrainer: Aprendí nueva despedida exitosa")
    
    def _learn_from_error(self, message: str, response: str):
        """Aprende de patrones fallidos para no repetirlos"""
        # Analizar por qué falló
        if "no entendí" in response.lower() or "no sé" in response.lower():
            # Necesita mejorar para este tipo de mensaje
            print(f"📚 AutoTrainer: Detecté área de mejora para: '{message[:50]}...'")
    
    def generate_improvement_suggestions(self) -> List[str]:
        """Genera sugerencias de mejora"""
        suggestions = []
        
        if len(self.saludos_aprendidos) < 3:
            suggestions.append("Agrega más variaciones de saludos a los agentes")
        
        if len(self.respuestas_aprendidas) < 3:
            suggestions.append("Agrega más variaciones de respuestas a despedidas")
        
        return suggestions