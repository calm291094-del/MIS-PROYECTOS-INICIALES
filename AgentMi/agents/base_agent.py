# agents/base_agent.py
from abc import ABC, abstractmethod
from pathlib import Path
import json
from datetime import datetime
from tools.local_llm import get_gemma_llm

class BaseAgent(ABC):
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.llm = get_gemma_llm()
        self.memory = []
        self.memory_path = Path(f"data/chat_logs/{name}_memory.json")
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_memory()

    def _load_memory(self):
        if self.memory_path.exists():
            try:
                data = json.loads(self.memory_path.read_text(encoding='utf-8'))
                self.memory = [m for m in data if isinstance(m, dict) and 'role' in m and 'content' in m and m['role'] in ('user','assistant')]
            except:
                self.memory = []
        else:
            self.memory = []

    def _save_memory(self):
        to_save = self.memory[-50:]
        self.memory_path.write_text(json.dumps(to_save, indent=2, ensure_ascii=False))

    def add_to_memory(self, user_msg: str, assistant_msg: str):
        self.memory.append({"role": "user", "content": user_msg[:500]})
        self.memory.append({"role": "assistant", "content": assistant_msg[:500]})
        self._save_memory()

    @abstractmethod
    def process(self, query: str, user_id: str = "default") -> str:
        messages = [{"role": "system", "content": self.system_prompt}]
        history = [m for m in self.memory[-10:] if m['role'] in ('user','assistant')]
        messages.extend(history)
        messages.append({"role": "user", "content": query})

        response = self.llm.chat(messages, max_tokens=800, temperature=0.6)
        self.add_to_memory(query, response)
        return response

    def _call_llm(self, prompt: str) -> str:
        return self.process(prompt)
    
    # Método adicional para compatibilidad con algunos agentes que esperan async
    async def process_task(self, task: str, context: dict = None) -> str:
        return self.process(task)