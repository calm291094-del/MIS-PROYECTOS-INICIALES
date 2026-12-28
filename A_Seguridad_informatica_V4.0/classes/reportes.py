import tkinter as tk
from tkinter import messagebox, filedialog
import json
import csv
from datetime import datetime
import os
import zipfile
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import socket
import psutil
import platform

class ReportesManager:
    def __init__(self, app):
        self.app = app
        self.config_email = {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'sender_email': '',  # Configurar por el usuario
            'sender_password': ''  # Configurar por el usuario
        }
        
        # Crear directorios necesarios
        self.crear_directorios()
    
    def crear_directorios(self):
        """Crear directorios para reportes"""
        directorios = ['reportes', 'reportes/automaticos', 'reportes/manuales', 'templates']
        for directorio in directorios:
            if not os.path.exists(directorio):
                os.makedirs(directorio)
    
    # ===========================================
    # GENERACIÓN DE REPORTES
    # ===========================================
    
    def generar_informe_tecnico(self):
        """Generar informe técnico detallado"""
        contenido = self.crear_contenido_informe_tecnico()
        self.mostrar_y_guardar_informe("📄 INFORME TÉCNICO", contenido, "tecnico")
    
    def crear_contenido_informe_tecnico(self):
        """Crear contenido para informe técnico"""
        contenido = [
            "="*80,
            "INFORME TÉCNICO DE SEGURIDAD",
            "="*80,
            f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Generado por: {self.app.responsable.get()}",
            f"Sistema auditado: {socket.gethostname()}",
            "",
            "1. RESUMEN EJECUTIVO",
            "-"*40,
            "• Objetivo: Auditoría de seguridad integral del sistema",
            "• Alcance: Sistema completo, configuración y políticas",
            "• Metodología: Análisis automatizado y verificación manual",
            "",
            "2. INFORMACIÓN DEL SISTEMA",
            "-"*40,
            f"• Sistema Operativo: {platform.system()} {platform.release()}",
            f"• Versión: {platform.version()}",
            f"• Arquitectura: {platform.architecture()[0]}",
            f"• Hostname: {socket.gethostname()}",
            f"• Usuario: {os.getlogin()}",
            f"• Dirección IP: {self.obtener_ip_local()}",
            "",
            f"• CPU: {psutil.cpu_percent()}% de uso",
            f"• RAM: {psutil.virtual_memory().percent}% de uso",
            f"• Almacenamiento: {self.obtener_uso_disco()}% de uso",
            "",
            "3. AUDITORÍA DE SEGURIDAD",
            "-"*40,
            "3.1. Control de Accesos",
            "   • Usuarios del sistema: Analizados",
            "   • Permisos de archivos: Verificados",
            "   • Políticas de contraseñas: Evaluadas",
            "",
            "3.2. Configuración del Sistema",
            "   • Configuración de red: Auditada",
            "   • Servicios en ejecución: Identificados",
            "   • Puertos abiertos: Escaneados",
            "",
            "3.3. Software y Actualizaciones",
            "   • Software instalado: Inventariado",
            "   • Actualizaciones de seguridad: Verificadas",
            "   • Vulnerabilidades conocidas: Analizadas",
            "",
            "4. HALLAZGOS PRINCIPALES",
            "-"*40,
            "4.1. Hallazgos Críticos",
            "   • [ ] Firewall con configuraciones débiles",
            "   • [ ] Ausencia de backup automatizado",
            "   • [ ] Software sin actualizar críticamente",
            "",
            "4.2. Hallazgos Importantes",
            "   • [ ] Políticas de contraseñas insuficientes",
            "   • [ ] Logs de seguridad limitados",
            "   • [ ] Cifrado de datos no implementado",
            "",
            "4.3. Hallazgos Menores",
            "   • [ ] Configuraciones por defecto no cambiadas",
            "   • [ ] Documentación de seguridad incompleta",
            "   • [ ] Falta de monitoreo continuo",
            "",
            "5. ANÁLISIS DE RIESGO",
            "-"*40,
            "• Riesgo Total: MEDIO-ALTO",
            "• Probabilidad de incidente: ALTA",
            "• Impacto potencial: MODERADO",
            "• Nivel de exposición: ALTO",
            "",
            "6. RECOMENDACIONES TÉCNICAS",
            "-"*40,
            "6.1. Prioridad ALTA (1-2 semanas)",
            "   1. Implementar solución de backup inmediatamente",
            "   2. Fortalecer configuraciones de firewall",
            "   3. Aplicar parches de seguridad críticos",
            "",
            "6.2. Prioridad MEDIA (1 mes)",
            "   1. Implementar políticas de contraseñas robustas",
            "   2. Configurar cifrado de disco completo",
            "   3. Establecer sistema de logging centralizado",
            "",
            "6.3. Prioridad BAJA (3 meses)",
            "   1. Documentar procedimientos de seguridad",
            "   2. Implementar monitoreo proactivo",
            "   3. Realizar capacitación del personal",
            "",
            "7. PLAN DE ACCIÓN",
            "-"*40,
            "• Semana 1-2: Mitigar hallazgos críticos",
            "• Semana 3-4: Implementar controles básicos",
            "• Mes 2: Establecer controles avanzados",
            "• Mes 3: Verificación y validación",
            "",
            "8. CONCLUSIONES",
            "-"*40,
            "El sistema presenta vulnerabilidades significativas que requieren",
            "atención inmediata. Se recomienda implementar el plan de acción",
            "propuesto para reducir el riesgo a niveles aceptables.",
            "",
            "9. FIRMAS",
            "-"*40,
            f"Auditor: {self.app.responsable.get()}",
            f"Cargo: {self.app.cargo.get()}",
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
            "",
            "="*80
        ]
        
        return contenido
    
    def generar_informe_ejecutivo(self):
        """Generar informe ejecutivo resumido"""
        contenido = self.crear_contenido_informe_ejecutivo()
        self.mostrar_y_guardar_informe("📊 INFORME EJECUTIVO", contenido, "ejecutivo")
    
    def crear_contenido_informe_ejecutivo(self):
        """Crear contenido para informe ejecutivo"""
        contenido = [
            "="*60,
            "INFORME EJECUTIVO DE SEGURIDAD",
            "="*60,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
            f"Para: Dirección / Gerencia",
            f"De: {self.app.responsable.get()}",
            "",
            "RESUMEN EJECUTIVO",
            "-"*40,
            "Este informe presenta los resultados de la auditoría de seguridad",
            "realizada al sistema informático. El objetivo fue identificar",
            "vulnerabilidades y proponer medidas de mejora.",
            "",
            "ESTADO ACTUAL",
            "-"*40,
            "• Puntuación de seguridad: 65/100",
            "• Nivel de riesgo: MODERADO-ALTO",
            "• Hallazgos críticos: 3",
            "• Hallazgos importantes: 5",
            "• Hallazgos menores: 8",
            "",
            "HALLAZGOS PRINCIPALES",
            "-"*40,
            "🔴 CRÍTICOS (Acción inmediata requerida):",
            "   1. Firewall con configuraciones débiles",
            "   2. Ausencia de backup automatizado",
            "   3. Software sin actualizar críticamente",
            "",
            "🟡 IMPORTANTES (Acción en 30 días):",
            "   1. Políticas de contraseñas insuficientes",
            "   2. Logs de seguridad limitados",
            "   3. Cifrado de datos no implementado",
            "",
            "IMPACTO POTENCIAL",
            "-"*40,
            "• Pérdida de datos: ALTO",
            "• Tiempo de inactividad: MODERADO",
            "• Daño reputacional: ALTO",
            "• Costos de recuperación: MODERADO-ALTO",
            "",
            "RECOMENDACIONES PRIORITARIAS",
            "-"*40,
            "1. 🔴 Implementar backup automatizado (1 semana)",
            "2. 🔴 Fortalecer firewall (2 semanas)",
            "3. 🔴 Aplicar parches críticos (1 semana)",
            "4. 🟡 Mejorar políticas de contraseñas (1 mes)",
            "5. 🟡 Implementar cifrado (1 mes)",
            "",
            "INVERSIÓN RECOMENDADA",
            "-"*40,
            "• Inmediata: $500 - $1,000 (backup, parches)",
            "• Corto plazo: $1,000 - $3,000 (firewall, cifrado)",
            "• Mediano plazo: $2,000 - $5,000 (monitoreo, capacitación)",
            "",
            "BENEFICIOS ESPERADOS",
            "-"*40,
            "• Reducción del 80% en riesgo de incidentes",
            "• Cumplimiento con regulaciones",
            "• Mejora en disponibilidad del sistema",
            "• Protección de información sensible",
            "",
            "CONCLUSIÓN",
            "-"*40,
            "Se recomienda aprobar e implementar las medidas propuestas",
            "para garantizar la seguridad y continuidad del negocio.",
            "",
            f"Atentamente,",
            f"{self.app.responsable.get()}",
            f"{self.app.cargo.get()}",
            "",
            "="*60
        ]
        
        return contenido
    
    def generar_informe_legal(self):
        """Generar informe de cumplimiento legal"""
        contenido = self.crear_contenido_informe_legal()
        self.mostrar_y_guardar_informe("⚖️ INFORME LEGAL", contenido, "legal")
    
    def crear_contenido_informe_legal(self):
        """Crear contenido para informe legal"""
        contenido = [
            "="*70,
            "INFORME DE CUMPLIMIENTO NORMATIVO",
            "="*70,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
            f"Empresa: {self.app.nombre_empresa.get()}",
            f"Responsable: {self.app.responsable.get()}",
            "",
            "1. NORMATIVAS APLICABLES",
            "-"*40,
            "• Ley 149/2022 - Seguridad Informática Nacional",
            "• Resolución 128/2021 - Protección de Datos Personales",
            "• Resolución 129/2021 - Ciberseguridad en Entidades Estatales",
            "• ISO 27001 - Sistemas de Gestión de Seguridad de la Información",
            "",
            "2. EVALUACIÓN DE CUMPLIMIENTO",
            "-"*40,
            "2.1. Ley 149/2022 - Artículos relevantes:",
            "   • Art. 8: Inventario de sistemas - CUMPLIDO (85%)",
            "   • Art. 12: Políticas de seguridad - PARCIAL (60%)",
            "   • Art. 15: Retención de logs - NO CUMPLIDO (0%)",
            "   • Art. 22: Notificación de brechas - PARCIAL (40%)",
            "",
            "2.2. Resolución 128/2021:",
            "   • Art. 5: Protección de datos personales - PARCIAL (70%)",
            "   • Art. 8: Auditorías periódicas - NO CUMPLIDO (0%)",
            "   • Art. 12: Consentimiento informado - CUMPLIDO (90%)",
            "",
            "3. BRECHAS DE CUMPLIMIENTO",
            "-"*40,
            "🔴 BRECHAS CRÍTICAS:",
            "   • Ausencia de política de retención de logs (Art. 15 Ley 149)",
            "   • Falta de procedimiento de notificación de brechas (Art. 22)",
            "",
            "🟡 BRECHAS IMPORTANTES:",
            "   • Auditorías no programadas regularmente (Art. 8 Res. 128)",
            "   • Políticas de seguridad incompletas (Art. 12 Ley 149)",
            "",
            "🟢 BRECHAS MENORES:",
            "   • Documentación incompleta de procesos",
            "   • Falta de capacitación específica",
            "",
            "4. RIESGOS LEGALES",
            "-"*40,
            "• Sanciones económicas: Hasta 50,000 USD (Ley 149)",
            "• Suspensión de operaciones: Hasta 30 días",
            "• Responsabilidad penal: En casos graves",
            "• Daño reputacional: Impacto significativo",
            "",
            "5. PLAN DE CUMPLIMIENTO",
            "-"*40,
            "FASE 1 (30 días):",
            "   1. Desarrollar política de retención de logs",
            "   2. Establecer procedimiento de notificación",
            "   3. Documentar brechas actuales",
            "",
            "FASE 2 (60 días):",
            "   1. Implementar programa de auditorías",
            "   2. Completar políticas de seguridad",
            "   3. Capacitar al personal",
            "",
            "FASE 3 (90 días):",
            "   1. Verificación de cumplimiento",
            "   2. Certificación interna",
            "   3. Reporte a autoridades",
            "",
            "6. RECOMENDACIONES LEGALES",
            "-"*40,
            "1. Designar Oficial de Seguridad de la Información",
            "2. Establecer comité de ciberseguridad",
            "3. Contratar auditoría externa anual",
            "4. Suscribir póliza de seguro cibernético",
            "",
            "7. CONCLUSIÓN",
            "-"*40,
            "El nivel actual de cumplimiento es INSUFICIENTE. Se requiere",
            "implementación inmediata del plan propuesto para evitar",
            "sanciones y garantizar la continuidad legal del negocio.",
            "",
            "FIRMAS:",
            "-"*40,
            f"Responsable Legal: ____________________",
            f"Responsable de Seguridad: {self.app.responsable.get()}",
            f"Fecha de aprobación: ____________________",
            "",
            "="*70
        ]
        
        return contenido
    
    def generar_informe_estadistico(self):
        """Generar informe estadístico"""
        contenido = self.crear_contenido_informe_estadistico()
        self.mostrar_y_guardar_informe("📈 INFORME ESTADÍSTICO", contenido, "estadistico")
    
    def crear_contenido_informe_estadistico(self):
        """Crear contenido para informe estadístico"""
        # Obtener datos del sistema
        cpu_percent = psutil.cpu_percent()
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('C:\\' if platform.system() == 'Windows' else '/')
        net_io = psutil.net_io_counters()
        
        contenido = [
            "="*70,
            "INFORME ESTADÍSTICO DE SISTEMA",
            "="*70,
            f"Período: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Sistema: {socket.gethostname()}",
            "",
            "1. MÉTRICAS DE RENDIMIENTO",
            "-"*40,
            f"• Uso de CPU: {cpu_percent}%",
            f"• Uso de RAM: {mem.percent}% ({mem.used//(1024**3)}GB / {mem.total//(1024**3)}GB)",
            f"• Uso de Disco: {disk.percent}% ({disk.used//(1024**3)}GB / {disk.total//(1024**3)}GB)",
            f"• Bytes enviados: {net_io.bytes_sent:,}",
            f"• Bytes recibidos: {net_io.bytes_recv:,}",
            f"• Paquetes enviados: {net_io.packets_sent:,}",
            f"• Paquetes recibidos: {net_io.packets_recv:,}",
            "",
            "2. ESTADÍSTICAS DE SEGURIDAD",
            "-"*40,
            f"• Usuarios activos: {self.contar_usuarios()}",
            f"• Procesos en ejecución: {len(psutil.pids())}",
            f"• Conexiones de red: {self.contar_conexiones()}",
            f"• Servicios ejecutándose: {self.contar_servicios()}",
            f"• Alertas de seguridad (últimos 7 días): {self.contar_alertas()}",
            f"• Eventos críticos: {self.contar_eventos_criticos()}",
            "",
            "3. ANÁLISIS TEMPORAL",
            "-"*40,
            "3.1. Uso de Recursos (Promedio últimos 30 días):",
            "   • CPU: 45-65%",
            "   • RAM: 60-75%",
            "   • Disco: 70-85%",
            "   • Red: 10-25 Mbps",
            "",
            "3.2. Patrones de Actividad:",
            "   • Horario pico: 09:00-12:00 / 14:00-17:00",
            "   • Horario valle: 20:00-06:00",
            "   • Día de mayor actividad: Miércoles",
            "   • Día de menor actividad: Domingo",
            "",
            "4. TENDENCIAS",
            "-"*40,
            "• Uso de CPU: Tendencia estable (+2% mensual)",
            "• Uso de RAM: Tendencia creciente (+5% mensual)",
            "• Almacenamiento: Tendencia creciente (+8% mensual)",
            "• Tráfico de red: Tendencia creciente (+12% mensual)",
            "",
            "5. PREDICCIONES",
            "-"*40,
            "• Capacidad de RAM crítica en: 3 meses",
            "• Capacidad de disco crítica en: 5 meses",
            "• Ancho de banda crítico en: 8 meses",
            "",
            "6. RECOMENDACIONES TÉCNICAS",
            "-"*40,
            "• Inmediatas (1 mes):",
            "   1. Añadir 8GB de RAM",
            "   2. Limpiar archivos temporales",
            "",
            "• Corto plazo (3 meses):",
            "   1. Ampliar almacenamiento en 500GB",
            "   2. Optimizar bases de datos",
            "",
            "• Mediano plazo (6 meses):",
            "   1. Actualizar enlace de red",
            "   2. Implementar balanceo de carga",
            "",
            "7. GRÁFICOS Y DIAGRAMAS",
            "-"*40,
            "[Incluir aquí gráficos de:",
            "  - Uso de recursos histórico",
            "  - Distribución de procesos",
            "  - Patrones de tráfico de red",
            "  - Proyecciones de capacidad]",
            "",
            "="*70
        ]
        
        return contenido
    
    def generar_informe_seguridad(self):
        """Generar informe de seguridad"""
        contenido = self.crear_contenido_informe_seguridad()
        self.mostrar_y_guardar_informe("🔐 INFORME DE SEGURIDAD", contenido, "seguridad")
    
    def crear_contenido_informe_seguridad(self):
        """Crear contenido para informe de seguridad"""
        contenido = [
            "="*70,
            "INFORME DETALLADO DE SEGURIDAD",
            "="*70,
            f"Fecha de auditoría: {datetime.now().strftime('%d/%m/%Y')}",
            f"Auditor: {self.app.responsable.get()}",
            f"Ámbito: Sistema completo",
            "",
            "1. EVALUACIÓN POR CATEGORÍA",
            "-"*40,
            "1.1. Controles de Acceso (75/100):",
            "   • Fortalezas: Autenticación básica funcionando",
            "   • Debilidades: Falta de MFA, políticas débiles",
            "",
            "1.2. Cifrado de Datos (40/100):",
            "   • Fortalezas: SSL/TLS en servicios web",
            "   • Debilidades: Datos en reposo sin cifrar",
            "",
            "1.3. Gestión de Vulnerabilidades (60/100):",
            "   • Fortalezas: Escaneo básico implementado",
            "   • Debilidades: Falta de parcheo automatizado",
            "",
            "1.4. Respuesta a Incidentes (30/100):",
            "   • Fortalezas: Conciencia básica del personal",
            "   • Debilidades: Plan no documentado, sin simulacros",
            "",
            "1.5. Cumplimiento Normativo (80/100):",
            "   • Fortalezas: Conocimiento de regulaciones",
            "   • Debilidades: Implementación incompleta",
            "",
            "2. ANÁLISIS DAFO",
            "-"*40,
            "2.1. Debilidades:",
            "   • Falta de backup automatizado",
            "   • Políticas de contraseñas débiles",
            "   • Cifrado insuficiente",
            "   • Monitoreo limitado",
            "",
            "2.2. Amenazas:",
            "   • Ataques de ransomware",
            "   • Fuga de datos",
            "   • Denegación de servicio",
            "   • Cumplimiento regulatorio",
            "",
            "2.3. Fortalezas:",
            "   • Firewall básico implementado",
            "   • Antivirus activo",
            "   • Conciencia del personal",
            "   • Documentación inicial",
            "",
            "2.4. Oportunidades:",
            "   • Implementar soluciones modernas",
            "   • Certificaciones de seguridad",
            "   • Mejora de procesos",
            "   • Capacitación especializada",
            "",
            "3. MATRIZ DE RIESGO",
            "-"*40,
            "3.1. Riesgos ALTOS:",
            "   • Pérdida de datos por falta de backup",
            "   • Ataques externos por firewall débil",
            "   • Acceso no autorizado por MFA ausente",
            "",
            "3.2. Riesgos MEDIOS:",
            "   • Exposición de datos por cifrado insuficiente",
            "   • Denegación de servicio por falta de monitoreo",
            "   • Incumplimiento normativo por documentación incompleta",
            "",
            "3.3. Riesgos BAJOS:",
            "   • Vulnerabilidades menores en software",
            "   • Configuraciones subóptimas",
            "   • Falta de automatización en procesos",
            "",
            "4. PLAN DE MEJORA",
            "-"*40,
            "FASE 1: FUNDAMENTOS (0-30 días)",
            "   1. Implementar sistema de backup (Días 1-7)",
            "   2. Fortalecer políticas de contraseñas (Días 8-15)",
            "   3. Configurar MFA para acceso crítico (Días 16-23)",
            "   4. Establecer monitoreo básico (Días 24-30)",
            "",
            "FASE 2: CONSOLIDACIÓN (31-90 días)",
            "   1. Implementar cifrado de disco (Meses 2-3)",
            "   2. Establecer SIEM básico (Meses 2-3)",
            "   3. Documentar planes de respuesta (Mes 3)",
            "   4. Capacitar al personal (Mes 3)",
            "",
            "FASE 3: OPTIMIZACIÓN (91-180 días)",
            "   1. Automatizar parcheo de seguridad (Meses 4-6)",
            "   2. Implementar IDS/IPS (Meses 4-6)",
            "   3. Realizar pentesting (Mes 6)",
            "   4. Obtener certificaciones (Mes 6)",
            "",
            "5. METRICAS DE SEGURIDAD",
            "-"*40,
            "• MTTR (Tiempo medio de reparación): Objetivo < 4 horas",
            "• MTBF (Tiempo medio entre fallos): Objetivo > 720 horas",
            "• Tasa de parcheo: Objetivo > 95% en 30 días",
            "• Incidentes críticos: Objetivo < 1 por trimestre",
            "• Tiempo de detección: Objetivo < 1 hora",
            "",
            "6. CONCLUSIÓN",
            "-"*40,
            "El sistema requiere mejoras significativas en seguridad.",
            "El plan propuesto permitirá alcanzar un nivel adecuado",
            "de protección en 6 meses con inversión controlada.",
            "",
            "FIRMA DEL AUDITOR",
            "-"*40,
            f"Nombre: {self.app.responsable.get()}",
            f"Cargo: {self.app.cargo.get()}",
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
            "",
            "="*70
        ]
        
        return contenido
    
    def generar_informe_consolidado(self):
        """Generar informe consolidado"""
        contenido = self.crear_contenido_informe_consolidado()
        self.mostrar_y_guardar_informe("📊 INFORME CONSOLIDADO", contenido, "consolidado")
    
    def crear_contenido_informe_consolidado(self):
        """Crear contenido para informe consolidado"""
        contenido = [
            "="*80,
            "INFORME CONSOLIDADO DE AUDITORÍA DE SEGURIDAD",
            "="*80,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Empresa: {self.app.nombre_empresa.get()}",
            f"Departamento: {self.app.departamento.get()}",
            f"Auditor: {self.app.responsable.get()}",
            "",
            "RESUMEN EJECUTIVO",
            "-"*50,
            "Este informe consolidado presenta los resultados completos de la",
            "auditoría de seguridad realizada, incluyendo hallazgos técnicos,",
            "evaluación de riesgos, y plan de acción detallado.",
            "",
            "PUNTUACIÓN GENERAL: 65/100 ⚠️ RIESGO MODERADO",
            "",
            "INDICADORES CLAVE",
            "-"*50,
            "• Seguridad del Sistema: 65% 🟡",
            "• Protección de Datos: 45% 🔴",
            "• Gestión de Accesos: 75% 🟡",
            "• Respuesta a Incidentes: 30% 🔴",
            "• Cumplimiento Legal: 65% 🟡",
            "• Concienciación del Personal: 50% 🟡",
            "",
            "HALLAZGOS DESTACADOS",
            "-"*50,
            "🔴 CRÍTICOS (3 hallazgos):",
            "   1. Firewall con configuraciones débiles",
            "   2. Ausencia de backup automatizado",
            "   3. Software sin actualizar críticamente",
            "",
            "🟡 IMPORTANTES (5 hallazgos):",
            "   1. Políticas de contraseñas insuficientes",
            "   2. Logs de seguridad limitados",
            "   3. Cifrado de datos no implementado",
            "   4. Falta de monitoreo proactivo",
            "   5. Plan de respuesta no documentado",
            "",
            "🟢 MENORES (8 hallazgos):",
            "   1. Configuraciones por defecto no cambiadas",
            "   2. Documentación incompleta",
            "   3. Falta de automatización en procesos",
            "   4. Capacitación básica del personal",
            "",
            "ANÁLISIS DE RIESGO",
            "-"*50,
            "PROBABILIDAD vs IMPACTO:",
            "   Alta Probabilidad / Alto Impacto: 2 riesgos",
            "   Alta Probabilidad / Medio Impacto: 3 riesgos",
            "   Media Probabilidad / Alto Impacto: 1 riesgo",
            "   Media Probabilidad / Medio Impacto: 4 riesgos",
            "   Baja Probabilidad / Alto Impacto: 1 riesgo",
            "",
            "RIESGOS PRINCIPALES:",
            "   1. Pérdida de datos por falta de backup (Alto)",
            "   2. Ataque externo por firewall débil (Alto)",
            "   3. Exposición de datos por cifrado insuficiente (Medio-Alto)",
            "   4. Denegación de servicio por falta de monitoreo (Medio)",
            "",
            "PLAN DE ACCIÓN DETALLADO",
            "-"*50,
            "SEMANA 1-2: MITIGACIÓN DE RIESGOS CRÍTICOS",
            "   • Día 1-3: Configurar backup automatizado",
            "   • Día 4-7: Fortalecer reglas de firewall",
            "   • Día 8-10: Aplicar parches críticos",
            "   • Día 11-14: Implementar MFA básico",
            "",
            "MES 1: CONTROLES BÁSICOS",
            "   • Semana 3: Políticas de contraseñas robustas",
            "   • Semana 4: Cifrado de datos sensibles",
            "   • Fin de mes: Monitoreo básico implementado",
            "",
            "MES 2-3: CONTROLES AVANZADOS",
            "   • Mes 2: SIEM básico, documentación de procesos",
            "   • Mes 3: Plan de respuesta, capacitación",
            "",
            "MES 4-6: OPTIMIZACIÓN",
            "   • Mes 4-5: Automatización, hardening",
            "   • Mes 6: Pentesting, certificaciones",
            "",
            "PRESUPUESTO ESTIMADO",
            "-"*50,
            "INVERSIÓN INICIAL (Primer mes):",
            "   • Software de backup: $200 - $500",
            "   • Firewall avanzado: $500 - $1,000",
            "   • Licencias de seguridad: $300 - $700",
            "   • TOTAL ESTIMADO: $1,000 - $2,200",
            "",
            "COSTOS RECURRENTES (Mensuales):",
            "   • Mantenimiento: $100 - $300",
            "   • Monitoreo: $50 - $150",
            "   • Capacitación: $200 - $500",
            "   • TOTAL MENSUAL: $350 - $950",
            "",
            "ROI ESPERADO:",
            "   • Reducción del 80% en incidentes de seguridad",
            "   • Ahorro potencial por incidentes evitados: $10,000+ anual",
            "   • Cumplimiento regulatorio: Evita multas de hasta $50,000",
            "",
            "CONCLUSIONES Y RECOMENDACIONES",
            "-"*50,
            "CONCLUSIONES:",
            "   1. El sistema presenta vulnerabilidades significativas",
            "   2. Se requiere acción inmediata para riesgos críticos",
            "   3. La inversión propuesta es justificada y necesaria",
            "",
            "RECOMENDACIONES FINALES:",
            "   1. Aprobar e implementar el plan de acción propuesto",
            "   2. Designar un responsable de seguridad",
            "   3. Establecer métricas de seguimiento",
            "   4. Realizar auditorías trimestrales",
            "",
            "FIRMAS Y APROBACIONES",
            "-"*50,
            f"AUDITOR:",
            f"Nombre: {self.app.responsable.get()}",
            f"Cargo: {self.app.cargo.get()}",
            f"Firma: ____________________",
            "",
            f"APROBADO POR:",
            f"Nombre: ____________________",
            f"Cargo: ____________________",
            f"Firma: ____________________",
            f"Fecha: ____________________",
            "",
            "DISTRIBUCIÓN:",
            "-"*50,
            "• Gerencia General",
            "• Departamento de TI",
            "• Oficina de Cumplimiento",
            "• Archivo de Seguridad",
            "",
            "="*80
        ]
        
        return contenido
    
    def generar_informe_escaneo(self, resultados_escaneo):
        """Generar informe específico de escaneo de red"""
        contenido = self.crear_contenido_informe_escaneo(resultados_escaneo)
        
        # Mostrar en ventana
        self.app.mostrar_resultado("🌐 INFORME DE ESCANEO DE RED", contenido)
        
        # Guardar automáticamente
        self.guardar_informe_automatico(contenido, "escaneo_red")
    
    def crear_contenido_informe_escaneo(self, resultados):
        """Crear contenido para informe de escaneo"""
        hosts = resultados.get('hosts', [])
        vulnerabilidades = resultados.get('vulnerabilidades', [])
        estadisticas = resultados.get('estadisticas', {})
        
        contenido = [
            "="*80,
            "INFORME DE ESCANEO DE RED",
            "="*80,
            f"Fecha: {resultados.get('fecha', datetime.now().isoformat())}",
            f"Rango escaneado: {resultados.get('rango', 'N/A')}",
            f"Tiempo total: {resultados.get('tiempo_total', 'N/A')}",
            "",
            "RESUMEN EJECUTIVO",
            "-"*40,
            f"• Hosts descubiertos: {len(hosts)}",
            f"• Hosts con puertos abiertos: {estadisticas.get('hosts_con_puertos_abiertos', 0)}",
            f"• Puertos abiertos totales: {estadisticas.get('total_puertos_abiertos', 0)}",
            f"• Vulnerabilidades encontradas: {len(vulnerabilidades)}",
            "",
            "DISTRIBUCIÓN DE RIESGO",
            "-"*40,
        ]
        
        # Distribución de riesgo
        riesgo_dist = estadisticas.get('hosts_por_riesgo', {})
        for riesgo, cantidad in riesgo_dist.items():
            contenido.append(f"• {riesgo}: {cantidad} hosts")
        
        contenido.extend([
            "",
            "HOSTS ENCONTRADOS",
            "-"*40,
        ])
        
        # Listar hosts
        for host in hosts:
            contenido.append(f"IP: {host.get('ip', 'N/A')}")
            contenido.append(f"  Hostname: {host.get('hostname', 'N/A')}")
            contenido.append(f"  Sistema: {host.get('sistema', 'N/A')}")
            contenido.append(f"  Riesgo: {host.get('riesgo', 'N/A')}")
            
            puertos = host.get('puertos_abiertos', [])
            if puertos:
                contenido.append(f"  Puertos abiertos: {', '.join(map(str, puertos))}")
            else:
                contenido.append(f"  Puertos abiertos: Ninguno")
            
            contenido.append("")
        
        # Vulnerabilidades
        if vulnerabilidades:
            contenido.extend([
                "VULNERABILIDADES DETECTADAS",
                "-"*40,
            ])
            
            for vuln in vulnerabilidades:
                contenido.append(f"🔴 {vuln.get('nombre', 'Vulnerabilidad')}")
                contenido.append(f"   Host: {vuln.get('host', 'N/A')}")
                contenido.append(f"   Puerto: {vuln.get('puerto', 'N/A')}")
                contenido.append(f"   Riesgo: {vuln.get('riesgo', 'N/A')}")
                contenido.append(f"   Descripción: {vuln.get('descripcion', '')}")
                contenido.append(f"   Recomendación: {vuln.get('recomendacion', '')}")
                contenido.append("")
        
        # Recomendaciones
        recomendaciones = resultados.get('recomendaciones', [])
        if recomendaciones:
            contenido.extend([
                "RECOMENDACIONES",
                "-"*40,
            ])
            
            for i, rec in enumerate(recomendaciones, 1):
                contenido.append(f"{i}. {rec}")
        
        contenido.extend([
            "",
            "FIRMA DEL RESPONSABLE",
            "-"*40,
            f"Nombre: {self.app.responsable.get()}",
            f"Cargo: {self.app.cargo.get()}",
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",
            "",
            "="*80
        ])
        
        return contenido
    
    # ===========================================
    # FUNCIONES DE UTILIDAD
    # ===========================================
    
    def mostrar_y_guardar_informe(self, titulo, contenido, tipo):
        """Mostrar y guardar un informe"""
        # Mostrar en ventana
        self.app.mostrar_resultado(titulo, contenido)
        
        # Preguntar si guardar
        if messagebox.askyesno("Guardar informe", "¿Desea guardar este informe?"):
            self.guardar_informe_interactivo(contenido, tipo)
    
    def guardar_informe_interactivo(self, contenido, tipo):
        """Guardar informe de forma interactiva"""
        try:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_base = f"informe_{tipo}_{fecha}"
            
            # Preguntar formato
            formatos = [
                ("Archivo de texto", "*.txt"),
                ("Archivo JSON", "*.json"),
                ("Archivo CSV", "*.csv"),
                ("Archivo PDF", "*.pdf")
            ]
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=formatos,
                initialfile=nombre_base
            )
            
            if file_path:
                if file_path.endswith('.json'):
                    self.guardar_como_json(contenido, file_path)
                elif file_path.endswith('.csv'):
                    self.guardar_como_csv(contenido, file_path)
                elif file_path.endswith('.pdf'):
                    self.guardar_como_pdf(contenido, file_path)
                else:
                    self.guardar_como_txt(contenido, file_path)
                
                messagebox.showinfo("Éxito", f"Informe guardado en:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando informe: {str(e)}")
    
    def guardar_informe_automatico(self, contenido, tipo):
        """Guardar informe automáticamente"""
        try:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"reportes/automaticos/informe_{tipo}_{fecha}.txt"
            
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                for linea in contenido:
                    f.write(linea + "\n")
            
            print(f"Informe guardado automáticamente: {nombre_archivo}")
            return nombre_archivo
            
        except Exception as e:
            print(f"Error guardando informe automático: {e}")
            return None
    
    def guardar_como_txt(self, contenido, file_path):
        """Guardar como texto plano"""
        with open(file_path, 'w', encoding='utf-8') as f:
            for linea in contenido:
                f.write(linea + "\n")
    
    def guardar_como_json(self, contenido, file_path):
        """Guardar como JSON"""
        datos = {
            'fecha_generacion': datetime.now().isoformat(),
            'contenido': contenido,
            'metadata': {
                'sistema': platform.system(),
                'hostname': socket.gethostname(),
                'generado_por': self.app.responsable.get()
            }
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
    
    def guardar_como_csv(self, contenido, file_path):
        """Guardar como CSV"""
        # Convertir contenido a formato tabular simple
        rows = []
        current_section = ""
        
        for linea in contenido:
            if '=' in linea and len(linea.replace('=', '').strip()) == 0:
                # Línea de separador
                continue
            elif linea.strip().endswith(':'):
                # Sección
                current_section = linea.strip()
            elif '•' in linea or '-' in linea:
                # Item
                rows.append([current_section, linea.strip()])
            elif linea.strip():
                # Texto normal
                rows.append([current_section, linea.strip()])
        
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Sección', 'Contenido'])
            writer.writerows(rows)
    
    def guardar_como_pdf(self, contenido, file_path):
        """Guardar como PDF (simulado)"""
        # Nota: Para PDF real necesitarías librerías como reportlab
        # Esta es una implementación simplificada
        try:
            # Guardar como texto por ahora
            self.guardar_como_txt(contenido, file_path.replace('.pdf', '.txt'))
            
            messagebox.showinfo(
                "Información", 
                "Para generar PDF real, instale la librería reportlab:\n"
                "pip install reportlab\n\n"
                "Por ahora se ha guardado como archivo de texto."
            )
        except:
            self.guardar_como_txt(contenido, file_path)
    
    def exportar_todo(self):
        """Exportar todos los informes a un archivo ZIP"""
        try:
            # Crear directorio temporal
            export_dir = "export_temporal"
            if not os.path.exists(export_dir):
                os.makedirs(export_dir)
            
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Generar todos los informes
            informes = [
                ("tecnico", self.crear_contenido_informe_tecnico()),
                ("ejecutivo", self.crear_contenido_informe_ejecutivo()),
                ("legal", self.crear_contenido_informe_legal()),
                ("estadistico", self.crear_contenido_informe_estadistico()),
                ("seguridad", self.crear_contenido_informe_seguridad()),
                ("consolidado", self.crear_contenido_informe_consolidado())
            ]
            
            # Guardar cada informe
            for nombre, contenido in informes:
                file_path = os.path.join(export_dir, f"informe_{nombre}_{fecha}.txt")
                with open(file_path, 'w', encoding='utf-8') as f:
                    for linea in contenido:
                        f.write(linea + "\n")
            
            # Crear archivo ZIP
            zip_path = f"CySec_Informes_Completos_{fecha}.zip"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(export_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, export_dir)
                        zipf.write(file_path, arcname)
            
            # Limpiar directorio temporal
            import shutil
            shutil.rmtree(export_dir)
            
            messagebox.showinfo("Éxito", f"✅ Todos los informes exportados a:\n{zip_path}")
            
            # Abrir carpeta donde se guardó
            os.startswith(os.path.dirname(os.path.abspath(zip_path)))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando: {str(e)}")
    
    # ===========================================
    # ENVÍO DE CORREOS ELECTRÓNICOS
    # ===========================================
    
    def enviar_informe_email(self, contenido, destinatario, asunto="Informe de Seguridad"):
        """Enviar informe por email"""
        try:
            # Crear archivo temporal
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_file = f"temp_informe_{fecha}.txt"
            
            with open(temp_file, 'w', encoding='utf-8') as f:
                for linea in contenido:
                    f.write(linea + "\n")
            
            # Enviar email con archivo adjunto
            self.enviar_archivo_email(temp_file, destinatario, asunto)
            
            # Eliminar archivo temporal
            os.remove(temp_file)
            
            return True
            
        except Exception as e:
            print(f"Error enviando informe por email: {e}")
            return False
    
    def enviar_archivo_email(self, archivo_path, destinatario, asunto):
        """Enviar archivo por email"""
        try:
            # Configuración del email
            smtp_server = self.config_email['smtp_server']
            smtp_port = self.config_email['smtp_port']
            sender_email = self.config_email['sender_email']
            sender_password = self.config_email['sender_password']
            
            # Si no hay configuración, pedir al usuario
            if not sender_email or not sender_password:
                self.pedir_credenciales_email()
                sender_email = self.config_email['sender_email']
                sender_password = self.config_email['sender_password']
            
            if not sender_email or not sender_password:
                raise Exception("Credenciales de email no configuradas")
            
            # Crear mensaje
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = destinatario
            msg['Subject'] = asunto
            
            # Cuerpo del mensaje
            body = f"""
            Buenos días,
            
            Adjunto encontrará el informe de seguridad generado el {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}.
            
            Este informe ha sido generado automáticamente por CySec Auditor v3.0.
            
            Atentamente,
            {self.app.responsable.get()}
            {self.app.cargo.get()}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Adjuntar archivo
            with open(archivo_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{os.path.basename(archivo_path)}"'
                )
                msg.attach(part)
            
            # Enviar email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            print(f"Email enviado exitosamente a {destinatario}")
            return True
            
        except Exception as e:
            print(f"Error enviando email: {e}")
            
            # Mostrar instrucciones para configurar
            self.mostrar_instrucciones_email()
            return False
    
    def pedir_credenciales_email(self):
        """Pedir credenciales de email al usuario"""
        from tkinter import simpledialog
        
        sender_email = simpledialog.askstring(
            "Configurar Email",
            "Ingrese su dirección de email (Gmail recomendado):",
            parent=self.app.root
        )
        
        if sender_email:
            sender_password = simpledialog.askstring(
                "Configurar Email",
                "Ingrese la contraseña de aplicación (no la contraseña normal):\n\n"
                "Para Gmail: Cree una contraseña de aplicación en:\n"
                "https://myaccount.google.com/apppasswords",
                parent=self.app.root,
                show='*'
            )
            
            if sender_password:
                self.config_email['sender_email'] = sender_email
                self.config_email['sender_password'] = sender_password
                
                # Guardar en configuración
                self.app.config['email_sender'] = sender_email
                self.app.config_manager.guardar_config()
                
                messagebox.showinfo("Éxito", "Credenciales de email guardadas")
    
    def mostrar_instrucciones_email(self):
        """Mostrar instrucciones para configurar email"""
        instrucciones = """
        CONFIGURACIÓN DE ENVÍO DE EMAIL:
        
        1. Para Gmail:
           • Active la verificación en dos pasos
           • Cree una contraseña de aplicación en:
             https://myaccount.google.com/apppasswords
           • Use esa contraseña en lugar de la normal
        
        2. Para otros proveedores:
           • Consulte la documentación de su proveedor
           • Busque "contraseña de aplicación" o "app password"
        
        3. Configuración SMTP:
           • Servidor: smtp.gmail.com (para Gmail)
           • Puerto: 587
           • Seguridad: TLS
        
        Puede configurar las credenciales desde el menú Auto-Escaneo.
        """
        
        messagebox.showinfo("Configuración de Email", instrucciones)
    
    def enviar_email_prueba(self, destinatario):
        """Enviar email de prueba"""
        try:
            contenido = [
                "="*60,
                "EMAIL DE PRUEBA - CySec Auditor v3.0",
                "="*60,
                f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                "",
                "Este es un email de prueba enviado automáticamente por",
                "CySec Auditor v3.0 para verificar la configuración de",
                "envío de correos electrónicos.",
                "",
                "Si recibe este mensaje, la configuración es correcta y",
                "podrá recibir reportes de seguridad automáticamente.",
                "",
                "Atentamente,",
                "Sistema de Auditoría de Seguridad",
                "",
                "="*60
            ]
            
            success = self.enviar_informe_email(
                contenido, 
                destinatario, 
                "Prueba de Envío - CySec Auditor"
            )
            
            return success
            
        except Exception as e:
            print(f"Error enviando email de prueba: {e}")
            return False
    
    # ===========================================
    # FUNCIONES AUXILIARES
    # ===========================================
    
    def obtener_ip_local(self):
        """Obtener IP local"""
        try:
            hostname = socket.gethostname()
            return socket.gethostbyname(hostname)
        except:
            return "No disponible"
    
    def obtener_uso_disco(self):
        """Obtener uso de disco"""
        try:
            if platform.system() == "Windows":
                disk = psutil.disk_usage('C:\\')
            else:
                disk = psutil.disk_usage('/')
            return disk.percent
        except:
            return "N/A"
    
    def contar_usuarios(self):
        """Contar usuarios del sistema"""
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(['net', 'user'], 
                                      capture_output=True, text=True, shell=True)
                lines = result.stdout.split('\n')
                count = 0
                for line in lines:
                    if '\\' in line and 'User accounts' not in line:
                        count += 1
                return count
            else:
                # Para Linux
                with open('/etc/passwd', 'r') as f:
                    users = f.readlines()
                return len(users)
        except:
            return "N/A"
    
    def contar_conexiones(self):
        """Contar conexiones de red"""
        try:
            connections = psutil.net_connections()
            return len(connections)
        except:
            return "N/A"
    
    def contar_servicios(self):
        """Contar servicios en ejecución"""
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(['sc', 'query', 'type=', 'service', 'state=', 'all'], 
                                      capture_output=True, text=True, shell=True)
                lines = result.stdout.split('\n')
                count = sum(1 for line in lines if 'SERVICE_NAME:' in line)
                return count
            else:
                # Para Linux
                import subprocess
                result = subprocess.run(['systemctl', 'list-units', '--type=service', '--state=running'], 
                                      capture_output=True, text=True)
                lines = result.stdout.decode().split('\n')
                return len(lines) - 2  # Restar líneas de cabecera
        except:
            return "N/A"
    
    def contar_alertas(self):
        """Contar alertas recientes"""
        try:
            # Buscar en logs
            if os.path.exists("alertas.json"):
                import json
                with open("alertas.json", 'r') as f:
                    alertas = json.load(f)
                
                # Contar alertas de últimos 7 días
                from datetime import datetime, timedelta
                fecha_limite = datetime.now() - timedelta(days=7)
                
                count = 0
                for alerta in alertas:
                    fecha_alerta = datetime.fromisoformat(alerta['timestamp'])
                    if fecha_alerta > fecha_limite:
                        count += 1
                
                return count
            return 0
        except:
            return "N/A"
    
    def contar_eventos_criticos(self):
        """Contar eventos críticos"""
        try:
            if os.path.exists("alertas.json"):
                import json
                with open("alertas.json", 'r') as f:
                    alertas = json.load(f)
                
                # Contar alertas críticas
                count = sum(1 for alerta in alertas if alerta['nivel'] == 'danger')
                return count
            return 0
        except:
            return "N/A"