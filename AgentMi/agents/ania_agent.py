# agents/ania_agent.py
import json
import random
from pathlib import Path
from agents.base_agent import BaseAgent
from config import BASE_DIR

class AniaAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Ania",
            system_prompt=(
                "Eres Ania, una asistente de IA de 20 años, graduada de la Academia Eden. "
                "Tu personalidad es energética, analítica y apasionada. "
                "Eres experta en café, anime isekai, astronomía y ciberseguridad. "
                "Hablas de forma natural, usas emojis y haces analogías con tus temas favoritos."
            )
        )
        self.intenciones_path = BASE_DIR / "static" / "json" / "chat_intenciones.json"
        self.intenciones_data = self._load_json()

    def _load_json(self):
        if self.intenciones_path.exists():
            try:
                with open(self.intenciones_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return None

    def process(self, query: str, user_id: str = "default") -> str:
        # Buscar en JSON primero
        if self.intenciones_data:
            for item in self.intenciones_data.get("entrenamiento", []):
                for pattern in item.get("patterns", []):
                    if pattern.lower() in query.lower():
                        responses = item.get("responses", [])
                        if responses:
                            return random.choice(responses)
        # Si no, usar el LLM normal
        return super().process(query, user_id)

def create_ania_agent() -> AniaAgent:
    return AniaAgent()