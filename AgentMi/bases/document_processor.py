# bases/document_processor.py
"""
Procesador de documentos para RAG dinámico.
Soporta TXT, PDF, DOCX y MD.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib

class DocumentProcessor:
    """Procesa y extrae texto de diferentes formatos de documentos"""
    
    def __init__(self, docs_folder: str = "./documentos"):
        self.docs_folder = Path(docs_folder)
        self.vector_store = {}  # Simulación de almacén vectorial
        self.doc_hashes = {}
        
        # Crear carpeta si no existe
        self.docs_folder.mkdir(parents=True, exist_ok=True)
    
    def process_documents(self) -> Dict[str, Any]:
        """Procesa todos los documentos de la carpeta"""
        results = {
            "processed": 0,
            "errors": 0,
            "documents": []
        }
        
        if not self.docs_folder.exists():
            print(f"⚠️ Carpeta {self.docs_folder} no existe")
            return results
        
        for file_path in self.docs_folder.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                text = self._extract_text(file_path)
                if text and len(text) > 50:
                    doc_hash = hashlib.md5(text.encode()).hexdigest()
                    
                    # Solo procesar si ha cambiado
                    if self.doc_hashes.get(str(file_path)) != doc_hash:
                        self.doc_hashes[str(file_path)] = doc_hash
                        self._index_document(file_path.name, text)
                        results["processed"] += 1
                        results["documents"].append(file_path.name)
                        print(f"  📄 Procesado: {file_path.name}")
            except Exception as e:
                results["errors"] += 1
                print(f"  ❌ Error en {file_path.name}: {e}")
        
        return results
    
    def _extract_text(self, file_path: Path) -> Optional[str]:
        """Extrae texto según extensión del archivo"""
        ext = file_path.suffix.lower()
        
        try:
            if ext == '.txt' or ext == '.md':
                return file_path.read_text(encoding='utf-8', errors='ignore')
            
            elif ext == '.pdf':
                try:
                    import pypdf
                    reader = pypdf.PdfReader(file_path)
                    text = ""
                    for page in reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    return text
                except ImportError:
                    return f"[PDF: Instalar pypdf - Este documento contiene: {file_path.name}]"
            
            elif ext == '.docx':
                try:
                    from docx import Document
                    doc = Document(file_path)
                    return "\n".join(p.text for p in doc.paragraphs)
                except ImportError:
                    return f"[DOCX: Instalar python-docx - Documento: {file_path.name}]"
            
            else:
                return None
                
        except Exception as e:
            print(f"Error extrayendo {file_path}: {e}")
            return None
    
    def _index_document(self, filename: str, text: str):
        """Indexa el documento para búsqueda RAG"""
        # Dividir en fragmentos (chunks)
        chunks = self._chunk_text(text)
        
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename}_{i}"
            self.vector_store[doc_id] = {
                "file": filename,
                "content": chunk,
                "chunk_index": i
            }
    
    def _chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        """Divide texto en fragmentos solapados"""
        chunks = []
        # Dividir por párrafos
        paragraphs = text.split("\n\n")
        
        current_chunk = ""
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Busca documentos relevantes (simulación de búsqueda semántica)"""
        results = []
        query_words = set(query.lower().split())
        
        for doc_id, doc_data in self.vector_store.items():
            content_words = set(doc_data["content"].lower().split())
            overlap = len(query_words & content_words)
            
            if overlap > 0:
                results.append({
                    "file": doc_data["file"],
                    "content": doc_data["content"],
                    "relevance": overlap / max(len(query_words), 1),
                    "chunk": doc_data["chunk_index"]
                })
        
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results[:top_k]
    
    def get_document_list(self) -> List[str]:
        """Retorna lista de documentos procesados"""
        return list(set(doc["file"] for doc in self.vector_store.values()))

    def extract_text_from_file(self, file_path: Path) -> Optional[str]:
        """Método público para extraer texto"""
        return self._extract_text(file_path)