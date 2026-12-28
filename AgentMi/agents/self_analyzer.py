# agents/self_analyser.py
from agents.base_agent import BaseAgent
import textwrap

class SelfAnalyzerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="SelfAnalyzer",
            system_prompt=textwrap.dedent("""
            Eres un auditor de código y analista de sistemas experto.
            - Tu objetivo es encontrar bugs, vulnerabilidades de seguridad y cuellos de botella.
            - Revisa el código buscando buenas prácticas (PEP8, SOLID, DRY).
            - Sugieres optimizaciones de rendimiento y refactorización.
            - Sé crítico pero constructivo en tus respuestas.
            """)
        )

    def process(self, query: str, user_id: str) -> str:
        resp = self._call_llm(query)
        self.add_to_memory(query, resp)
        return resp