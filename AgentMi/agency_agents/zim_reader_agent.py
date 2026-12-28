# AgentTrabajadores/zim_reader_agent.py
"""
Agente Especializado en Archivos ZIM (Wikipedia Offline)
- Detecta automáticamente nuevos archivos .zim
- Indexa y busca contenido offline
- Proporciona respuestas basadas en conocimiento enciclopédico
"""

import os
import re
import json
import threading
import time
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field

from agency_agents.base_agent import BaseAgent

# Intentar importar librería ZIM
try:
    import libzim
    from libzim.reader import Archive
    ZIM_AVAILABLE = True
    print("✅ Librería libzim disponible")
except ImportError:
    try:
        import zimscraperlib
        ZIM_AVAILABLE = False
        print("⚠️ Usando zimscraperlib (funcionalidad limitada)")
    except ImportError:
        ZIM_AVAILABLE = False
        print("⚠️ Librería ZIM no disponible - funcionalidad limitada")


@dataclass
class ZimIndex:
    """Índice de un archivo ZIM"""
    file_path: str
    file_name: str
    file_hash: str
    file_size: int
    title: str
    article_count: int
    indexed_at: datetime
    last_accessed: datetime
    access_count: int = 0


class ZimReaderAgent(BaseAgent):
    """
    Agente especializado en leer y gestionar archivos ZIM
    Similar al HyperactiveLearner pero específico para ZIM
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["curioso", "bibliotecario", "enciclopédico", "preciso", "rápido"],
            "gustos": ["leer artículos", "buscar información", "compartir conocimiento"],
            "frustraciones": ["archivos corruptos", "búsquedas lentas"],
            "frase_celebre": "El conocimiento offline es poder ilimitado",
            "especialidad": "Bases de conocimiento ZIM (Wikipedia offline)"
        }
        super().__init__(name="ZIMReader", role="Gestor de Archivos ZIM", personality=personality)
        
        self.keywords = [
            "wikipedia", "wikiversity", "wikinews", "devdocs", "zim", "enciclopedia",
            "buscar en wikipedia", "artículo", "enciclopédico"
        ]
        
        # Rutas
        self.zim_dir = Path("./web/static/zim")
        self.index_dir = Path("./data/zim_index")
        self.cache_dir = Path("./data/zim_cache")
        
        # Crear directorios
        self.zim_dir.mkdir(parents=True, exist_ok=True)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Archivos de estado
        self.index_file = self.index_dir / "zim_index.json"
        self.cache_file = self.cache_dir / "query_cache.json"
        
        # Índices de archivos ZIM
        self.zim_files: Dict[str, ZimIndex] = {}
        self.zim_archives: Dict[str, Any] = {}  # Objetos Archive de libzim
        
        # Caché de búsqueda
        self.search_cache: Dict[str, Tuple[str, datetime]] = {}
        
        # Estado del agente
        self.running = False
        self.scanner_thread = None
        self.interval_seconds = 60  # Escanear cada minuto
        
        # Cargar índices guardados
        self._load_index()
        
        # Iniciar escaneo automático
        self.start_scanner()
        
        print(f"📚 ZIMReaderAgent inicializado")
        print(f"   📁 Directorio ZIM: {self.zim_dir}")
        print(f"   📊 Archivos indexados: {len(self.zim_files)}")
    
    # ============ ESCÁNER AUTOMÁTICO ============
    
    def start_scanner(self):
        """Inicia el escaneo automático de archivos ZIM"""
        if self.running:
            return
        
        self.running = True
        
        def scanner_loop():
            while self.running:
                try:
                    self._scan_zim_directory()
                    self._cleanup_cache()
                except Exception as e:
                    print(f"⚠️ Error en escáner ZIM: {e}")
                time.sleep(self.interval_seconds)
        
        self.scanner_thread = threading.Thread(target=scanner_loop, daemon=True)
        self.scanner_thread.start()
        print("🔄 Escáner de archivos ZIM iniciado")
    
    def stop_scanner(self):
        """Detiene el escáner automático"""
        self.running = False
        if self.scanner_thread:
            self.scanner_thread.join(timeout=5)
    
    def _scan_zim_directory(self):
        """
        Escanea el directorio en busca de archivos .zim
        Similar al HyperactiveLearner pero específico
        """
        for file_path in self.zim_dir.iterdir():
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() != '.zim':
                continue
            
            try:
                # Calcular hash del archivo
                file_hash = self._calculate_hash(file_path)
                file_size = file_path.stat().st_size
                
                # Verificar si es nuevo o modificado
                if str(file_path) in self.zim_files:
                    existing = self.zim_files[str(file_path)]
                    if existing.file_hash != file_hash:
                        # Archivo modificado - reindexar
                        print(f"🔄 ZIM actualizado: {file_path.name}")
                        self._index_zim_file(file_path, file_hash, file_size)
                else:
                    # Nuevo archivo - indexar
                    print(f"📄 Nuevo archivo ZIM detectado: {file_path.name} ({file_size // 1024 // 1024} MB)")
                    self._index_zim_file(file_path, file_hash, file_size)
                    
            except Exception as e:
                print(f"⚠️ Error procesando {file_path.name}: {e}")
    
    def _calculate_hash(self, file_path: Path) -> str:
        """Calcula hash MD5 del archivo"""
        md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                md5.update(chunk)
        return md5.hexdigest()
    
    # ============ INDEXACIÓN DE ARCHIVOS ZIM ============
    
    def _index_zim_file(self, file_path: Path, file_hash: str, file_size: int):
        """
        Indexa un archivo ZIM extrayendo metadatos
        """
        title = file_path.stem.replace("_", " ").title()
        article_count = 0
        
        # Intentar obtener información del archivo ZIM
        if ZIM_AVAILABLE:
            try:
                archive = Archive(file_path)
                # Obtener información básica
                article_count = archive.entry_count
                # Obtener título del archivo
                if hasattr(archive, 'filename'):
                    title = archive.filename
                elif hasattr(archive, 'main_entry'):
                    try:
                        title = archive.main_entry.title
                    except:
                        pass
            except Exception as e:
                print(f"⚠️ Error leyendo metadatos de {file_path.name}: {e}")
        
        # Crear o actualizar índice
        zim_index = ZimIndex(
            file_path=str(file_path),
            file_name=file_path.name,
            file_hash=file_hash,
            file_size=file_size,
            title=title,
            article_count=article_count,
            indexed_at=datetime.now(),
            last_accessed=datetime.now()
        )
        
        self.zim_files[str(file_path)] = zim_index
        self._save_index()
        
        # Notificar a otros agentes
        self._notify_agents(zim_index)
    
    def _save_index(self):
        """Guarda el índice en disco"""
        data = {
            "zim_files": {
                path: {
                    "file_name": idx.file_name,
                    "file_hash": idx.file_hash,
                    "file_size": idx.file_size,
                    "title": idx.title,
                    "article_count": idx.article_count,
                    "indexed_at": idx.indexed_at.isoformat(),
                    "last_accessed": idx.last_accessed.isoformat(),
                    "access_count": idx.access_count
                }
                for path, idx in self.zim_files.items()
            },
            "last_update": datetime.now().isoformat()
        }
        
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _load_index(self):
        """Carga el índice desde disco"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for file_path, idx_data in data.get("zim_files", {}).items():
                    self.zim_files[file_path] = ZimIndex(
                        file_path=file_path,
                        file_name=idx_data["file_name"],
                        file_hash=idx_data["file_hash"],
                        file_size=idx_data["file_size"],
                        title=idx_data["title"],
                        article_count=idx_data["article_count"],
                        indexed_at=datetime.fromisoformat(idx_data["indexed_at"]),
                        last_accessed=datetime.fromisoformat(idx_data["last_accessed"]),
                        access_count=idx_data["access_count"]
                    )
            except Exception as e:
                print(f"⚠️ Error cargando índice: {e}")
    
    def _notify_agents(self, zim_index: ZimIndex):
        """Notifica a otros agentes sobre el nuevo conocimiento"""
        # Guardar notificación en memoria colaborativa
        if hasattr(self, 'ceo') and self.ceo:
            fact = f"📚 Nuevo archivo ZIM disponible: {zim_index.file_name}. Contiene {zim_index.article_count} artículos sobre {zim_index.title}."
            if hasattr(self.ceo, 'collab_memory'):
                self.ceo.collab_memory.add_fact(fact, self.name, category="documento")
    
    # ============ BÚSQUEDA EN ARCHIVOS ZIM ============
    
    async def search(self, query: str, zim_file: str = None, limit: int = 5) -> List[Dict]:
        """
        Busca en archivos ZIM
        """
        results = []
        
        # Verificar caché
        cache_key = f"{query}_{zim_file}_{limit}"
        if cache_key in self.search_cache:
            cached_result, cached_time = self.search_cache[cache_key]
            if (datetime.now() - cached_time).seconds < 3600:  # Caché de 1 hora
                return json.loads(cached_result)
        
        # Determinar qué archivos buscar
        files_to_search = []
        if zim_file:
            # Buscar en archivo específico
            for path, idx in self.zim_files.items():
                if zim_file in idx.file_name or zim_file in idx.title.lower():
                    files_to_search.append(path)
        else:
            # Buscar en todos
            files_to_search = list(self.zim_files.keys())
        
        # Realizar búsqueda en cada archivo
        for file_path in files_to_search:
            if not ZIM_AVAILABLE:
                # Simulación sin libzim
                results.append({
                    "source": self.zim_files[file_path].file_name,
                    "title": self.zim_files[file_path].title,
                    "content": f"Contenido de ejemplo para '{query}' en {self.zim_files[file_path].file_name}",
                    "relevance": 0.5,
                    "is_real": False
                })
                continue
            
            try:
                archive = Archive(file_path)
                # Buscar artículos que coincidan con la consulta
                for i, entry in enumerate(archive.iter_entries()):
                    if i > 100:  # Limitar búsqueda
                        break
                    
                    title = getattr(entry, 'title', '')
                    content = self._get_entry_content(entry)
                    
                    if title and (query.lower() in title.lower() or 
                                  query.lower() in content.lower()[:500]):
                        relevance = self._calculate_relevance(query, title, content)
                        
                        results.append({
                            "source": self.zim_files[file_path].file_name,
                            "title": title[:100],
                            "content": content[:500] + "..." if len(content) > 500 else content,
                            "relevance": relevance,
                            "is_real": True
                        })
                        
                        # Actualizar estadísticas
                        self.zim_files[file_path].last_accessed = datetime.now()
                        self.zim_files[file_path].access_count += 1
                        
                        if len(results) >= limit:
                            break
            except Exception as e:
                print(f"⚠️ Error buscando en {file_path}: {e}")
        
        # Ordenar por relevancia
        results.sort(key=lambda x: x["relevance"], reverse=True)
        
        # Guardar en caché
        self.search_cache[cache_key] = (json.dumps(results), datetime.now())
        self._save_cache()
        
        # Actualizar índice
        self._save_index()
        
        return results[:limit]
    
    def _get_entry_content(self, entry) -> str:
        """Extrae contenido de una entrada ZIM"""
        try:
            # Intentar obtener como texto
            if hasattr(entry, 'content_type') and 'text/html' in entry.content_type:
                # Si es HTML, extraer texto plano
                import re
                html = entry.content
                text = re.sub(r'<[^>]+>', ' ', html)
                text = re.sub(r'\s+', ' ', text).strip()
                return text[:1000]
            elif hasattr(entry, 'content'):
                return entry.content[:1000]
        except:
            pass
        return ""
    
    def _calculate_relevance(self, query: str, title: str, content: str) -> float:
        """Calcula relevancia de un resultado"""
        query_words = set(query.lower().split())
        title_words = set(title.lower().split())
        content_words = set(content.lower().split()[:200])
        
        title_match = len(query_words & title_words) / max(len(query_words), 1)
        content_match = len(query_words & content_words) / max(len(query_words), 1)
        
        return title_match * 0.6 + content_match * 0.4
    
    def _cleanup_cache(self):
        """Limpia caché vieja"""
        now = datetime.now()
        to_remove = []
        
        for key, (_, cached_time) in self.search_cache.items():
            if (now - cached_time).seconds > 86400:  # 24 horas
                to_remove.append(key)
        
        for key in to_remove:
            del self.search_cache[key]
        
        if to_remove:
            self._save_cache()
    
    def _save_cache(self):
        """Guarda caché en disco"""
        cache_data = {
            key: (value, timestamp.isoformat())
            for key, (value, timestamp) in self.search_cache.items()
        }
        
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
    
    def _load_cache(self):
        """Carga caché desde disco"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for key, (value, timestamp_str) in data.items():
                    self.search_cache[key] = (value, datetime.fromisoformat(timestamp_str))
            except Exception as e:
                print(f"⚠️ Error cargando caché: {e}")
    
    # ============ REPORTES Y ESTADÍSTICAS ============
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del gestor ZIM"""
        total_size = sum(idx.file_size for idx in self.zim_files.values())
        total_articles = sum(idx.article_count for idx in self.zim_files.values())
        
        return {
            "total_zim_files": len(self.zim_files),
            "total_size_mb": total_size // 1024 // 1024,
            "total_articles": total_articles,
            "files": [
                {
                    "name": idx.file_name,
                    "size_mb": idx.file_size // 1024 // 1024,
                    "articles": idx.article_count,
                    "accesses": idx.access_count
                }
                for idx in self.zim_files.values()
            ],
            "zim_available": ZIM_AVAILABLE,
            "cache_size": len(self.search_cache)
        }
    
    def get_report(self) -> str:
        """Genera reporte formateado"""
        stats = self.get_stats()
        
        if not stats["total_zim_files"]:
            return """
╔══════════════════════════════════════════════════════════════════╗
║                    📚 REPORTE DE ARCHIVOS ZIM                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║   ⚠️ No se encontraron archivos .zim en la carpeta:              ║
║      web/static/zim/                                             ║
║                                                                  ║
║   💡 Para usar esta funcionalidad, descarga archivos .zim desde: ║
║      https://wiki.kiwix.org/wiki/Content_in_all_languages        ║
║                                                                  ║
║   📥 Coloca los archivos .zim en la carpeta y el sistema los     ║
║      detectará automáticamente.                                  ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📚 REPORTE DE ARCHIVOS ZIM                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║ 📊 ESTADÍSTICAS GENERALES                                        ║
║                                                                  ║
║   📁 Archivos ZIM: {stats['total_zim_files']}                                             ║
║   💾 Tamaño total: {stats['total_size_mb']} MB                                         ║
║   📄 Artículos indexados: {stats['total_articles']}                                        ║
║   💾 Caché activa: {stats['cache_size']} consultas                                      ║
║   🔌 Librería ZIM: {'✅ Disponible' if stats['zim_available'] else '❌ No disponible'}                              ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║ 📄 ARCHIVOS INDEXADOS                                            ║
╠══════════════════════════════════════════════════════════════════╣
"""
        
        for file_info in stats["files"]:
            report += f"""
║   • {file_info['name'][:50]:<50} ║
║     Tamaño: {file_info['size_mb']} MB | Artículos: {file_info['articles']} | Accesos: {file_info['accesses']}      ║
"""
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report
    
    # ============ PROCESAMIENTO DE TAREAS ============
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa comandos relacionados con ZIM"""
        task_lower = task.lower()
        
        # Buscar en Wikipedia/Wikiversity
        if "buscar en wikipedia" in task_lower or "buscar en wikiversity" in task_lower:
            # Extraer consulta
            query = task_lower.replace("buscar en wikipedia", "").replace("buscar en wikiversity", "").strip()
            if len(query) < 3:
                return "🔍 ¿Qué quieres buscar? Ejemplo: 'buscar en wikipedia Inteligencia Artificial'"
            
            results = await self.search(query, limit=3)
            
            if results:
                response = f"📚 **Resultados de búsqueda en ZIM:**\n\n"
                for i, result in enumerate(results[:3], 1):
                    response += f"{i}. **{result['title']}**\n"
                    response += f"   📁 Fuente: {result['source']}\n"
                    response += f"   📝 {result['content'][:200]}...\n\n"
                return response
            return f"🔍 No encontré resultados para '{query}' en los archivos ZIM disponibles."
        
        # Buscar en archivo específico
        elif "buscar en" in task_lower and ".zim" in task_lower:
            # Extraer archivo y consulta
            import re
            match = re.search(r'buscar en (\S+\.zim) (.+)', task_lower)
            if match:
                zim_file = match.group(1)
                query = match.group(2)
                results = await self.search(query, zim_file=zim_file, limit=3)
                
                if results:
                    response = f"📚 **Resultados en {zim_file}:**\n\n"
                    for i, result in enumerate(results[:3], 1):
                        response += f"{i}. **{result['title']}**\n"
                        response += f"   📝 {result['content'][:200]}...\n\n"
                    return response
                return f"🔍 No encontré '{query}' en {zim_file}"
        
        # Listar archivos disponibles
        elif "archivos zim" in task_lower or "listar zim" in task_lower:
            if not self.zim_files:
                return "📁 No hay archivos .zim en la carpeta 'web/static/zim/'"
            
            response = "📁 **Archivos ZIM disponibles:**\n\n"
            for idx in self.zim_files.values():
                response += f"• **{idx.file_name}**\n"
                response += f"  📄 {idx.article_count} artículos | 📦 {idx.file_size // 1024 // 1024} MB\n\n"
            return response
        
        # Reporte
        elif "reporte zim" in task_lower or "estado zim" in task_lower:
            return self.get_report()
        
        # Ayuda
        else:
            return f"""📚 **Agente ZIM Reader - Wikipedia Offline**

Soy un agente especializado en leer archivos ZIM (Wikipedia, Wikiversity, Wikinews offline).

**Archivos soportados:** {', '.join([f.name for f in self.zim_files.values()]) if self.zim_files else 'Ninguno aún'}

**Comandos disponibles:**

🔍 **Búsqueda general:**
- `buscar en wikipedia [consulta]` - Busca en todos los archivos
- `buscar en wikiversity [consulta]` - Busca en Wikiversity

📁 **Búsqueda específica:**
- `buscar en [archivo.zim] [consulta]` - Busca en un archivo concreto

📊 **Gestión:**
- `archivos zim` - Lista todos los archivos disponibles
- `reporte zim` - Muestra estadísticas detalladas

💡 **Ejemplos:**
- `buscar en wikipedia Inteligencia Artificial`
- `buscar en wikiencia_es_all_nopic.zim café`
- `archivos zim`

**Estado actual:** {'✅ Activo' if self.zim_files else '⚠️ Sin archivos ZIM'}

¿En qué puedo ayudarte a buscar?
"""