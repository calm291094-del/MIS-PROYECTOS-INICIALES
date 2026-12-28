# tools/knowledge.py
from tools.hybrid_knowledge import get_hybrid_knowledge_base

def get_knowledge_base():
    """Retorna la instancia del sistema de conocimiento híbrido."""
    return get_hybrid_knowledge_base()

# Clase para compatibilidad con código existente
class KnowledgeBase:
    def __init__(self):
        self._hybrid = get_hybrid_knowledge_base()
    def search(self, query: str, top_k: int = 2) -> str:
        return self._hybrid.get_context(query, top_k)
    def get_context(self, query: str, top_k: int = 2, max_chars: int = 1500) -> str:
        return self._hybrid.get_context(query, top_k, max_chars)