"""
Sistema RAG mejorado con:
- Validación de fuentes
- Cross-referencing entre documentos
- Detección de contradicciones
- Confidence scoring
- Citas y referencias automáticas
"""

import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from collections import Counter

@dataclass
class Source:
    """Fuente de información"""
    file_path: str
    file_name: str
    excerpt: str
    relevance_score: float
    confidence: float
    page: Optional[int] = None
    paragraph: Optional[int] = None

@dataclass
class VerifiedFact:
    """Hecho verificado"""
    fact: str
    sources: List[Source]
    confidence: float
    contradictions: List[str]
    verified_at: datetime

class EnhancedRAG:
    """
    Sistema RAG con validación:
    - Verificación cruzada entre documentos
    - Detección de contradicciones
    - Scoring de confianza
    - Citas automáticas
    """
    
    def __init__(self, documents_dir: str = "./documentos"):
        self.documents_dir = Path(documents_dir)
        self.verified_facts: Dict[str, VerifiedFact] = {}
        self.document_index: Dict[str, Dict] = {}
        
        self._index_documents()
    
    def _index_documents(self):
        """Indexa documentos para búsqueda"""
        pass
    
    async def retrieve_with_validation(self, query: str) -> Dict[str, Any]:
        """
        Recupera información con validación cruzada
        """
        # Validar query
        if not query or not isinstance(query, str):
            return {
                "query": query or "",
                "sources": [],
                "contradictions": [],
                "response": "No se recibió una consulta válida.",
                "overall_confidence": 0.0
            }
        
        # 1. Búsqueda inicial
        initial_results = await self._search_documents(query)
        
        # 2. Validación cruzada
        validated = []
        for result in initial_results:
            cross_refs = await self._cross_reference(result, query)
            validated.append({
                "source": result,
                "cross_references": cross_refs,
                "confidence": self._calculate_confidence(result, cross_refs)
            })
        
        # 3. Detectar contradicciones
        contradictions = self._detect_contradictions(validated)
        
        # 4. Generar respuesta con citas
        response = self._generate_cited_response(validated, contradictions, query)
        
        return {
            "query": query,
            "sources": validated,
            "contradictions": contradictions,
            "response": response,
            "overall_confidence": self._calculate_overall_confidence(validated)
        }
    
    async def _search_documents(self, query: str) -> List[Source]:
        """Busca en documentos"""
        sources = []
        
        # Validar query
        if not query or not self.documents_dir.exists():
            return sources
        
        if not self.documents_dir.exists():
            return sources
        
        query_lower = query.lower()

        for file_path in self.documents_dir.iterdir():
            if not file_path.is_file():
                continue
        
            ext = file_path.suffix.lower()
            if ext not in ['.txt', '.pdf', '.md', '.docx']:
                continue

            # VALIDACIÓN ESPECIAL PARA PDF
                if ext == '.pdf':
                    if not self._is_valid_pdf(file_path):
                        print(f"⏭️ Saltando PDF inválido: {file_path.name}")
                        continue
        
            text = self._extract_text(file_path)
        
            if text is None or not isinstance(text, str) or not text:
                continue
        
            if query_lower in text.lower():       
            # Extraer texto (puede retornar None)
                text = self._extract_text(file_path)
            
            # ⚠️ CRÍTICO: Verificar que text NO sea None
            if text is None:
                continue
            
            if not isinstance(text, str):
                continue
            
            if not text:
                continue
            
            # Ahora sí, buscar la query en el texto
            if query_lower in text.lower():
                # Extraer excerpt relevante
                excerpt = self._extract_relevant_excerpt(text, query)
                sources.append(Source(
                    file_path=str(file_path),
                    file_name=file_path.name,
                    excerpt=excerpt[:500],
                    relevance_score=0.7,
                    confidence=0.6
                ))
        
        return sources
    
    async def _cross_reference(self, source: Source, query: str) -> List[Source]:
        """Verifica información en otras fuentes"""
        confirmations = []
        
        if not self.documents_dir.exists():
            return confirmations
        
        # Extraer palabras clave del source
        source_words = set()
        if source.excerpt:
            source_words = set(source.excerpt.lower().split()[:5])
        
        for other_file in self.documents_dir.iterdir():
            if other_file.name == source.file_name:
                continue
            
            if other_file.suffix.lower() not in ['.txt', '.pdf', '.md', '.docx']:
                continue
            
            text = self._extract_text(other_file)
            
            # Verificar que text no sea None
            if text is None or not isinstance(text, str):
                continue
            
            # Buscar afirmaciones similares
            text_lower = text.lower()
            if source_words and any(word in text_lower for word in source_words):
                confirmations.append(Source(
                    file_path=str(other_file),
                    file_name=other_file.name,
                    excerpt=self._extract_relevant_excerpt(text, query)[:500],
                    relevance_score=0.5,
                    confidence=0.5
                ))
        
        return confirmations
    
    def _detect_contradictions(self, validated: List[Dict]) -> List[Dict]:
        """Detecta contradicciones entre fuentes"""
        contradictions = []
        
        # Extraer afirmaciones clave
        statements = []
        for v in validated:
            source = v.get("source")
            if source and source.excerpt:
                statements.extend(self._extract_statements(source.excerpt))
        
        # Buscar contradicciones
        for i, s1 in enumerate(statements):
            for s2 in statements[i+1:]:
                if self._are_contradictory(s1, s2):
                    contradictions.append({
                        "statement1": s1[:200],
                        "statement2": s2[:200],
                        "confidence": 0.7
                    })
        
        return contradictions
    
    def _is_valid_pdf(self, file_path: Path) -> bool:
        """Verifica si un PDF es válido antes de procesarlo"""
        try:
            import pypdf
            with open(file_path, 'rb') as f:
                # Solo intentar leer el encabezado, no todo el PDF
                header = f.read(1024)
                if b'%PDF' not in header:
                    return False
            return True
        except:
            return False

    def _generate_cited_response(self, validated: List[Dict], 
                                  contradictions: List[Dict], 
                                  query: str) -> str:
        """Genera respuesta con citas y referencias"""
        if not validated:
            return f"No se encontró información relevante para: {query}"
        
        response_parts = []
        
        for v in validated[:3]:
            source = v.get("source")
            if not source:
                continue
                
            confidence = v.get("confidence", 0.5)
            
            # Indicador de confianza
            if confidence < 0.3:
                confidence_icon = "🔴"
            elif confidence < 0.7:
                confidence_icon = "🟡"
            else:
                confidence_icon = "🟢"
            
            cross_count = len(v.get('cross_references', []))
            
            response_parts.append(f"""
{confidence_icon} **Fuente:** {source.file_name}
   📝 {source.excerpt[:300]}
   📊 Confianza: {confidence:.0%}
   🔗 Respaldado por: {cross_count} fuente(s) adicional(es)
""")
        
        if contradictions:
            response_parts.append(f"""
⚠️ **CONTRADICCIONES Detectadas:**
""")
            for c in contradictions[:2]:
                response_parts.append(f"   • '{c['statement1'][:100]}...' vs '{c['statement2'][:100]}...'")
        
        return "\n".join(response_parts)
    
    def _calculate_confidence(self, source: Source, cross_refs: List[Source]) -> float:
        """Calcula nivel de confianza de una fuente"""
        confidence = source.relevance_score if source else 0.3
        
        # Aumentar por confirmaciones cruzadas
        confidence += len(cross_refs) * 0.1
        
        # Penalizar si no hay fuentes adicionales
        if len(cross_refs) == 0:
            confidence *= 0.8
        
        return min(confidence, 1.0)
    
    def _calculate_overall_confidence(self, validated: List[Dict]) -> float:
        """Calcula confianza general de la respuesta"""
        if not validated:
            return 0.0
        
        confidences = [v.get("confidence", 0) for v in validated if v.get("confidence")]
        if not confidences:
            return 0.0
            
        return sum(confidences) / len(confidences)
    
    def _extract_text(self, file_path: Path) -> Optional[str]:
        """Extrae texto del archivo - RETORNA None si hay error"""
        try:
            if file_path.suffix.lower() == '.txt':
                return file_path.read_text(encoding='utf-8', errors='ignore')
            elif file_path.suffix.lower() == '.md':
                return file_path.read_text(encoding='utf-8', errors='ignore')
            elif file_path.suffix.lower() == '.pdf':
                # Intentar con pypdf
                try:
                    import pypdf
                    reader = pypdf.PdfReader(file_path)
                    text = ""
                    for page in reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    return text if text else None
                except ImportError:
                    return None
                except Exception:
                    return None
            elif file_path.suffix.lower() == '.docx':
                try:
                    from docx import Document
                    doc = Document(file_path)
                    return "\n".join(p.text for p in doc.paragraphs)
                except ImportError:
                    return None
                except Exception:
                    return None
            else:
                return None
        except Exception as e:
            print(f"⚠️ Error extrayendo texto de {file_path.name}: {e}")
            return None
    
    def _extract_relevant_excerpt(self, text: str, query: str, window: int = 300) -> str:
        """Extrae el fragmento más relevante"""
        if not text or not query:
            return text[:window] if text else ""
        
        query_lower = query.lower()
        text_lower = text.lower()
        
        query_pos = text_lower.find(query_lower)
        if query_pos >= 0:
            start = max(0, query_pos - window//2)
            end = min(len(text), start + window)
            excerpt = text[start:end]
            # Limpiar el excerpt
            excerpt = excerpt.replace('\n', ' ').replace('\r', ' ')
            excerpt = re.sub(r'\s+', ' ', excerpt)
            return "..." + excerpt + "..."
        
        # Si no encuentra la query exacta, buscar por palabras
        words = query_lower.split()
        for word in words[:3]:
            if len(word) > 3:
                pos = text_lower.find(word)
                if pos >= 0:
                    start = max(0, pos - window//2)
                    end = min(len(text), start + window)
                    excerpt = text[start:end]
                    excerpt = excerpt.replace('\n', ' ').replace('\r', ' ')
                    excerpt = re.sub(r'\s+', ' ', excerpt)
                    return "..." + excerpt + "..."
        
        # Fallback: primeros caracteres
        excerpt = text[:window]
        excerpt = excerpt.replace('\n', ' ').replace('\r', ' ')
        excerpt = re.sub(r'\s+', ' ', excerpt)
        return excerpt + "..." if len(text) > window else excerpt
    
    def _extract_statements(self, text: str) -> List[str]:
        """Extrae afirmaciones del texto"""
        if not text:
            return []
        
        # Dividir por oraciones
        sentences = re.split(r'[.!?;]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 30][:10]
    
    def _are_contradictory(self, s1: str, s2: str) -> bool:
        """Detecta si dos afirmaciones son contradictorias"""
        if not s1 or not s2:
            return False
        
        # Palabras que indican contradicción
        negations = ["no", "nunca", "jamás", "ningún", "ninguna"]
        opposites = ["contrario", "opuesto", "diferente", "distinto"]
        
        contradictors = negations + opposites
        
        s1_lower = s1.lower()
        s2_lower = s2.lower()
        
        # Verificar negación en una pero no en otra
        s1_has_neg = any(w in s1_lower for w in contradictors)
        s2_has_neg = any(w in s2_lower for w in contradictors)
        
        if s1_has_neg != s2_has_neg:
            # Comparar palabras clave
            words1 = set(w for w in s1_lower.split() if len(w) > 4)
            words2 = set(w for w in s2_lower.split() if len(w) > 4)
            
            overlap = len(words1 & words2)
            if overlap > 0:
                return True
        
        return False