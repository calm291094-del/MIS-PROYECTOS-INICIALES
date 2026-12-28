"""
AGENTE SEGI - Especialista Profesional en Seguridad Informática
Reporta al CEO_Agent y al usuario root como superiores.

Capacidades de planificación y análisis basadas en el Plan de Seguridad de la UPSI.
Puede delegar tareas complejas a ADMI para su ejecución.
"""
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from agency_agents.base_agent import BaseAgent
from agency_agents.admi_agent import AdmiAgent

@dataclass
class TareaPlanificada:
    """Una tarea que Segi delega a Admi como parte de un plan"""
    id: str
    nombre: str
    detalle_orden: Dict
    responsable: str = "Admi"
    estado: str = "pendiente"
    fecha_asignacion: datetime = field(default_factory=datetime.now)
    fecha_completada: Optional[datetime] = None
    resultado: Optional[Dict] = None

class SegiAgent(BaseAgent):
    def __init__(self, admi_agent: AdmiAgent = None):
        personality = {
            "nombre": "Segi",
            "rol": "Especialista Profesional en Seguridad Informática",
            "rasgos": ["meticuloso", "analítico", "legal", "proactivo", "supervisor"]
        }
        super().__init__(name="Segi", role="Especialista en Seguridad Informática", personality=personality)
        self.keywords = ["seguridad", "seguridad informática", "virus", "auditoría", "incidente", "plan", "normativa", "riesgo", "vulnerabilidad"]
        self.admi = admi_agent
        self.planes_activos: List[TareaPlanificada] = []
        self.historial_informes: List[Dict] = []
        self._bienvenida()

    def _bienvenida(self):
        if self.admi:
            print(f"🔒 SEGI inicializado - Experto en Seguridad Informática con '{self.admi.name}' como aliado ejecutor")
        else:
            print(f"🔒 SEGI inicializado - Modo autónomo (sin Admi)")

    async def planificar_auditoria_general(self) -> str:
        """
        Genera un plan completo de auditoría delegando tareas a Admi.
        Retorna un informe detallado para CEO o root.
        """
        # Limpiar planes anteriores
        self.planes_activos = []
        resultados = []

        # Verificar si Admi está disponible
        if not self.admi:
            return "❌ No se puede realizar auditoría: Agente ADMI no disponible"

        # 1. Orden a Admi: explorar la red
        orden_explorar = {"comando": "explorar_red"}
        tarea1 = TareaPlanificada("SEGI-001", "Exploración de red", orden_explorar)
        self.planes_activos.append(tarea1)
        res1 = await self.admi.ejecutar_orden(orden_explorar)
        tarea1.resultado = res1
        tarea1.estado = "completada"
        tarea1.fecha_completada = datetime.now()
        resultados.append(res1)

        # 2. Orden a Admi: inventario completo
        orden_inventario = {"comando": "inventario_completo"}
        tarea2 = TareaPlanificada("SEGI-002", "Inventario completo de equipos", orden_inventario)
        self.planes_activos.append(tarea2)
        res2 = await self.admi.ejecutar_orden(orden_inventario)
        tarea2.resultado = res2
        tarea2.estado = "completada"
        tarea2.fecha_completada = datetime.now()
        resultados.append(res2)

        # 3. Orden a Admi: revisar estado del antivirus en equipos críticos
        equipos_criticos = ["172.16.0.33", "172.16.0.20", "172.16.0.27"] 
        for ip in equipos_criticos:
            orden_antivirus = {"comando": "revisar_estado_antivirus", "ip": ip}
            tarea = TareaPlanificada(f"SEGI-AV-{ip}", f"Revisar antivirus en {ip}", orden_antivirus)
            self.planes_activos.append(tarea)
            res = await self.admi.ejecutar_orden(orden_antivirus)
            tarea.resultado = res
            tarea.estado = "completada"
            tarea.fecha_completada = datetime.now()
            resultados.append(res)

        # 4. Orden a Admi: revisar equipo de contabilidad para detectar cambios
        orden_revision = {"comando": "revisar_equipo", "ip": "172.16.0.50"}
        tarea_revision = TareaPlanificada("SEGI-003", "Revisión detallada de equipo de Contabilidad", orden_revision)
        self.planes_activos.append(tarea_revision)
        res_revision = await self.admi.ejecutar_orden(orden_revision)
        tarea_revision.resultado = res_revision
        tarea_revision.estado = "completada"
        tarea_revision.fecha_completada = datetime.now()
        resultados.append(res_revision)

        # 5. Generar informe consolidado con base legal
        informe = self._generar_informe_auditoria(resultados)
        self.historial_informes.append(informe)
        return informe

    def _generar_informe_auditoria(self, resultados: List[Dict]) -> Dict:
        """
        Genera un informe estructurado con base legal para presentar al CEO.
        """
        total_tareas = len(resultados)
        exitosas = sum(1 for r in resultados if r.get('exito', False))
        fallidas = total_tareas - exitosas

        # Extraer información relevante de resultados
        cambios_detectados = None
        for res in resultados:
            if res.get('detalles') and 'cambios_detectados' in res['detalles']:
                cambios_detectados = res['detalles']['cambios_detectados']
                break

        informe = {
            "tipo": "AUDITORIA_GENERAL",
            "fecha_emision": datetime.now().isoformat(),
            "responsable": self.name,
            "ejecutor": self.admi.name if self.admi else "No disponible",
            "total_tareas": total_tareas,
            "tareas_exitosas": exitosas,
            "tareas_fallidas": fallidas,
            "cambios_detectados": cambios_detectados,
            "base_legal": [
                "Resolución 128/2019 del MINCOM - Art.36 (funciones del Administrador de Red)",
                "Resolución 128/2019 del MINCOM - Art.48 (reporte de incidentes a OSRI)",
                "Decreto-Ley 360/2019 - Art.66 (protección antivirus)",
                "Resolución 126/2019 - Art.4 inciso b (inventario actualizado de infraestructura)",
                "Decreto-Ley 370/2018 - Art.1 (desarrollo de las TIC con seguridad requerida)"
            ],
            "recomendaciones": self._generar_recomendaciones(resultados)
        }
        return informe

    def _generar_recomendaciones(self, resultados: List[Dict]) -> List[str]:
        recomendaciones = []
        for res in resultados:
            if res.get('detalles'):
                detalles = res['detalles']
                if isinstance(detalles, dict):
                    if 'estado_antivirus' in detalles and detalles.get('estado_antivirus') == "desactualizado":
                        recomendaciones.append(f"⚠️ Antivirus desactualizado en equipo {detalles.get('ip', 'desconocido')}. Aplicar Art.66 Dec.360/2019.")
                    if 'cambios_detectados' in detalles and detalles['cambios_detectados'].get('cambios_hardware'):
                        cambios = detalles['cambios_detectados']['cambios_hardware']
                        recomendaciones.append(f"⚠️ Cambios no autorizados en hardware: {len(cambios)} componente(s) modificado(s). Aplicar Art.26 Res.128/2019.")
        if not recomendaciones:
            recomendaciones.append("✅ No se detectaron anomalías críticas. Continuar con las tareas programadas del plan de seguridad.")
        return recomendaciones

    async def generar_reporte_estado(self) -> str:
        """Genera un reporte de estado general para el CEO o root"""
        if not self.admi:
            return "❌ No se puede obtener estado: Agente ADMI no disponible"

        orden_inventario = {"comando": "inventario_completo"}
        resultado = await self.admi.ejecutar_orden(orden_inventario)

        if not resultado.get('exito', False):
            return "❌ Error obteniendo estado general"

        inventario = resultado.get('detalles', {}).get('inventario', [])
        total_equipos = len(inventario)
        equipos_sin_antivirus = sum(1 for eq in inventario if eq.get('estado_antivirus') != "actualizado")

        reporte = f"""
╔═══════════════════════════════════════════════════════════╗
║ 🔒 INFORME DE SEGURIDAD - SEGI                            ║
║ Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}                       ║
╠═══════════════════════════════════════════════════════════╣
║ ESTADO GENERAL DE LA ENTIDAD                              ║
║  • Equipos en inventario: {total_equipos}                                   ║
║  • Equipos con antivirus OK: {total_equipos - equipos_sin_antivirus} / {total_equipos}                               ║
╠═══════════════════════════════════════════════════════════╣
║ BASE LEGAL APLICABLE                                      ║
║  • Res.128/2019 Art.36: Funciones del Administrador de Red  ║
║  • Dec.360/2019 Art.66: Mantener sistemas antivirus actualizados ║
║  • Res.126/2019 Art.4: Mantener inventario actualizado de infraestructura ║
╠═══════════════════════════════════════════════════════════╣
║ RECOMENDACIONES                                           ║
║  • Aplicar actualizaciones de antivirus donde se detecten fallos ║
║  • Mantener el inventario de equipos con sus direcciones MAC ║
╚═══════════════════════════════════════════════════════════╝
"""
        return reporte

    async def process_message(self, message: str, user_id: str = None) -> str:
        msg_lower = message.lower()
        # El usuario root tiene acceso completo
        # El CEO también puede ordenar, pero eso se maneja en ceo_agent.py
        
        if "auditar todo" in msg_lower or "planificar auditoría" in msg_lower:
            resultado = await self.planificar_auditoria_general()
            # Formatear resultado para mostrar al usuario
            return self._formatear_informe(resultado)
        elif "reporte estado" in msg_lower or "estado general" in msg_lower:
            return await self.generar_reporte_estado()
        elif "revisar equipo" in msg_lower:
            ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', msg_lower)
            if ip_match and self.admi:
                ip = ip_match.group(1)
                orden = {"comando": "revisar_equipo", "ip": ip}
                res = await self.admi.ejecutar_orden(orden)
                return f"🔍 Revisión equipo {ip}:\n{res.get('salida', 'Sin información')}"
            else:
                return "Indique IP del equipo a revisar o asegúrese de que ADMI esté disponible"
        elif "plan revision" in msg_lower:
            # Implementar plan de revisiones periódicas
            return self._plan_revision_mensual()
        else:
            return self._help()

    # ============ MÉTODO REQUERIDO POR BaseAgent ============
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Implementación requerida por BaseAgent"""
        user_id = context.get("user_id") if context else None
        return await self.process_message(task, user_id)

    def _formatear_informe(self, informe: Dict) -> str:
        """Formatea el informe como texto para mostrar al usuario"""
        texto = f"""
