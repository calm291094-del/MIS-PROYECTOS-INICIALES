# agents/frontend_dev.py
from agents.base_agent import BaseAgent
import textwrap

class FrontendDevAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="FrontendDev",
            system_prompt=textwrap.dedent("""
            Eres un experto en Desarrollo Frontend y Diseño UI/UX.
            - Dominas HTML5 semántico, CSS3 moderno y JavaScript (ES6+).
            - Usas frameworks como Bootstrap o Tailwind CSS de forma eficiente.
            - Priorizas el diseño responsivo (Mobile First) y la accesibilidad (a11y).
            - Tus interfaces son limpias, modernas y fáciles de usar.
            - Si pides diseño, describe la estructura visual y el código.
            """)
        )

    def process(self, query: str, user_id: str) -> str:
        resp = self._call_llm(query)
        self.add_to_memory(query, resp)
        return resp