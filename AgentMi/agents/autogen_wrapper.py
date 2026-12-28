# agents/autogen_wrapper.py
import autogen
from tools.local_llm import get_gemma_llm

class LocalLLMAgent(autogen.ConversableAgent):
    def __init__(self, name: str, system_message: str, **kwargs):
        super().__init__(
            name=name,
            system_message=system_message,
            llm_config=False,
            **kwargs
        )
        self.local_llm = get_gemma_llm()

    def generate_reply(self, messages=None, sender=None, config=None):
        # Obtener mensajes de forma segura
        if messages is None:
            if sender and sender in self._oai_messages:
                messages = self._oai_messages[sender]
            else:
                messages = []

        if not messages:
            return "No hay contexto para responder."

        # Extraer último mensaje
        last_msg = messages[-1]
        if isinstance(last_msg, dict):
            last_content = last_msg.get("content", "")
        else:
            last_content = str(last_msg)

        # Construir prompt simple para el LLM local
        prompt = f"""System: {self.system_message}

Usuario: {last_content}

Respuesta de {self.name}:"""

        try:
            response = self.local_llm.generate(prompt, max_tokens=500, temperature=0.7)
            return response.strip()
        except Exception as e:
            return f"Error en agente {self.name}: {str(e)}"