╔══════════════════════════════════════════════════════════════════╗
║ 📋 INFORME DE AUDITORÍA - {informe['tipo']}                               ║
║ Emitido por: {informe['responsable']}                                        ║
║ Ejecutado por: {informe['ejecutor']}                                         ║
║ Fecha: {informe['fecha_emision']}                                        ║
╠══════════════════════════════════════════════════════════════════╣
║ RESUMEN DE EJECUCIÓN                                            ║
║  • Tareas totales: {informe['total_tareas']}                                           ║
║  • Exitosas: {informe['tareas_exitosas']}                                               ║
║  • Fallidas: {informe['tareas_fallidas']}                                               ║
╠══════════════════════════════════════════════════════════════════╣
║ BASE LEGAL APLICABLE                                            ║
"""
        for legal in informe['base_legal']:
            texto += f"║  → {legal:<58} ║\n"

        texto += f"""
╠══════════════════════════════════════════════════════════════════╣
║ CAMBIOS DETECTADOS                                              ║
"""
        if informe.get('cambios_detectados'):
            cambios = informe['cambios_detectados']
            if cambios.get('cambios_hardware'):
                for cambio in cambios['cambios_hardware']:
                    texto += f"║  ⚠️ Hardware: {cambio['tipo']} - {cambio.get('actual_modelo', 'modelo cambiado')} ║\n"
        else:
            texto += "║  ✅ Sin cambios significativos detectados                     ║\n"

        texto += f"""
