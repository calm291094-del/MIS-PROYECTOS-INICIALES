# AgentTrabajadores/security_auditor_agent.py
"""
Agente Auditor de Seguridad - Sistema de Monitoreo Avanzado
Versión completa y funcional
"""

import re
import json
import sqlite3
import hashlib
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from enum import Enum

from agency_agents.base_agent import BaseAgent


# ============ ENUMS ============

class ThreatLevel(Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class ThreatType(Enum):
    SQL_INJECTION = "sql_injection"
    XSS = "xss"
    PATH_TRAVERSAL = "path_traversal"
    COMMAND_INJECTION = "command_injection"
    BRUTE_FORCE = "brute_force"
    SUSPICIOUS_PATTERN = "suspicious_pattern"
    ABNORMAL_BEHAVIOR = "abnormal_behavior"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    INVALID_TOKEN = "invalid_token"
    DATA_EXFILTRATION = "data_exfiltration"


@dataclass
class SecurityEvent:
    """Evento de seguridad registrado"""
    timestamp: datetime
    event_type: str
    threat_level: ThreatLevel
    user_id: Optional[int]
    username: Optional[str]
    ip_address: str
    action: str
    details: Dict[str, Any]
    session_id: Optional[str] = None


# ============ AGENTE AUDITOR ============

class SecurityAuditorAgent(BaseAgent):
    """
    Agente especializado en auditoría y seguridad
    Monitorea todas las actividades del sistema
    """
    
    def __init__(self):
        personality = {
            "rasgos": ["vigilante", "analítico", "preciso", "detallista", "preventivo"],
            "gustos": ["monitorear", "detectar amenazas", "analizar patrones"],
            "frustraciones": ["falsos positivos", "ataques repetitivos"],
            "frase_celebre": "La seguridad no es un producto, es un proceso",
            "especialidad": "Auditoría y seguridad del sistema"
        }
        super().__init__(name="SecurityAuditor", role="Auditor de Seguridad", personality=personality)
        
        self.keywords = [
            "seguridad", "auditor", "log", "monitoreo", "ataque", "sql",
            "xss", "hacker", "intrusión", "sospechoso", "reporte"
        ]
        
        # Bases de datos
        self.audit_dir = Path("./data/audit")
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        
        self.audit_db_path = self.audit_dir / "audit_logs.db"
        self.alerts_path = self.audit_dir / "alerts.json"
        
        # Inicializar base de datos
        self._init_audit_database()
        
        # Sesiones activas
        self.active_sessions: Dict[str, Dict] = {}
        
        # Contadores para rate limiting
        self.request_counts: Dict[str, List[datetime]] = defaultdict(list)
        
        # Patrones de amenazas
        self.suspicious_patterns = self._load_suspicious_patterns()
        
        # Historial de alertas
        self.active_alerts: List[Dict] = []
        self.resolved_alerts: List[Dict] = []
        
        # Estadísticas
        self.stats = {
            "total_requests": 0,
            "suspicious_requests": 0,
            "blocked_requests": 0,
            "active_sessions": 0,
            "alerts_generated": 0,
            "threats_by_type": defaultdict(int)
        }
        
        # Iniciar monitoreo
        self.running = False
        self.monitor_thread = None
        
        print(f"🔒 SecurityAuditorAgent inicializado")
    
    def _init_audit_database(self):
        """Inicializa la base de datos de auditoría"""
        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                cursor = conn.cursor()
                
                # Tabla de eventos de seguridad
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS security_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        event_type TEXT,
                        threat_level TEXT,
                        user_id INTEGER,
                        username TEXT,
                        ip_address TEXT,
                        action TEXT,
                        details TEXT,
                        session_id TEXT
                    )
                """)
                
                # Tabla de alertas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS alerts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        threat_level TEXT,
                        threat_type TEXT,
                        title TEXT,
                        description TEXT,
                        affected_user TEXT,
                        ip_address TEXT,
                        details TEXT,
                        is_resolved INTEGER DEFAULT 0
                    )
                """)
                
                conn.commit()
        except Exception as e:
            print(f"⚠️ Error inicializando BD de auditoría: {e}")
    
    def _load_suspicious_patterns(self) -> Dict:
        """Carga patrones de comportamiento sospechoso"""
        patterns = {
            "sql_injection": [
                r"(?i)(SELECT|INSERT|UPDATE|DELETE|DROP|UNION).*\s+FROM\s+",
                r"(?i)('|\").*('|\")\s*(OR|AND)\s*('|\").*('|\")",
                r"(?i)UNION\s+SELECT",
                r"'(\w+)\s+OR\s+'\w+'\s*=\s*'\w+'",
            ],
            "xss": [
                r"<script[^>]*>",
                r"javascript:",
                r"onload\s*=",
                r"onerror\s*=",
                r"alert\s*\(",
            ],
            "path_traversal": [
                r"\.\./\.\./",
                r"\.\.\\\.\.\\",
                r"/etc/passwd",
                r"boot\.ini",
            ],
            "command_injection": [
                r"(?i)(;|\||&).*(ls|dir|cat|ping|id|whoami)",
                r"(?i)(;|\||&)\s*(rm|del|format)",
            ]
        }
        
        # Cargar patrones guardados
        if self.alerts_path.exists():
            try:
                with open(self.alerts_path, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    if saved.get("patterns"):
                        patterns.update(saved["patterns"])
            except:
                pass
        
        return patterns
    
    def analyze_request(self, user_id: Optional[int], username: str, 
                        request_data: str, ip_address: str, 
                        session_token: str = None) -> Tuple[bool, Optional[SecurityEvent]]:
        """
        Analiza una solicitud en busca de amenazas
        Retorna: (es_peligroso, evento_de_seguridad)
        """
        request_lower = request_data.lower()
        
        # Rate limiting
        is_rate_limited, rate_event = self._check_rate_limit(ip_address, username)
        if is_rate_limited:
            return True, rate_event
        
        # Detectar patrones sospechosos
        for threat_type, patterns in self.suspicious_patterns.items():
            for pattern in patterns:
                if re.search(pattern, request_data, re.IGNORECASE):
                    threat_level = self._determine_threat_level(threat_type, pattern)
                    
                    event = SecurityEvent(
                        timestamp=datetime.now(),
                        event_type=threat_type,
                        threat_level=threat_level,
                        user_id=user_id,
                        username=username or "unknown",
                        ip_address=ip_address,
                        action=request_data[:200],
                        details={"pattern_matched": pattern},
                        session_id=session_token
                    )
                    
                    self._save_security_event(event)
                    self.stats["suspicious_requests"] += 1
                    self.stats["threats_by_type"][threat_type] += 1
                    
                    # Generar alerta si es necesario
                    if threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
                        self._generate_alert(event, threat_type)
                    
                    return True, event
        
        return False, None
    
    def _check_rate_limit(self, ip_address: str, username: str, 
                          limit: int = 60, window_seconds: int = 60) -> Tuple[bool, Optional[SecurityEvent]]:
        """Verifica rate limiting"""
        now = datetime.now()
        self.request_counts[ip_address].append(now)
        
        # Limpiar requests antiguas
        self.request_counts[ip_address] = [
            t for t in self.request_counts[ip_address] 
            if (now - t).seconds < window_seconds
        ]
        
        if len(self.request_counts[ip_address]) > limit:
            event = SecurityEvent(
                timestamp=now,
                event_type=ThreatType.RATE_LIMIT_EXCEEDED.value,
                threat_level=ThreatLevel.MEDIUM,
                user_id=None,
                username=username,
                ip_address=ip_address,
                action=f"Rate limit exceeded",
                details={"limit": limit, "actual": len(self.request_counts[ip_address])}
            )
            self._save_security_event(event)
            return True, event
        
        return False, None
    
    def _determine_threat_level(self, threat_type: str, pattern: str) -> ThreatLevel:
        """Determina el nivel de amenaza"""
        critical_patterns = ["DROP DATABASE", "DELETE FROM", "xp_cmdshell"]
        high_patterns = ["UNION SELECT", "INFORMATION_SCHEMA"]
        
        pattern_upper = pattern.upper()
        
        if any(p in pattern_upper for p in critical_patterns):
            return ThreatLevel.CRITICAL
        elif any(p in pattern_upper for p in high_patterns):
            return ThreatLevel.HIGH
        elif threat_type == "command_injection":
            return ThreatLevel.HIGH
        elif threat_type == "xss":
            return ThreatLevel.MEDIUM
        else:
            return ThreatLevel.LOW
    
    def _save_security_event(self, event: SecurityEvent):
        """Guarda evento de seguridad"""
        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO security_events 
                    (timestamp, event_type, threat_level, user_id, username, ip_address, action, details, session_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event.timestamp,
                    event.event_type,
                    event.threat_level.value,
                    event.user_id,
                    event.username,
                    event.ip_address,
                    event.action,
                    json.dumps(event.details),
                    event.session_id
                ))
                conn.commit()
        except Exception as e:
            print(f"⚠️ Error guardando evento: {e}")
    
    def _generate_alert(self, event: SecurityEvent, threat_type: str):
        """Genera una alerta de seguridad"""
        alert = {
            "id": hashlib.md5(f"{event.timestamp}{event.ip_address}".encode()).hexdigest()[:8],
            "timestamp": event.timestamp.isoformat(),
            "threat_level": event.threat_level.value,
            "threat_type": threat_type,
            "title": self._get_alert_title(threat_type, event.threat_level),
            "description": self._get_alert_description(event),
            "affected_user": event.username,
            "ip_address": event.ip_address,
            "details": event.details,
            "is_resolved": False
        }
        
        self.active_alerts.append(alert)
        self.stats["alerts_generated"] += 1
        
        # Guardar en BD
        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO alerts (threat_level, threat_type, title, description, affected_user, ip_address, details)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    event.threat_level.value,
                    threat_type,
                    alert["title"],
                    alert["description"],
                    event.username,
                    event.ip_address,
                    json.dumps(event.details)
                ))
                conn.commit()
        except Exception as e:
            print(f"⚠️ Error guardando alerta: {e}")
        
        # Imprimir alerta
        print(f"\n{'='*50}")
        print(f"🚨 ALERTA: {alert['title']}")
        print(f"👤 Usuario: {event.username} | 🌐 IP: {event.ip_address}")
        print(f"{'='*50}\n")
    
    def _get_alert_title(self, threat_type: str, threat_level: ThreatLevel) -> str:
        """Genera título de alerta"""
        titles = {
            "sql_injection": "Posible inyección SQL detectada",
            "xss": "Posible ataque XSS detectado",
            "path_traversal": "Intento de path traversal",
            "command_injection": "Posible inyección de comandos",
            "rate_limit_exceeded": "Límite de peticiones excedido"
        }
        
        level_icon = {
            ThreatLevel.CRITICAL: "🔴 CRÍTICO: ",
            ThreatLevel.HIGH: "🟠 ALTO: ",
            ThreatLevel.MEDIUM: "🟡 MEDIO: ",
            ThreatLevel.LOW: "🟢 BAJO: "
        }
        
        return level_icon.get(threat_level, "") + titles.get(threat_type, "Actividad sospechosa")
    
    def _get_alert_description(self, event: SecurityEvent) -> str:
        """Genera descripción de alerta"""
        return f"Actividad sospechosa desde IP {event.ip_address}. Usuario: {event.username or 'No autenticado'}. Acción: {event.action[:100]}"
    
    def log_action(self, user_id: Optional[int], username: str, action: str,
                   ip_address: str, details: Dict = None, session_token: str = None):
        """Registra una acción de usuario"""
        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO security_events 
                    (event_type, threat_level, user_id, username, ip_address, action, details, session_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    "user_action",
                    "INFO",
                    user_id,
                    username,
                    ip_address,
                    action,
                    json.dumps(details or {}),
                    session_token
                ))
                conn.commit()
                
            self.stats["total_requests"] += 1
        except Exception as e:
            print(f"⚠️ Error loggeando acción: {e}")
    
    async def generate_security_report(self, hours: int = 24) -> str:
        """Genera reporte de seguridad"""
        since = datetime.now() - timedelta(hours=hours)
        
        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT threat_level, COUNT(*) as count
                    FROM security_events
                    WHERE timestamp > ?
                    GROUP BY threat_level
                """, (since,))
                events_by_level = {row['threat_level']: row['count'] for row in cursor.fetchall()}
                
                cursor.execute("""
                    SELECT event_type, COUNT(*) as count
                    FROM security_events
                    WHERE timestamp > ?
                    GROUP BY event_type
                    ORDER BY count DESC
                    LIMIT 5
                """, (since,))
                top_threats = [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            return f"Error generando reporte: {e}"
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                    📋 REPORTE DE SEGURIDAD                       ║
║                    {datetime.now().strftime('%Y-%m-%d %H:%M')}                    ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║ 📊 RESUMEN (últimas {hours} horas)                                ║
║                                                                  ║
║   🔴 CRÍTICOS: {events_by_level.get('CRITICAL', 0):<43} ║
║   🟠 ALTOS:   {events_by_level.get('HIGH', 0):<44} ║
║   🟡 MEDIOS:  {events_by_level.get('MEDIUM', 0):<44} ║
║   🟢 BAJOS:   {events_by_level.get('LOW', 0):<45} ║
║                                                                  ║
║ 🚨 TOP AMENAZAS                                                  ║
║                                                                  ║
"""
        for threat in top_threats:
            report += f"║   • {threat['event_type'][:20]:<20} {threat['count']} ocurrencias{' ' * 33}║\n"
        
        report += """
╠══════════════════════════════════════════════════════════════════╣
║ ⚠️ ALERTAS ACTIVAS                                               ║
╠══════════════════════════════════════════════════════════════════╣
"""
        
        for alert in self.active_alerts[-5:]:
            if not alert.get("is_resolved"):
                report += f"║   🔔 {alert['title'][:55]} ║\n"
        
        if not self.active_alerts:
            report += "║   ✅ No hay alertas activas                                   ║\n"
        
        report += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return report
    
    def get_active_alerts(self) -> str:
        """Obtiene alertas activas formateadas"""
        if not self.active_alerts:
            return "✅ No hay alertas de seguridad activas"
        
        result = "🚨 **ALERTAS DE SEGURIDAD ACTIVAS**\n\n"
        for i, alert in enumerate(self.active_alerts[-10:], 1):
            result += f"{i}. **{alert['title']}**\n"
            result += f"   📝 {alert['description'][:100]}\n"
            result += f"   👤 Usuario: {alert['affected_user']} | 🌐 IP: {alert['ip_address']}\n\n"
        
        return result
    
    def clear_alerts(self):
        """Limpia todas las alertas"""
        self.active_alerts = []
        return "✅ Todas las alertas han sido limpiadas"
    
    def start_monitoring(self, interval_seconds: int = 60):
        """Inicia monitoreo continuo"""
        if self.running:
            return
        
        self.running = True
        
        def monitor_loop():
            while self.running:
                try:
                    # Limpiar sesiones expiradas
                    self._cleanup_expired_sessions()
                    time.sleep(interval_seconds)
                except Exception as e:
                    print(f"⚠️ Error en monitoreo: {e}")
                    time.sleep(interval_seconds)
        
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("🔍 Monitoreo de seguridad iniciado")
    
    def stop_monitoring(self):
        """Detiene monitoreo"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)

    # En tu SecurityAuditorAgent, agregar
    def audit_learning_quality(self):
        """
        Analiza la calidad del aprendizaje:
        - ¿Hay información contradictoria?
        - ¿Hay información que nunca se usa? (para archivar)
        - ¿Hay patrones de error recurrentes? (para mejorar)
        """
    
    def _cleanup_expired_sessions(self, timeout_minutes: int = 60):
        """Limpia sesiones expiradas"""
        now = datetime.now()
        expired = []
        
        for token, session in self.active_sessions.items():
            last_activity = datetime.fromisoformat(session.get("last_activity", now.isoformat()))
            if (now - last_activity).seconds > timeout_minutes * 60:
                expired.append(token)
        
        for token in expired:
            del self.active_sessions[token]
        
        self.stats["active_sessions"] = len(self.active_sessions)
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa comandos del usuario"""
        task_lower = task.lower()
        
        if "reporte" in task_lower or "report" in task_lower:
            hours = 24
            if "semana" in task_lower:
                hours = 168
            return await self.generate_security_report(hours)
        
        elif "alerta" in task_lower:
            return self.get_active_alerts()
        
        elif "limpiar alertas" in task_lower:
            return self.clear_alerts()
        
        else:
            return f"""🔒 **SecurityAuditor - Sistema de Seguridad**

**Comandos disponibles:**
- `reporte seguridad` - Reporte de últimas 24h
- `reporte semana` - Reporte semanal
- `alertas` - Ver alertas activas
- `limpiar alertas` - Limpiar todas las alertas

**Estado actual:**
- Alertas activas: {len(self.active_alerts)}
- Eventos sospechosos: {self.stats['suspicious_requests']}
- Monitoreo: {'✅ Activo' if self.running else '⏸️ Detenido'}

¿En qué puedo ayudarte?
"""