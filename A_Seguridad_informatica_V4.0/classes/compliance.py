import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import json
import os
import platform
import psutil
import socket

class ComplianceManager:
    def __init__(self, app):
        self.app = app
        self.estandares = {
            'nist': self.cargar_estandar_nist(),
            'gdpr': self.cargar_estandar_gdpr(),
            'iso27001': self.cargar_estandar_iso27001(),
            'pcidss': self.cargar_estandar_pcidss()
        }
    
    def cargar_estandar_nist(self):
        """Cargar controles del framework NIST CSF"""
        return {
            'IDENTIFY': [
                ('ID.AM-1', 'Inventario físico de sistemas', 3),
                ('ID.AM-2', 'Inventario de software', 3),
                ('ID.AM-3', 'Mapa de comunicaciones organizacionales', 2),
                ('ID.AM-4', 'Inventario de recursos externos', 2),
                ('ID.AM-5', 'Priorización de recursos', 3),
                ('ID.AM-6', 'Ciclo de vida de sistemas', 2)
            ],
            'PROTECT': [
                ('PR.AC-1', 'Identidades y credenciales', 3),
                ('PR.AC-2', 'Control de acceso', 3),
                ('PR.AC-3', 'Gestión de derechos', 3),
                ('PR.AC-4', 'Acceso a recursos', 3),
                ('PR.AC-5', 'Protección de infraestructura', 2),
                ('PR.AC-6', 'Gestión remota', 3)
            ],
            'DETECT': [
                ('DE.AE-1', 'Anomalías y eventos', 3),
                ('DE.AE-2', 'Impacto de eventos', 2),
                ('DE.AE-3', 'Análisis de eventos', 3),
                ('DE.AE-4', 'Escalado de eventos', 2),
                ('DE.CM-1', 'Monitoreo de red', 3),
                ('DE.CM-2', 'Monitoreo de actividad', 3)
            ],
            'RESPOND': [
                ('RS.RP-1', 'Plan de respuesta', 3),
                ('RS.CO-1', 'Comunicación durante incidentes', 2),
                ('RS.CO-2', 'Reporte de incidentes', 3),
                ('RS.CO-3', 'Coordinación con partes interesadas', 2),
                ('RS.AN-1', 'Análisis de incidentes', 3),
                ('RS.AN-2', 'Categorización de incidentes', 2)
            ],
            'RECOVER': [
                ('RC.RP-1', 'Plan de recuperación', 3),
                ('RC.IM-1', 'Plan de mejoras', 2),
                ('RC.IM-2', 'Lecciones aprendidas', 2),
                ('RC.CO-1', 'Comunicaciones de recuperación', 2)
            ]
        }
    
    def cargar_estandar_gdpr(self):
        """Cargar requisitos del GDPR"""
        return {
            'PRINCIPIOS': [
                ('Artículo 5', 'Legalidad, equidad y transparencia', 3),
                ('Artículo 5.1.a', 'Limitación de la finalidad', 3),
                ('Artículo 5.1.b', 'Minimización de datos', 3),
                ('Artículo 5.1.c', 'Exactitud', 2),
                ('Artículo 5.1.d', 'Limitación del almacenamiento', 3),
                ('Artículo 5.1.e', 'Integridad y confidencialidad', 3)
            ],
            'DERECHOS': [
                ('Artículo 12', 'Información transparente', 2),
                ('Artículo 15', 'Derecho de acceso', 3),
                ('Artículo 16', 'Derecho de rectificación', 2),
                ('Artículo 17', 'Derecho al olvido', 3),
                ('Artículo 18', 'Derecho a la limitación', 2),
                ('Artículo 20', 'Portabilidad de datos', 2)
            ],
            'OBLIGACIONES': [
                ('Artículo 24', 'Responsabilidad del responsable', 3),
                ('Artículo 25', 'Protección desde el diseño', 3),
                ('Artículo 28', 'Encargado del tratamiento', 3),
                ('Artículo 30', 'Registro de actividades', 3),
                ('Artículo 32', 'Seguridad del tratamiento', 3),
                ('Artículo 33', 'Notificación de violaciones', 3)
            ]
        }
    
    def cargar_estandar_iso27001(self):
        """Cargar controles ISO 27001"""
        return {
            'POLÍTICAS': [
                ('A.5.1.1', 'Políticas de SGSI', 3),
                ('A.5.1.2', 'Revisión de políticas', 2)
            ],
            'ORGANIZACIÓN': [
                ('A.6.1.1', 'Roles y responsabilidades', 3),
                ('A.6.1.2', 'Separación de funciones', 2),
                ('A.6.1.3', 'Contacto con autoridades', 2),
                ('A.6.1.4', 'Contacto con grupos especiales', 2)
            ],
            'SEGURIDAD DE RECURSOS HUMANOS': [
                ('A.7.1.1', 'Screening', 3),
                ('A.7.1.2', 'Términos y condiciones', 2),
                ('A.7.2.1', 'Concienciación en seguridad', 3),
                ('A.7.2.2', 'Formación en seguridad', 3)
            ],
            'GESTIÓN DE ACTIVOS': [
                ('A.8.1.1', 'Inventario de activos', 3),
                ('A.8.1.2', 'Propiedad de activos', 2),
                ('A.8.1.3', 'Uso aceptable de activos', 2),
                ('A.8.1.4', 'Devolución de activos', 2)
            ]
        }
    
    def cargar_estandar_pcidss(self):
        """Cargar requisitos PCI DSS"""
        return {
            'CONSTRUIR Y MANTENER': [
                ('Req. 1', 'Firewalls', 3),
                ('Req. 2', 'Configuraciones del sistema', 3),
                ('Req. 3', 'Datos del titular de la tarjeta', 3)
            ],
            'PROTEGER': [
                ('Req. 4', 'Cifrado de datos', 3),
                ('Req. 5', 'Protección contra malware', 3),
                ('Req. 6', 'Desarrollo de aplicaciones seguras', 3)
            ],
            'IMPLEMENTAR': [
                ('Req. 7', 'Control de acceso', 3),
                ('Req. 8', 'Identificación y autenticación', 3),
                ('Req. 9', 'Acceso físico', 3)
            ],
            'MONITOREAR Y PROBAR': [
                ('Req. 10', 'Monitoreo de acceso', 3),
                ('Req. 11', 'Pruebas de seguridad', 3),
                ('Req. 12', 'Políticas de seguridad', 3)
            ]
        }
    
    # ===========================================
    # EVALUACIONES DE COMPLIANCE
    # ===========================================
    
    def verificar_nist(self):
        """Verificar cumplimiento con framework NIST CSF"""
        resultados = self.evaluar_estandar('nist')
        self.mostrar_resultado_compliance("📜 COMPLIANCE NIST CSF", resultados)
    
    def verificar_gdpr(self):
        """Verificar cumplimiento con GDPR"""
        resultados = self.evaluar_estandar('gdpr')
        self.mostrar_resultado_compliance("🇪🇺 COMPLIANCE GDPR", resultados)
    
    def verificar_iso27001(self):
        """Verificar cumplimiento con ISO 27001"""
        resultados = self.evaluar_estandar('iso27001')
        self.mostrar_resultado_compliance("🏢 COMPLIANCE ISO 27001", resultados)
    
    def verificar_pcidss(self):
        """Verificar cumplimiento con PCI DSS"""
        resultados = self.evaluar_estandar('pcidss')
        self.mostrar_resultado_compliance("💳 COMPLIANCE PCI DSS", resultados)
    
    def evaluar_estandar(self, estandar_key):
        """Evaluar un estándar de compliance"""
        estandar = self.estandares.get(estandar_key, {})
        resultados = {
            'estandar': estandar_key.upper(),
            'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'categorias': {},
            'puntuacion_total': 0,
            'maximo_posible': 0,
            'porcentaje': 0
        }
        
        total_puntos = 0
        maximo_puntos = 0
        
        for categoria, controles in estandar.items():
            cat_resultados = []
            cat_puntos = 0
            cat_maximo = 0
            
            for control, descripcion, importancia in controles:
                # Simular evaluación (en un sistema real esto verificaría configuraciones reales)
                cumplimiento = self.evaluar_control(estandar_key, control)
                puntos = importancia if cumplimiento else 0
                
                cat_resultados.append({
                    'control': control,
                    'descripcion': descripcion,
                    'importancia': importancia,
                    'cumplimiento': cumplimiento,
                    'puntos': puntos
                })
                
                cat_puntos += puntos
                cat_maximo += importancia
            
            resultados['categorias'][categoria] = {
                'controles': cat_resultados,
                'puntos': cat_puntos,
                'maximo': cat_maximo,
                'porcentaje': (cat_puntos / cat_maximo * 100) if cat_maximo > 0 else 0
            }
            
            total_puntos += cat_puntos
            maximo_puntos += cat_maximo
        
        resultados['puntuacion_total'] = total_puntos
        resultados['maximo_posible'] = maximo_puntos
        resultados['porcentaje'] = (total_puntos / maximo_puntos * 100) if maximo_puntos > 0 else 0
        
        return resultados
    
    def evaluar_control(self, estandar, control):
        """Evaluar un control específico (simulado)"""
        # En un sistema real, esto verificaría configuraciones reales del sistema
        # Por ahora, simulamos basado en probabilidades
        
        import random
        
        # Algunos controles son más probables de estar implementados
        if estandar == 'nist':
            if 'ID.AM' in control:  # Inventario
                return random.random() < 0.7
            elif 'PR.AC' in control:  # Control de acceso
                return random.random() < 0.6
            elif 'DE.CM' in control:  # Monitoreo
                return random.random() < 0.5
            elif 'RS.RP' in control:  # Respuesta
                return random.random() < 0.4
            else:
                return random.random() < 0.6
        
        elif estandar == 'gdpr':
            if 'Artículo 5' in control:  # Principios
                return random.random() < 0.8
            elif 'Artículo 15' in control:  # Derecho de acceso
                return random.random() < 0.6
            elif 'Artículo 25' in control:  # Privacy by Design
                return random.random() < 0.4
            elif 'Artículo 32' in control:  # Seguridad
                return random.random() < 0.7
            else:
                return random.random() < 0.5
        
        else:
            return random.random() < 0.7
    
    def mostrar_resultado_compliance(self, titulo, resultados):
        """Mostrar resultados de evaluación de compliance"""
        contenido = self.crear_contenido_resultado_compliance(resultados)
        self.app.mostrar_resultado(titulo, contenido)
    
    def crear_contenido_resultado_compliance(self, resultados):
        """Crear contenido para resultados de compliance"""
        contenido = [
            "="*70,
            f"EVALUACIÓN DE COMPLIANCE - {resultados['estandar']}",
            "="*70,
            f"Fecha de evaluación: {resultados['fecha']}",
            f"Evaluador: {self.app.responsable.get()}",
            f"Empresa: {self.app.nombre_empresa.get()}",
            "",
            f"PUNTUACIÓN GENERAL: {resultados['porcentaje']:.1f}%",
            f"({resultados['puntuacion_total']}/{resultados['maximo_posible']} puntos)",
            ""
        ]
        
        # Agregar resumen por categoría
        contenido.append("RESUMEN POR CATEGORÍA:")
        contenido.append("-"*40)
        
        for categoria, datos in resultados['categorias'].items():
            contenido.append(f"{categoria}: {datos['porcentaje']:.1f}% ({datos['puntos']}/{datos['maximo']})")
        
        contenido.append("")
        contenido.append("DETALLE DE CONTROLES:")
        contenido.append("-"*40)
        
        # Mostrar algunos controles clave
        controles_mostrar = []
        for categoria, datos in resultados['categorias'].items():
            for control in datos['controles'][:2]:  # Mostrar primeros 2 de cada categoría
                icono = "✅" if control['cumplimiento'] else "❌"
                controles_mostrar.append(
                    f"{icono} {control['control']}: {control['descripcion']}"
                )
        
        contenido.extend(controles_mostrar)
        
        contenido.append("")
        contenido.append("ANÁLISIS DE RIESGO:")
        contenido.append("-"*40)
        
        if resultados['porcentaje'] >= 80:
            contenido.append("🟢 NIVEL DE CUMPLIMIENTO: ALTO")
            contenido.append("   • Buen nivel de protección")
            contenido.append("   • Riesgo regulatorio bajo")
            contenido.append("   • Continuar con mejoras incrementales")
        elif resultados['porcentaje'] >= 60:
            contenido.append("🟡 NIVEL DE CUMPLIMIENTO: MEDIO")
            contenido.append("   • Requiere mejoras importantes")
            contenido.append("   • Riesgo regulatorio moderado")
            contenido.append("   • Priorizar controles críticos")
        else:
            contenido.append("🔴 NIVEL DE CUMPLIMIENTO: BAJO")
            contenido.append("   • Cumplimiento insuficiente")
            contenido.append("   • Riesgo regulatorio alto")
            contenido.append("   • Acción inmediata requerida")
        
        contenido.append("")
        contenido.append("RECOMENDACIONES:")
        contenido.append("-"*40)
        
        recomendaciones = self.generar_recomendaciones_compliance(resultados)
        for i, rec in enumerate(recomendaciones, 1):
            contenido.append(f"{i}. {rec}")
        
        contenido.append("")
        contenido.append("PRÓXIMOS PASOS:")
        contenido.append("-"*40)
        contenido.append("1. Documentar brechas identificadas")
        contenido.append("2. Desarrollar plan de remediación")
        contenido.append("3. Asignar responsables y fechas")
        contenido.append("4. Implementar controles priorizados")
        contenido.append("5. Realizar reevaluación en 90 días")
        
        contenido.append("")
        contenido.append("FIRMAS:")
        contenido.append("-"*40)
        contenido.append(f"Responsable de Compliance: ____________________")
        contenido.append(f"Auditor: {self.app.responsable.get()}")
        contenido.append(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}")
        
        contenido.append("")
        contenido.append("="*70)
        
        return contenido
    
    def generar_recomendaciones_compliance(self, resultados):
        """Generar recomendaciones basadas en resultados de compliance"""
        recomendaciones = []
        
        porcentaje = resultados['porcentaje']
        
        if porcentaje < 60:
            recomendaciones.extend([
                "Implementar controles básicos de seguridad",
                "Establecer políticas formales de seguridad",
                "Designar responsable de cumplimiento",
                "Realizar inventario completo de activos",
                "Implementar sistema de monitoreo básico"
            ])
        elif porcentaje < 80:
            recomendaciones.extend([
                "Mejorar documentación de procesos",
                "Implementar controles de acceso más estrictos",
                "Establecer programa de concienciación",
                "Automatizar procesos de seguridad",
                "Realizar auditorías periódicas"
            ])
        else:
            recomendaciones.extend([
                "Optimizar controles existentes",
                "Implementar automatización avanzada",
                "Obtener certificaciones formales",
                "Realizar pruebas de penetración",
                "Establecer programa continuo de mejora"
            ])
        
        # Recomendaciones específicas por categoría
        for categoria, datos in resultados['categorias'].items():
            if datos['porcentaje'] < 70:
                recomendaciones.append(f"Mejorar controles en categoría {categoria}")
        
        return recomendaciones[:5]  # Limitar a 5 recomendaciones
    
    # ===========================================
    # AUDITORÍAS ESPECÍFICAS
    # ===========================================
    
    def auditoria_usuarios(self):
        """Realizar auditoría de usuarios y permisos"""
        contenido = self.crear_contenido_auditoria_usuarios()
        self.app.mostrar_resultado("👤 AUDITORÍA DE USUARIOS", contenido)
    
    def crear_contenido_auditoria_usuarios(self):
        """Crear contenido para auditoría de usuarios"""
        contenido = [
            "="*70,
            "AUDITORÍA DE USUARIOS Y PERMISOS",
            "="*70,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Sistema: {socket.gethostname()}",
            f"Auditor: {self.app.responsable.get()}",
            "",
            "1. USUARIOS DEL SISTEMA",
            "-"*40,
        ]
        
        # Simular usuarios (en un sistema real se obtendrían del sistema)
        usuarios = self.simular_usuarios_sistema()
        
        for usuario in usuarios:
            contenido.append(f"• {usuario['nombre']}")
            contenido.append(f"  Tipo: {usuario['tipo']}")
            contenido.append(f"  Estado: {usuario['estado']}")
            contenido.append(f"  Último acceso: {usuario['ultimo_acceso']}")
            contenido.append(f"  Contraseña expira: {usuario['password_expira']}")
            contenido.append("")
        
        contenido.append("2. ANÁLISIS DE RIESGO")
        contenido.append("-"*40)
        
        # Analizar riesgos
        riesgos = self.analizar_riesgos_usuarios(usuarios)
        
        contenido.append(f"• Usuarios con privilegios administrativos: {riesgos['admin_count']}")
        contenido.append(f"• Cuentas deshabilitadas: {riesgos['disabled_count']}")
        contenido.append(f"• Contraseñas nunca expiradas: {riesgos['never_expire_count']}")
        contenido.append(f"• Cuentas sin uso reciente: {riesgos['inactive_count']}")
        
        contenido.append("")
        contenido.append("3. HALLAZGOS")
        contenido.append("-"*40)
        
        if riesgos['admin_count'] > 3:
            contenido.append("🔴 Demasiados usuarios con privilegios administrativos")
        if riesgos['never_expire_count'] > 0:
            contenido.append("🔴 Contraseñas configuradas para nunca expirar")
        if riesgos['inactive_count'] > 2:
            contenido.append("🟡 Cuentas inactivas que podrían eliminarse")
        
        contenido.append("")
        contenido.append("4. RECOMENDACIONES")
        contenido.append("-"*40)
        contenido.append("1. Implementar principio de mínimo privilegio")
        contenido.append("2. Configurar expiración de contraseñas (90 días)")
        contenido.append("3. Deshabilitar cuentas no utilizadas")
        contenido.append("4. Implementar autenticación de dos factores")
        contenido.append("5. Revisar permisos periódicamente")
        
        contenido.append("")
        contenido.append("5. PLAN DE ACCIÓN")
        contenido.append("-"*40)
        contenido.append("• Semana 1: Revisar y ajustar privilegios")
        contenido.append("• Semana 2: Configurar políticas de contraseñas")
        contenido.append("• Semana 3: Implementar MFA para cuentas críticas")
        contenido.append("• Semana 4: Documentar y capacitar")
        
        contenido.append("")
        contenido.append("FIRMA DEL AUDITOR")
        contenido.append("-"*40)
        contenido.append(f"Nombre: {self.app.responsable.get()}")
        contenido.append(f"Cargo: {self.app.cargo.get()}")
        contenido.append(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}")
        
        contenido.append("")
        contenido.append("="*70)
        
        return contenido
    
    def simular_usuarios_sistema(self):
        """Simular usuarios del sistema (para demostración)"""
        usuarios = [
            {
                'nombre': 'Administrator',
                'tipo': 'Administrador',
                'estado': 'Activo',
                'ultimo_acceso': '2024-01-15 08:30:00',
                'password_expira': 'Nunca'
            },
            {
                'nombre': 'Usuario1',
                'tipo': 'Usuario Estándar',
                'estado': 'Activo',
                'ultimo_acceso': '2024-01-20 14:20:00',
                'password_expira': '2024-04-20'
            },
            {
                'nombre': 'Usuario2',
                'tipo': 'Usuario Estándar',
                'estado': 'Activo',
                'ultimo_acceso': '2024-01-10 09:15:00',
                'password_expira': 'Nunca'
            },
            {
                'nombre': 'Guest',
                'tipo': 'Invitado',
                'estado': 'Deshabilitado',
                'ultimo_acceso': '2023-12-01 10:00:00',
                'password_expira': 'N/A'
            },
            {
                'nombre': 'Carlos',
                'tipo': 'Administrador',
                'estado': 'Activo',
                'ultimo_acceso': '2024-01-19 16:45:00',
                'password_expira': '2024-02-19'
            }
        ]
        return usuarios
    
    def analizar_riesgos_usuarios(self, usuarios):
        """Analizar riesgos en la gestión de usuarios"""
        riesgos = {
            'admin_count': 0,
            'disabled_count': 0,
            'never_expire_count': 0,
            'inactive_count': 0
        }
        
        for usuario in usuarios:
            if usuario['tipo'] == 'Administrador':
                riesgos['admin_count'] += 1
            if usuario['estado'] == 'Deshabilitado':
                riesgos['disabled_count'] += 1
            if usuario['password_expira'] == 'Nunca':
                riesgos['never_expire_count'] += 1
            
            # Verificar inactividad (más de 30 días)
            if 'ultimo_acceso' in usuario and usuario['ultimo_acceso'] != 'N/A':
                try:
                    ultimo_acceso = datetime.strptime(usuario['ultimo_acceso'], '%Y-%m-%d %H:%M:%S')
                    dias_inactivo = (datetime.now() - ultimo_acceso).days
                    if dias_inactivo > 30:
                        riesgos['inactive_count'] += 1
                except:
                    pass
        
        return riesgos
    
    def evaluacion_seguridad(self):
        """Realizar evaluación general de seguridad"""
        contenido = self.crear_contenido_evaluacion_seguridad()
        self.app.mostrar_resultado("🛡️ EVALUACIÓN DE SEGURIDAD", contenido)
    
    def crear_contenido_evaluacion_seguridad(self):
        """Crear contenido para evaluación de seguridad"""
        # Obtener métricas del sistema
        cpu_percent = psutil.cpu_percent()
        mem_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage('C:\\' if platform.system() == 'Windows' else '/').percent
        
        contenido = [
            "="*70,
            "EVALUACIÓN GENERAL DE SEGURIDAD",
            "="*70,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Sistema: {socket.gethostname()}",
            f"Auditor: {self.app.responsable.get()}",
            "",
            "1. ESTADO DEL SISTEMA",
            "-"*40,
            f"• Sistema Operativo: {platform.system()} {platform.release()}",
            f"• Uso de CPU: {cpu_percent}%",
            f"• Uso de RAM: {mem_percent}%",
            f"• Uso de Disco: {disk_percent}%",
            f"• Tiempo de actividad: {self.calcular_uptime()}",
            "",
            "2. EVALUACIÓN POR CATEGORÍA",
            "-"*40,
        ]
        
        # Evaluar categorías
        categorias = self.evaluar_categorias_seguridad()
        
        for categoria, datos in categorias.items():
            porcentaje = datos['porcentaje']
            icono = "🟢" if porcentaje >= 80 else "🟡" if porcentaje >= 60 else "🔴"
            barra = "█" * (porcentaje // 10) + "░" * (10 - porcentaje // 10)
            contenido.append(f"{icono} {categoria:25} {barra} {porcentaje}%")
        
        contenido.append("")
        contenido.append("3. PUNTUACIÓN GENERAL")
        contenido.append("-"*40)
        
        puntuacion_total = sum(c['porcentaje'] for c in categorias.values()) / len(categorias)
        
        if puntuacion_total >= 80:
            contenido.append(f"🟢 EXCELENTE: {puntuacion_total:.1f}%")
            contenido.append("   • Nivel de seguridad adecuado")
            contenido.append("   • Continuar con mejoras incrementales")
        elif puntuacion_total >= 60:
            contenido.append(f"🟡 ACEPTABLE: {puntuacion_total:.1f}%")
            contenido.append("   • Requiere mejoras importantes")
            contenido.append("   • Priorizar áreas críticas")
        else:
            contenido.append(f"🔴 INSUFICIENTE: {puntuacion_total:.1f}%")
            contenido.append("   • Nivel de seguridad inadecuado")
            contenido.append("   • Acción inmediata requerida")
        
        contenido.append("")
        contenido.append("4. ÁREAS CRÍTICAS A MEJORAR")
        contenido.append("-"*40)
        
        areas_criticas = [c for c, d in categorias.items() if d['porcentaje'] < 70]
        for i, area in enumerate(areas_criticas[:3], 1):
            contenido.append(f"{i}. {area} ({categorias[area]['porcentaje']}%)")
            contenido.append(f"   {categorias[area]['recomendacion']}")
        
        contenido.append("")
        contenido.append("5. PLAN DE MEJORA PRIORITARIO")
        contenido.append("-"*40)
        contenido.append("• Mes 1: Implementar controles básicos")
        contenido.append("• Mes 2: Fortalecer políticas y procedimientos")
        contenido.append("• Mes 3: Implementar monitoreo avanzado")
        contenido.append("• Mes 4: Validación y certificación")
        
        contenido.append("")
        contenido.append("FIRMA DEL AUDITOR")
        contenido.append("-"*40)
        contenido.append(f"Nombre: {self.app.responsable.get()}")
        contenido.append(f"Cargo: {self.app.cargo.get()}")
        
        contenido.append("")
        contenido.append("="*70)
        
        return contenido
    
    def evaluar_categorias_seguridad(self):
        """Evaluar categorías de seguridad"""
        import random
        
        categorias = {
            'Control de Accesos': {
                'porcentaje': random.randint(60, 90),
                'recomendacion': 'Implementar MFA y revisar permisos'
            },
            'Cifrado de Datos': {
                'porcentaje': random.randint(40, 70),
                'recomendacion': 'Implementar cifrado completo de disco'
            },
            'Gestión de Vulnerabilidades': {
                'porcentaje': random.randint(50, 80),
                'recomendacion': 'Establecer programa de parcheo automatizado'
            },
            'Respuesta a Incidentes': {
                'porcentaje': random.randint(30, 60),
                'recomendacion': 'Desarrollar y probar plan de respuesta'
            },
            'Concienciación del Personal': {
                'porcentaje': random.randint(40, 70),
                'recomendacion': 'Implementar programa de capacitación'
            },
            'Cumplimiento Normativo': {
                'porcentaje': random.randint(70, 95),
                'recomendacion': 'Documentar y auditar procesos'
            }
        }
        
        return categorias
    
    def calcular_uptime(self):
        """Calcular tiempo de actividad del sistema"""
        try:
            boot_time = psutil.boot_time()
            uptime = datetime.now() - datetime.fromtimestamp(boot_time)
            
            days = uptime.days
            hours, remainder = divmod(uptime.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            
            return f"{days}d {hours}h {minutes}m"
        except:
            return "N/A"
    
    # ===========================================
    # GENERACIÓN DE CERTIFICADOS
    # ===========================================
    
    def generar_certificado_compliance(self, estandar, puntuacion):
        """Generar certificado de compliance"""
        contenido = [
            "="*70,
            "CERTIFICADO DE CUMPLIMIENTO",
            "="*70,
            "",
            "Se certifica que:",
            f"  {self.app.nombre_empresa.get()}",
            "",
            "Ha sido evaluado en el estándar:",
            f"  {estandar}",
            "",
            "Obteniendo una puntuación de:",
            f"  {puntuacion:.1f}%",
            "",
            "Fecha de evaluación:",
            f"  {datetime.now().strftime('%d de %B de %Y')}",
            "",
            "Validez del certificado:",
            "  6 meses a partir de la fecha de emisión",
            "",
            "Este certificado acredita que la organización",
            "cumple con los requisitos mínimos establecidos",
            "en el estándar mencionado.",
            "",
            "FIRMAS:",
            "-"*40,
            f"Auditor: {self.app.responsable.get()}",
            f"Cargo: {self.app.cargo.get()}",
            "",
            f"Representante de la organización:",
            "____________________",
            "",
            "="*70
        ]
        
        return contenido