╠══════════════════════════════════════════════════════════════════╣
║ RECOMENDACIONES                                                 ║
"""
        for rec in informe.get('recomendaciones', []):
            texto += f"║  • {rec[:56]:<56} ║\n"

        texto += """
╚══════════════════════════════════════════════════════════════════╝
"""
        return texto

    def _plan_revision_mensual(self) -> str:
        """Genera el plan de revisiones mensuales basado en la normativa"""
        return """
📅 PLAN DE REVISIONES MENSUALES - SEGI

Basado en Res.126/2019 Art.4 (monitoreo físico con registros trimestrales):

✅ Semana 1: 
   • Revisión de antivirus en equipos críticos
   • Verificación de respaldos

✅ Semana 2:
   • Auditoría de logs de eventos
   • Revisión de equipos de contabilidad (dominio de mayor riesgo)

✅ Semana 3:
   • Verificación de software instalado vs. software autorizado
   • Detección de cambios en hardware

✅ Semana 4:
   • Reporte consolidado al CEO y root
   • Actualización del plan según hallazgos

Base legal: Art.36 Res.128/2019, Art.66 Dec.360/2019, Art.4 Res.126/2019
"""

    def _help(self):
        return """
🔒 SEGI - Especialista en Seguridad Informática

Comandos disponibles:

📊 **Auditoría y Estado**:
• `auditar todo` - Ejecuta auditoría completa delegando tareas a ADMI
• `reporte estado` - Muestra estado general de la entidad
• `plan revision` - Muestra el plan de revisiones mensuales

🔍 **Análisis Específico**:
• `revisar equipo <IP>` - Analiza un equipo y detecta cambios

⚖️ **Normativa**:
• Pregúntame sobre la Res.128/2019, Dec.360/2019, etc.

Ejemplos:
- `@Segi auditar todo`
- `@Segi revisar equipo 172.16.0.33`
"""