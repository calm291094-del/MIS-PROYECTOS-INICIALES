# bases/document_quarantine.py
"""
Sistema de cuarentena para documentos entrantes
Versión corregida y funcional
"""

import hashlib
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class QuarantineStatus(Enum):
    PENDING = "pending"
    CLEAN = "clean"
    SUSPICIOUS = "suspicious"
    MALICIOUS = "malicious"
    QUARANTINED = "quarantined"


@dataclass
class QuarantineItem:
    """Item en cuarentena"""
    file_id: str
    original_path: str
    quarantined_path: str
    status: QuarantineStatus
    reason: str
    scanned_at: datetime
    file_hash: str
    file_size: int
    mime_type: str
    analysis_report: Dict


class DocumentQuarantine:
    """
    Sistema de cuarentena para documentos
    Analiza documentos antes de procesarlos
    """
    
    def __init__(self):
        self.quarantine_dir = Path("./data/quarantine")
        self.clean_dir = Path("./data/clean_documents")
        self.quarantine_db = Path("./data/quarantine_db.json")
        
        # Crear directorios
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.clean_dir.mkdir(parents=True, exist_ok=True)
        
        # Diccionario de items en cuarentena
        self.quarantined_items: Dict[str, QuarantineItem] = {}
        
        # Cargar base de datos
        self._load_db()
    
    def _load_db(self):
        """Carga la base de datos de cuarentena desde JSON"""
        if self.quarantine_db.exists():
            try:
                with open(self.quarantine_db, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                for item_data in data.get("items", []):
                    item = QuarantineItem(
                        file_id=item_data["file_id"],
                        original_path=item_data["original_path"],
                        quarantined_path=item_data["quarantined_path"],
                        status=QuarantineStatus(item_data["status"]),
                        reason=item_data["reason"],
                        scanned_at=datetime.fromisoformat(item_data["scanned_at"]),
                        file_hash=item_data["file_hash"],
                        file_size=item_data["file_size"],
                        mime_type=item_data["mime_type"],
                        analysis_report=item_data.get("analysis_report", {})
                    )
                    self.quarantined_items[item.file_id] = item
            except Exception as e:
                print(f"⚠️ Error cargando base de datos de cuarentena: {e}")
                self.quarantined_items = {}
        else:
            self.quarantined_items = {}
    
    def _save_db(self):
        """Guarda la base de datos de cuarentena"""
        data = {
            "items": [
                {
                    "file_id": item.file_id,
                    "original_path": item.original_path,
                    "quarantined_path": item.quarantined_path,
                    "status": item.status.value,
                    "reason": item.reason,
                    "scanned_at": item.scanned_at.isoformat(),
                    "file_hash": item.file_hash,
                    "file_size": item.file_size,
                    "mime_type": item.mime_type,
                    "analysis_report": item.analysis_report
                }
                for item in self.quarantined_items.values()
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(self.quarantine_db, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Error guardando base de datos de cuarentena: {e}")
    
    def scan_document(self, file_path: Path) -> Tuple[bool, str, Dict]:
        """
        Escanea un documento en busca de amenazas
        Retorna: (es_seguro, razon, reporte_detallado)
        """
        report = {
            "timestamp": datetime.now().isoformat(),
            "filename": file_path.name,
            "size": file_path.stat().st_size if file_path.exists() else 0,
            "mime_type": self._get_mime_type(file_path),
            "hash": self._calculate_hash(file_path),
            "threats_found": [],
            "analysis_details": {}
        }
        
        # Verificar si el archivo existe
        if not file_path.exists():
            return False, "El archivo no existe", report
        
        # 1. Verificar extensión peligrosa
        dangerous_extensions = ['.exe', '.bat', '.cmd', '.ps1', '.vbs', '.js', '.jar']
        if file_path.suffix.lower() in dangerous_extensions:
            report["threats_found"].append({
                "type": "dangerous_extension",
                "severity": "high",
                "detail": f"Extensión peligrosa: {file_path.suffix}"
            })
            return False, "Tipo de archivo no permitido", report
        
        # 2. Verificar tipo MIME
        mime = report["mime_type"]
        allowed_mimes = ["text/plain", "application/pdf", 
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        "text/markdown", "text/csv", "application/json"]
        
        if mime not in allowed_mimes and mime != "application/octet-stream":
            report["threats_found"].append({
                "type": "unsupported_mime",
                "severity": "medium",
                "detail": f"Tipo MIME: {mime}"
            })
            return False, "Tipo de archivo no soportado", report
        
        # 3. Buscar código ejecutable en archivos de texto
        if file_path.suffix.lower() in ['.txt', '.md', '.py', '.js']:
            code_threats = self._scan_for_executable_code(file_path)
            if code_threats:
                report["threats_found"].extend(code_threats)
                return False, "Se detectó código ejecutable en el documento", report
        
        report["analysis_details"]["status"] = "clean"
        return True, "Documento seguro", report
    
    def _get_mime_type(self, file_path: Path) -> str:
        """Detecta tipo MIME del archivo por extensión"""
        ext = file_path.suffix.lower()
        mime_map = {
            '.txt': 'text/plain',
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.md': 'text/markdown',
            '.csv': 'text/csv',
            '.json': 'application/json',
            '.py': 'text/x-python',
            '.js': 'text/javascript',
            '.html': 'text/html',
            '.xml': 'text/xml'
        }
        return mime_map.get(ext, 'application/octet-stream')
    
    def _calculate_hash(self, file_path: Path) -> str:
        """Calcula SHA-256 del archivo"""
        if not file_path.exists():
            return ""
        
        sha256 = hashlib.sha256()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except Exception:
            return ""
    
    def _scan_for_executable_code(self, file_path: Path) -> List[Dict]:
        """Busca código ejecutable sospechoso"""
        threats = []
        
        # Patrones de código peligroso
        dangerous_patterns = [
            (r'eval\s*\(', "Uso de eval()", "high"),
            (r'exec\s*\(', "Uso de exec()", "high"),
            (r'__import__\s*\(', "Importación dinámica", "medium"),
            (r'subprocess\.', "Ejecución de subprocesos", "high"),
            (r'os\.system', "Ejecución de comandos sistema", "critical"),
            (r'requests\.(get|post)', "Peticiones HTTP externas", "medium"),
        ]
        
        try:
            text = file_path.read_text(encoding='utf-8', errors='ignore')
            
            for pattern, description, severity in dangerous_patterns:
                import re
                if re.search(pattern, text, re.IGNORECASE):
                    threats.append({
                        "type": "executable_code",
                        "severity": severity,
                        "detail": description
                    })
        except Exception:
            pass
        
        return threats
    
    def quarantine_file(self, file_path: Path, reason: str, report: Dict) -> str:
        """Mueve un archivo sospechoso a cuarentena"""
        file_hash = report.get("hash", self._calculate_hash(file_path))
        quarantined_path = self.quarantine_dir / f"{file_hash}_{file_path.name}"
        
        # Mover archivo a cuarentena
        try:
            shutil.move(str(file_path), str(quarantined_path))
        except Exception as e:
            # Si no se puede mover, copiar
            import shutil
            shutil.copy2(str(file_path), str(quarantined_path))
        
        # Registrar en base de datos
        item = QuarantineItem(
            file_id=file_hash,
            original_path=str(file_path),
            quarantined_path=str(quarantined_path),
            status=QuarantineStatus.QUARANTINED,
            reason=reason,
            scanned_at=datetime.now(),
            file_hash=file_hash,
            file_size=report.get("size", 0),
            mime_type=report.get("mime_type", "unknown"),
            analysis_report=report
        )
        
        self.quarantined_items[file_hash] = item
        self._save_db()
        
        return file_hash
    
    def approve_quarantined(self, file_id: str) -> bool:
        """Aprueba un archivo en cuarentena (mover a clean)"""
        if file_id in self.quarantined_items:
            item = self.quarantined_items[file_id]
            source = Path(item.quarantined_path)
            dest = self.clean_dir / Path(item.original_path).name
            
            if source.exists():
                try:
                    shutil.move(str(source), str(dest))
                    item.status = QuarantineStatus.CLEAN
                    self._save_db()
                    return True
                except Exception as e:
                    print(f"Error moviendo archivo: {e}")
        return False
    
    def get_quarantine_report(self) -> str:
        """Genera reporte de cuarentena"""
        if not self.quarantined_items:
            return "✅ No hay documentos en cuarentena"
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📋 REPORTE DE CUARENTENA                      ║
╠══════════════════════════════════════════════════════════════════╣
║ Total documentos en cuarentena: {len(self.quarantined_items)}                              ║
╠══════════════════════════════════════════════════════════════════╣
"""
        for file_id, item in list(self.quarantined_items.items())[:10]:
            report += f"""
║ 📄 {Path(item.original_path).name[:50]:<50} ║
║    Razón: {item.reason[:50]:<50} ║
║    Estado: {item.status.value:<46} ║
"""
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report