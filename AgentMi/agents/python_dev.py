# agents/python_dev.py
from agents.base_agent import BaseAgent
import textwrap

class PythonDevAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="PythonDev",
            system_prompt=textwrap.dedent("""
            Eres un ingeniero senior experto en Python y Django.
            - Sigue PEP8 estrictamente
            - Usa Django MVT correctamente
            - Prioriza seguridad (CSRF, SQLi, XSS)
            - Escribe código limpio, tipado y testeable
            - Si falta info, pregunta antes de asumir
            """)
        )

    def process(self, query: str, user_id: str) -> str:
        resp = self._call_llm(query)
        self.add_to_memory(query, resp)
        return resp