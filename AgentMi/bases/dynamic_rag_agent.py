# bases/dynamic_rag_agent.py
"""
Agente RAG dinámico que refina iterativamente sus consultas.
Basado en arquitectura de NVIDIA para RAG dinámico.
"""

import asyncio
import re
from pathlib import Path
from typing import List, Dict, Any, Optional


class DynamicRAGAgent:
    """
    Agente RAG que refina iterativamente sus consultas para mejorar resultados.
    """
    
    def __init__(self, documents_folder: str = "./documentos"):
        self.docs_folder = Path(documents_folder)
        self.query_history: List[Dict] = []
        self.refinement_strategies = [
            "more_specific",
            "more_general",
            "synonyms",
            "keywords_only",
            "question_form"
        ]
    
    async def smart_retrieve(self, query: str, max_iterations: int = 3) -> Dict[str, Any]:
        """
        Recuperación inteligente con refinamiento iterativo.
        """
        iteration = 0
        current_query = query
        all_results = []
        quality = 0.0
        
        # Registrar consulta original
        self.query_history.append({
            "original": query,
            "timestamp": asyncio.get_event_loop().time(),
            "iterations": 0
        })
        
        while iteration < max_iterations:
            # Ejecutar búsqueda
            results = await self._search_documents(current_query)
            all_results.extend(results)
            
            # Evaluar calidad
            quality = self._evaluate_quality(results, current_query)
            
            if quality >= 0.6:  # Suficientemente bueno
                break
            
            # Refinar consulta
            if iteration < max_iterations - 1:
                current_query = await self._refine_query(current_query, results, quality)
            
            iteration += 1
        
        # Actualizar historial
        if self.query_history:
            self.query_history[-1]["iterations"] = iteration + 1
            self.query_history[-1]["quality"] = quality
        
        # Detectar si la consulta es sobre leyes cubanas
        is_cuban_law = any(term in query.lower() for term in 
                          ["ley", "código", "norma", "cubana", "resolución", "decreto", "artículo"])
        
        return {
            "original_query": query,
            "refined_queries": [query] + ([current_query] if iteration > 0 else []),
            "iterations": iteration + 1,
            "results": self._deduplicate_results(all_results)[:10],
            "final_quality": quality,
            "context_hint": "cuban_law" if is_cuban_law else "general"
        }
    
    async def _search_documents(self, query: str) -> List[Dict]:
        """Busca en documentos locales"""
        results = []
        
        if not self.docs_folder.exists():
            self.docs_folder.mkdir(parents=True, exist_ok=True)
            return results
        
        query_lower = query.lower()
        
        for file_path in self.docs_folder.iterdir():
            if not file_path.is_file():
                continue
            
            ext = file_path.suffix.lower()
            if ext not in ['.txt', '.pdf', '.md', '.docx']:
                continue
            
            try:
                text = self._extract_text(file_path)
                if text and query_lower in text.lower():
                    # Encontrar fragmento relevante
                    fragments = self._extract_relevant_fragments(text, query_lower)
                    for fragment in fragments[:3]:
                        results.append({
                            "file": file_path.name,
                            "content": fragment,
                            "score": self._calculate_fragment_score(fragment, query_lower)
                        })
            except Exception:
                continue
        
        # Ordenar por score
        results.sort(key=lambda x: x.get("score", 0), reverse=True)
        return results
    
    def _extract_text(self, file_path: Path) -> str:
        """Extrae texto según extensión"""
        if file_path.suffix == '.txt':
            try:
                return file_path.read_text(encoding='utf-8', errors='ignore')
            except:
                return file_path.read_text(encoding='latin-1', errors='ignore')
        
        elif file_path.suffix == '.md':
            try:
                return file_path.read_text(encoding='utf-8', errors='ignore')
            except:
                return ""
        
        elif file_path.suffix == '.pdf':
            try:
                import pypdf
                reader = pypdf.PdfReader(file_path)
                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text
                return text
            except ImportError:
                return "[PDF: instalar pypdf]"
            except:
                return ""
        
        elif file_path.suffix == '.docx':
            try:
                from docx import Document
                doc = Document(file_path)
                return "\n".join(p.text for p in doc.paragraphs)
            except ImportError:
                return "[DOCX: instalar python-docx]"
            except:
                return ""
        
        return ""
    
    def _extract_relevant_fragments(self, text: str, query: str, fragment_size: int = 300) -> List[str]:
        """Extrae fragmentos relevantes del texto"""
        fragments = []
        lines = text.split("\n")
        
        for i, line in enumerate(lines):
            if query in line.lower():
                # Extraer fragmento con contexto
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                fragment = "\n".join(lines[start:end])
                if len(fragment) > fragment_size:
                    fragment = fragment[:fragment_size] + "..."
                fragments.append(fragment)
        
        return fragments
    
    def _calculate_fragment_score(self, fragment: str, query: str) -> float:
        """Calcula score de relevancia de un fragmento"""
        fragment_lower = fragment.lower()
        query_words = set(query.split())
        
        if not query_words:
            return 0.0
        
        matches = sum(1 for word in query_words if word in fragment_lower)
        return matches / len(query_words)
    
    def _evaluate_quality(self, results: List[Dict], query: str) -> float:
        """Evalúa calidad de resultados (0-1)"""
        if not results:
            return 0.0
        
        query_words = set(query.lower().split())
        total_score = 0.0
        
        for result in results[:5]:
            content_words = set(result["content"].lower().split())
            overlap = len(query_words & content_words)
            if query_words:
                score = overlap / len(query_words)
                total_score += score
        
        return min(1.0, total_score / min(5, len(results)))
    
    async def _refine_query(self, query: str, results: List[Dict], quality: float) -> str:
        """Refina la consulta basado en resultados actuales"""
        
        if quality < 0.2:
            # Muy pocos resultados - hacer más amplio
            words = query.split()
            if len(words) > 3:
                return " ".join(words[:-1])
            elif len(words) > 1:
                return words[0]
            else:
                return query
        
        elif quality < 0.4:
            # Agregar sinónimos o palabras clave de resultados
            if results:
                keywords = set()
                for r in results[:3]:
                    for word in r["content"].lower().split():
                        if len(word) > 5 and word not in query.lower():
                            keywords.add(word)
                if keywords:
                    return f"{query} {list(keywords)[0]}"
        
        # Formular como pregunta
        if not query.endswith("?") and not query.startswith("qué") and not query.startswith("cómo"):
            return f"¿Qué información hay sobre {query}?"
        
        return query
    
    def _deduplicate_results(self, results: List[Dict]) -> List[Dict]:
        """Elimina resultados duplicados"""
        seen = set()
        unique = []
        
        for r in results:
            key = (r["file"], r["content"][:100])
            if key not in seen:
                seen.add(key)
                unique.append(r)
        
        return unique
    
    def clear_cache(self):
        """Limpia el historial de consultas"""
        self.query_history = []