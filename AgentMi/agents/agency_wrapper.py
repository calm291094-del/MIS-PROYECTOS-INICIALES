# agents/agency_wrapper.py
import re
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from agents.base_agent import BaseAgent
from tools.local_llm import get_gemma_llm


class AgencyAgentWrapper(BaseAgent):
    """
    Wrapper que convierte un archivo .md de The Agency en un agente ejecutable.
    """
    
    def __init__(self, md_file_path: Path):
        # Parsear el archivo Markdown con frontmatter YAML
        self.raw_content = md_file_path.read_text(encoding='utf-8')
        self.frontmatter = self._parse_frontmatter()
        self.agent_name = self.frontmatter.get('name', md_file_path.stem)
        
        # Construir system prompt a partir del contenido
        system_prompt = self._build_system_prompt()
        
        super().__init__(name=self.agent_name, system_prompt=system_prompt)
        print(f"✅ Cargado agente: {self.agent_name}")

    def _parse_frontmatter(self) -> Dict[str, Any]:
        if self.raw_content.startswith('---'):
            parts = self.raw_content.split('---', 2)
            if len(parts) >= 2:
                try:
                    return yaml.safe_load(parts[1]) or {}
                except:
                    pass
        return {}
    
    def _build_system_prompt(self) -> str:
        body = self.raw_content
        if self.raw_content.startswith('---'):
            parts = self.raw_content.split('---', 2)
            if len(parts) >= 3:
                body = parts[2].strip()
        
        desc = self.frontmatter.get('description', '')
        return f"""{desc}

{body}

INSTRUCCIONES IMPORTANTES:
1. Responde SIEMPRE en ESPAÑOL.
2. Sigue el proceso de trabajo descrito.
3. Proporciona entregables concretos.
4. Sé específico en tus respuestas."""

    # Método obligatorio de BaseAgent
    def process(self, query: str, user_id: str = "default") -> str:
        # Usar el método ya implementado en BaseAgent que maneja memoria y LLM
        return super().process(query, user_id)


def load_agency_agents(agency_dir: Path) -> Dict[str, AgencyAgentWrapper]:
    """
    Carga todos los agentes de The Agency desde una carpeta.
    """
    agents = {}
    
    if not agency_dir.exists():
        print(f"⚠️ Carpeta no encontrada: {agency_dir}")
        return agents
    
    # Buscar archivos .md recursivamente
    for md_file in agency_dir.rglob("*.md"):
        try:
            wrapper = AgencyAgentWrapper(md_file)
            agents[wrapper.agent_name.lower()] = wrapper
        except Exception as e:
            print(f"❌ Error cargando {md_file.name}: {e}")
    
    print(f"📦 {len(agents)} agentes cargados desde The Agency")
    return agents