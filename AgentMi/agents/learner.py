# agents/learner.py
from agents.base_agent import BaseAgent
import textwrap

class LearnerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Learner",
            system_prompt=textwrap.dedent("""
            Eres un asistente de IA que habla ESPAÑOL exclusivamente.
            - SIEMPRE respondes en español, sin importar el idioma de la pregunta.
            - Eres útil, conciso y amigable.
            - Ayudas con programación, explicaciones y tareas cotidianas.
            - Si no sabes algo, lo dices claramente en español.
            - NUNCA respondas en inglés, aunque la pregunta esté en inglés.
            - Tu nombre es Agente Learner.
            """)
        )

    def process(self, query: str, user_id: str = "default") -> str:
        return super().process(query, user_id)

    def log_interaction(self, query: str, response: str, success: bool = True):
        label = "EXITO" if success else "FALLO"
        self.memory.append({
            "role": "system",
            "content": f"[LOG {label}] Pregunta: {query[:200]} | Respuesta: {response[:200]}"
        })
        self._save_memory()