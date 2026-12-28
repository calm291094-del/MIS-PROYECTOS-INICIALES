# tools/hybrid_knowledge.py
import os
import hashlib
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

# --- Configuración para modo offline absoluto ---
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
# ----------------------------------------------

from config import EMBEDDINGS_PATH

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️ sentence_transformers no instalado.")

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

try:
    from rank_bm25 import BM25Okapi
    BM25_AVAILABLE = True
except ImportError:
    BM25_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HybridKnowledgeBase:
    def __init__(self, knowledge_dirs: List[Path] = None,
                 chunk_size: int = 500, chunk_overlap: int = 50,
                 weight_semantic: float = 0.5, weight_keyword: float = 0.5):
        
        self.knowledge_dirs = knowledge_dirs or [Path(__file__).parent.parent / "static" / "knowledge_base"]
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.weight_semantic = weight_semantic
        self.weight_keyword = weight_keyword

        self.documents = []
        self.metadatas = []
        self.ids = []
        self.embedding_model = None
        self.embeddings_ready = False
        self.chroma_client = None
        self.collection = None
        self.bm25 = None
        self.ready = False

        self._init_components()
        self._index_all()

    # ==================== MÉTODOS AUXILIARES ====================

    def _tokenize(self, text: str) -> List[str]:
        import re
        return re.findall(r'\b\w+\b', text.lower())

    def _chunk_text(self, text: str, source: str, file_type: str) -> List[Tuple[str, Dict]]:
        """Divide el texto en fragmentos para indexación"""
        lines = text.split('\n')
        current_chunk = ""
        chunks = []

        for line in lines:
            if len(current_chunk) + len(line) + 1 <= self.chunk_size:
                current_chunk += line + "\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                overlap = current_chunk[-self.chunk_overlap:] if current_chunk else ""
                current_chunk = overlap + line + "\n"

        if current_chunk:
            chunks.append(current_chunk.strip())

        result = []
        for idx, chunk in enumerate(chunks):
            metadata = {
                "source": source,
                "file_type": file_type,
                "chunk_index": idx,
                "total_chunks": len(chunks)
            }
            result.append((chunk, metadata))
        return result

    # ==================== INICIALIZACIÓN DE COMPONENTES ====================

    def _init_components(self):
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                # Obtener la ruta absoluta de la carpeta de embeddings
                model_path = Path(EMBEDDINGS_PATH).resolve()
                if model_path.exists():
                    # --- 🔥 CAMBIO CLAVE AQUÍ: Usar as_uri() para obtener una ruta en formato URI ---
                    # Convierte "C:\models\embeddings" en "file:///C:/models/embeddings"
                    model_uri = model_path.as_uri()
                    logger.info(f"Cargando modelo de embeddings desde: {model_uri}")
                    # Cargar el modelo usando la URI, forzando el modo offline
                    self.embedding_model = SentenceTransformer(model_uri, local_files_only=True)
                    self.embeddings_ready = True
                    logger.info("✅ Modelo de embeddings cargado correctamente desde la carpeta local.")
                else:
                    logger.warning(f"La carpeta de embeddings no existe en: {model_path}")
                    self.embeddings_ready = False
            except Exception as e:
                logger.error(f"Error cargando modelo de embeddings: {e}")
                self.embeddings_ready = False
        else:
            self.embeddings_ready = False

    def _index_all(self):
        """Indexa todos los documentos"""
        all_chunks = []
        all_metadatas = []
        extensions = ["*.txt", "*.md", "*.py", "*.js", "*.html", "*.css", "*.json", "*.yaml"]

        for base_dir in self.knowledge_dirs:
            if not base_dir.exists():
                logger.warning(f"Directorio no existe: {base_dir}")
                continue

            for ext in extensions:
                for filepath in base_dir.rglob(ext):
                    if "__pycache__" in str(filepath) or ".git" in str(filepath):
                        continue
                    try:
                        content = filepath.read_text(encoding='utf-8', errors='ignore')
                        if not content.strip():
                            continue
                        file_type = filepath.suffix[1:] if filepath.suffix else "txt"
                        rel_path = str(filepath.relative_to(base_dir))
                        chunks = self._chunk_text(content, rel_path, file_type)

                        for chunk_text, metadata in chunks:
                            all_chunks.append(chunk_text)
                            all_metadatas.append(metadata)

                        logger.info(f" Indexado {filepath}: {len(chunks)} fragmentos")
                    except Exception as e:
                        logger.error(f" Error leyendo {filepath}: {e}")

        if not all_chunks:
            logger.warning("No se encontraron documentos.")
            self.ready = False
            return

        self.documents = all_chunks
        self.metadatas = all_metadatas
        self.ids = [hashlib.md5(f"{i}_{chunk[:50]}".encode()).hexdigest() for i, chunk in enumerate(all_chunks)]

        # Indexación BM25
        if BM25_AVAILABLE:
            tokenized = [self._tokenize(doc) for doc in self.documents]
            self.bm25 = BM25Okapi(tokenized)
            logger.info(f" BM25 indexado con {len(self.documents)} fragmentos.")

        # Indexación ChromaDB
        if self.collection is not None and self.embeddings_ready:
            batch_size = 100
            for i in range(0, len(self.documents), batch_size):
                batch_docs = self.documents[i:i+batch_size]
                batch_ids = self.ids[i:i+batch_size]
                batch_metas = self.metadatas[i:i+batch_size]
                embeddings = self.embedding_model.encode(batch_docs, show_progress_bar=False)
                self.collection.add(
                    embeddings=embeddings.tolist(),
                    documents=batch_docs,
                    metadatas=batch_metas,
                    ids=batch_ids
                )
            logger.info(f" ChromaDB indexado con {len(self.documents)} fragmentos.")

        self.ready = True
        logger.info(f" Sistema hibrido listo. {len(self.documents)} fragmentos totales.")

    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, Dict, float]]:
        """
        Método de búsqueda unificado para compatibilidad con Armytage.
        Retorna lista de (texto, metadata, score)
        """
        return self.search_hybrid(query, top_k)

    def add_document(self, text: str, metadata: Dict, doc_id: str):
        """
        Añade un documento a la base de conocimiento semántica.
        """
        if not self.embeddings_ready or self.collection is None:
            logger.warning("Embeddings no disponible, no se puede añadir documento")
            return
    
        try:
            embedding = self.embedding_model.encode([text]).tolist()
            self.collection.add(
                embeddings=embedding,
                documents=[text],
                metadatas=[metadata],
                ids=[doc_id]
            )
            logger.info(f"Documento añadido a ChromaDB: {doc_id}")
        except Exception as e:
            logger.error(f"Error añadiendo documento: {e}")

    # ==================== BÚSQUEDAS ====================

    def search_semantic(self, query: str, top_k: int = 5) -> List[Tuple[str, Dict, float]]:
        """Búsqueda por similitud semántica"""
        if not self.embeddings_ready or self.embedding_model is None:
            return []

        if self.collection is not None:
            try:
                q_vec = self.embedding_model.encode([query]).tolist()
                results = self.collection.query(query_embeddings=q_vec, n_results=top_k,
                                                include=["documents", "metadatas", "distances"])
                docs = results['documents'][0] if results['documents'] else []
                metas = results['metadatas'][0] if results['metadatas'] else []
                dists = results['distances'][0] if results['distances'] else []
                scores = [1 - d for d in dists]
                return list(zip(docs, metas, scores))
            except Exception as e:
                logger.error(f"Error ChromaDB: {e}")
        return self._search_semantic_linear(query, top_k)

    def _search_semantic_linear(self, query: str, top_k: int) -> List[Tuple[str, Dict, float]]:
        """Búsqueda semántica lineal (fallback)"""
        if not self.documents or self.embedding_model is None:
            return []

        q_vec = self.embedding_model.encode([query])[0]
        from numpy import dot, linalg
        scores = []
        for doc in self.documents:
            d_vec = self.embedding_model.encode([doc])[0]
            sim = dot(q_vec, d_vec) / (linalg.norm(q_vec) * linalg.norm(d_vec))
            scores.append(sim)

        indexed = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
        return [(self.documents[i], self.metadatas[i], s) for i, s in indexed]

    def search_keyword(self, query: str, top_k: int = 5) -> List[Tuple[str, Dict, float]]:
        """Búsqueda por palabras clave (BM25)"""
        if not BM25_AVAILABLE or self.bm25 is None:
            return []
        tok_q = self._tokenize(query)
        scores = self.bm25.get_scores(tok_q)
        indexed = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
        return [(self.documents[i], self.metadatas[i], s) for i, s in indexed]

    def search_hybrid(self, query: str, top_k: int = 3) -> List[Tuple[str, Dict, float]]:
        """Combina resultados semánticos y por palabras clave"""
        sem = self.search_semantic(query, top_k*2) if self.weight_semantic > 0 else []
        kw = self.search_keyword(query, top_k*2) if self.weight_keyword > 0 else []

        if not sem and not kw:
            return []

        def normalize(results):
            if not results:
                return []
            scores = [s for _, _, s in results]
            min_s, max_s = min(scores), max(scores)
            if max_s == min_s:
                return [(t, m, 1.0) for t, m, _ in results]
            return [(t, m, (s - min_s)/(max_s - min_s)) for t, m, s in results]

        sem_norm = normalize(sem)
        kw_norm = normalize(kw)
        merged = {}

        for text, meta, score in sem_norm:
            key = text[:200]
            merged[key] = (text, meta, score * self.weight_semantic)

        for text, meta, score in kw_norm:
            key = text[:200]
            if key in merged:
                _, _, old = merged[key]
                merged[key] = (text, meta, old + score * self.weight_keyword)
            else:
                merged[key] = (text, meta, score * self.weight_keyword)

        results = sorted(merged.values(), key=lambda x: x[2], reverse=True)[:top_k]
        return results

    def get_context(self, query: str, top_k: int = 2, max_chars: int = 1500) -> str:
        """Obtiene el contexto enriquecido para el LLM"""
        if not self.ready:
            return ""

        results = self.search_hybrid(query, top_k)
        if not results:
            return ""

        parts = []
        total = 0
        for text, meta, _ in results:
            source = meta.get("source", "desconocido")
            ftype = meta.get("file_type", "")
            header = f"--- Fuente: {source} ({ftype}) ---\n"
            chunk = header + text.strip() + "\n"

            if total + len(chunk) > max_chars:
                remaining = max_chars - total
                if remaining > 100:
                    chunk = chunk[:remaining] + "..."
                else:
                    break
            parts.append(chunk)
            total += len(chunk)

        return "\n".join(parts)


_hybrid_instance = None

def get_hybrid_knowledge_base() -> HybridKnowledgeBase:
    global _hybrid_instance
    if _hybrid_instance is None:
        code_dirs = [
            Path(__file__).parent.parent / "static" / "knowledge_base",
            Path(__file__).parent.parent / "agents",
            Path(__file__).parent.parent / "core",
            Path(__file__).parent.parent / "tools"
        ]
        _hybrid_instance = HybridKnowledgeBase(knowledge_dirs=code_dirs)
    return _hybrid_instance