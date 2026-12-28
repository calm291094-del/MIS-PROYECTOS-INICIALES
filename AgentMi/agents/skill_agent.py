# agents/skill_agent.py
import json
import re
from agents.base_agent import BaseAgent
from skills import get_skill_registry   # Asegúrate de que skills.py existe

class SkillAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="SkillExecutor",
            system_prompt="Ejecutor de herramientas locales."
        )
        self.registry = get_skill_registry()

    def process(self, query: str, user_id: str) -> str:
        pattern = r"SKILL\[(\w+)\]:(\w+)\((.*)\)"
        match = re.search(pattern, query)
        if match:
            skill_name, func_name, args_str = match.groups()
            # Parsear argumentos (simplificado)
            args = [a.strip().strip("'\"") for a in args_str.split(",") if a.strip()]
            result = self.registry.call(skill_name, func_name, *args)
            if result.get("success"):
                return f"? {skill_name}.{func_name}:\n{json.dumps(result.get('result'), indent=2, ensure_ascii=False)}"
            else:
                return f"? Error: {result.get('error')}"
        # Fallback al procesamiento normal del agente base
        return super().process(query, user_id)