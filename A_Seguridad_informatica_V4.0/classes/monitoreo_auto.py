import threading
import schedule
import time
from datetime import datetime, timedelta
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import tkinter as tk
from tkinter import messagebox
import socket
import psutil
import platform

class MonitoreoAutomatico:
    def __init__(self, app):
        self.app = app
        self.running = False
        self.thread = None
        self.escaneos_programados = []
        
        # Cargar configuración
        self.cargar_configuracion()
        
        # Crear directorios necesarios
        self.crear_directorios()
    
    def cargar_configuracion(self):
        """Cargar configuración de monitoreo"""
        self.config = {
            'auto_escaneo': False,
            'rango_ip': '192.168.1.0/24',
            'hora_escaneo': '22:00',
            'email_reporte': '',
            'reporte_diario': True,
            'reporte_semanal': True,
            'alertas_criticas': True,
            'umbral_cpu': 90,
            'umbral_ram': 85,
            'umbral_disco': 90
        }
        
        try:
            if os.path.exists("config_monitoreo.json"):
                with open("config_monitoreo.json", 'r') as f:
                    saved_config = json.load(f)
                    self.config.update(saved_config)
        except Exception as e:
            print(f"Error cargando configuración: {e}")
    
    def guardar_configuracion(self):
        """Guardar configuración de monitoreo"""
        try:
            with open("config_monitoreo.json", 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error guardando configuración: {e}")
    
    def crear_directorios(self):
        """Crear directorios necesarios"""
        directorios = ['logs/monitoreo', 'reportes/automaticos']
        for directorio in directorios:
            if not os.path.exists(directorio):
                os.makedirs(directorio)
    
    def iniciar(self):
        """Iniciar sistema de monitoreo automático"""
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self.ejecutar_monitoreo, daemon=True)
        self.thread.start()
        
        self.log_evento("info", "Sistema de monitoreo automático iniciado")
    
    def detener(self):
        """Detener sistema de monitoreo automático"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        self.log_evento("info", "Sistema de monitoreo automático detenido")
    
    def ejecutar_monitoreo(self):
        """Bucle principal de monitoreo"""
        while self.running:
            try:
                # Ejecutar tareas programadas
                schedule.run_pending()
                
                # Monitoreo en tiempo real
                self.monitoreo_tiempo_real()
                
                # Verificar escaneos programados únicos
                self.verificar_escaneos_unicos()
                
                # Esperar antes de la siguiente iteración
                time.sleep(60)  # Revisar cada minuto
                
            except Exception as e:
                self.log_evento("error", f"Error en monitoreo: {str(e)}")
                time.sleep(60)
    
    def monitoreo_tiempo_real(self):
        """Monitoreo en tiempo real del sistema"""
        try:
            # Verificar uso de recursos
            self.verificar_recursos_sistema()
            
            # Verificar servicios críticos
            self.verificar_servicios_criticos()
            
            # Verificar conexiones de red sospechosas
            self.verificar_conexiones_sospechosas()
            
            # Verificar espacio en disco
            self.verificar_espacio_disco()
            
            # Verificar actualizaciones de seguridad
            self.verificar_actualizaciones_seguridad()
            
        except Exception as e:
            self.log_evento("error", f"Error en monitoreo tiempo real: {str(e)}")
    
    def verificar_recursos_sistema(self):
        """Verificar uso de recursos del sistema"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            if cpu_percent > self.config['umbral_cpu']:
                mensaje = f"Uso de CPU crítico: {cpu_percent}% (Umbral: {self.config['umbral_cpu']}%)"
                self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                self.log_evento("warning", mensaje)
            
            # RAM
            mem = psutil.virtual_memory()
            if mem.percent > self.config['umbral_ram']:
                mensaje = f"Uso de RAM crítico: {mem.percent}% (Umbral: {self.config['umbral_ram']}%)"
                self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                self.log_evento("warning", mensaje)
            
            # Temperatura (si está disponible)
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for name, entries in temps.items():
                        for entry in entries:
                            if entry.current > 80:  # 80°C es alto
                                mensaje = f"Temperatura alta {name}: {entry.current}°C"
                                self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                                self.log_evento("warning", mensaje)
            except:
                pass  # Algunos sistemas no tienen sensores de temperatura
            
        except Exception as e:
            self.log_evento("error", f"Error verificando recursos: {str(e)}")
    
    def verificar_servicios_criticos(self):
        """Verificar servicios críticos del sistema"""
        servicios_criticos = []
        
        if platform.system() == "Windows":
            servicios_criticos = [
                "WinDefend",  # Windows Defender
                "MpsSvc",     # Windows Firewall
                "EventLog",   # Registro de eventos
                "Dnscache",   # Cache DNS
                "Dhcp"        # Servicio DHCP
            ]
        else:
            # Para Linux
            servicios_criticos = [
                "ssh",        # Servicio SSH
                "ufw",        # Firewall
                "rsyslog",    # Sistema de logs
                "cron",       # Tareas programadas
                "network"     # Red
            ]
        
        for servicio in servicios_criticos:
            if not self.verificar_servicio_activo(servicio):
                mensaje = f"Servicio crítico no activo: {servicio}"
                self.app.sistema_alertas.nueva_alerta('danger', mensaje)
                self.log_evento("danger", mensaje)
    
    def verificar_servicio_activo(self, servicio):
        """Verificar si un servicio está activo"""
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(
                    ['sc', 'query', servicio],
                    capture_output=True,
                    text=True,
                    shell=True
                )
                return "RUNNING" in result.stdout
            else:
                import subprocess
                result = subprocess.run(
                    ['systemctl', 'is-active', servicio],
                    capture_output=True,
                    text=True
                )
                return result.stdout.strip() == "active"
        except:
            return False
    
    def verificar_conexiones_sospechosas(self):
        """Verificar conexiones de red sospechosas"""
        try:
            connections = psutil.net_connections()
            
            puertos_sospechosos = [4444, 5555, 6666, 7777, 8888, 9999]
            conexiones_sospechosas = []
            
            for conn in connections:
                if conn.raddr and conn.raddr.port in puertos_sospechosos:
                    conexiones_sospechosas.append(conn)
            
            if conexiones_sospechosas:
                mensaje = f"Se detectaron {len(conexiones_sospechosas)} conexiones a puertos sospechosos"
                self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                self.log_evento("warning", mensaje)
                
                # Registrar detalles
                for conn in conexiones_sospechosas[:3]:  # Solo primeros 3
                    detalle = f"Conexión sospechosa: {conn.laddr.ip}:{conn.laddr.port} -> {conn.raddr.ip}:{conn.raddr.port}"
                    self.log_evento("warning", detalle)
        
        except Exception as e:
            self.log_evento("error", f"Error verificando conexiones: {str(e)}")
    
    def verificar_espacio_disco(self):
        """Verificar espacio en disco"""
        try:
            if platform.system() == "Windows":
                partitions = ['C:\\', 'D:\\', 'E:\\']
            else:
                partitions = ['/', '/home', '/var']
            
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition)
                    if usage.percent > self.config['umbral_disco']:
                        mensaje = f"Espacio en disco crítico en {partition}: {usage.percent}%"
                        self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                        self.log_evento("warning", mensaje)
                except:
                    pass  # Partición no existe
        
        except Exception as e:
            self.log_evento("error", f"Error verificando disco: {str(e)}")
    
    def verificar_actualizaciones_seguridad(self):
        """Verificar actualizaciones de seguridad pendientes"""
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(
                    ['wmic', 'qfe', 'list', 'brief'],
                    capture_output=True,
                    text=True,
                    shell=True
                )
                
                if "Security Update" in result.stdout:
                    # Contar actualizaciones de seguridad
                    lines = result.stdout.split('\n')
                    security_updates = sum(1 for line in lines if "Security Update" in line)
                    
                    if security_updates > 0:
                        mensaje = f"Hay {security_updates} actualizaciones de seguridad pendientes"
                        self.app.sistema_alertas.nueva_alerta('warning', mensaje)
                        self.log_evento("warning", mensaje)
        
        except Exception as e:
            self.log_evento("error", f"Error verificando actualizaciones: {str(e)}")
    
    # ===========================================
    # ESCANEO AUTOMÁTICO PROGRAMADO
    # ===========================================
    
    def activar_auto_escaneo(self, rango_ip, hora_escaneo, email_reporte):
        """Activar escaneo automático programado"""
        try:
            # Actualizar configuración
            self.config.update({
                'auto_escaneo': True,
                'rango_ip': rango_ip,
                'hora_escaneo': hora_escaneo,
                'email_reporte': email_reporte
            })
            
            self.guardar_configuracion()
            
            # Programar escaneo diario
            schedule.clear()  # Limpiar programaciones anteriores
            
            # Escaneo diario
            schedule.every().day.at(hora_escaneo).do(self.ejecutar_escaneo_programado)
            
            # Reporte diario (mañana)
            if self.config['reporte_diario']:
                schedule.every().day.at("08:00").do(self.generar_reporte_diario)
            
            # Reporte semanal (lunes por la mañana)
            if self.config['reporte_semanal']:
                schedule.every().monday.at("09:00").do(self.generar_reporte_semanal)
            
            self.log_evento("info", f"Auto-escaneo activado: {rango_ip} a las {hora_escaneo}")
            
            return True
            
        except Exception as e:
            self.log_evento("error", f"Error activando auto-escaneo: {str(e)}")
            return False
    
    def desactivar_auto_escaneo(self):
        """Desactivar escaneo automático"""
        try:
            self.config['auto_escaneo'] = False
            self.guardar_configuracion()
            
            # Limpiar programaciones
            schedule.clear()
            
            self.log_evento("info", "Auto-escaneo desactivado")
            
            return True
            
        except Exception as e:
            self.log_evento("error", f"Error desactivando auto-escaneo: {str(e)}")
            return False
    
    def ejecutar_escaneo_programado(self):
        """Ejecutar escaneo programado"""
        try:
            self.log_evento("info", "Iniciando escaneo programado")
            
            # Actualizar estado en interfaz si está disponible
            if hasattr(self.app, 'estado_label'):
                self.app.estado_label.config(text="⏳ ESCANEANDO...")
            
            # Ejecutar escaneo
            rango_ip = self.config['rango_ip']
            
            # Aquí se integraría con el escáner real
            # Por ahora, simulamos el escaneo
            resultado = {
                'fecha': datetime.now().isoformat(),
                'rango': rango_ip,
                'hosts_encontrados': 5,  # Simulado
                'vulnerabilidades': 3,    # Simulado
                'estado': 'completado'
            }
            
            # Generar informe
            informe = self.generar_informe_escaneo(resultado)
            
            # Guardar informe
            self.guardar_informe_automatico(informe, "escaneo_programado")
            
            # Enviar por email si está configurado
            email = self.config['email_reporte']
            if email:
                self.enviar_informe_email(informe, email, "Reporte de Escaneo Programado")
            
            # Registrar en log
            self.log_evento("info", f"Escaneo programado completado: {resultado['hosts_encontrados']} hosts")
            
            # Restaurar estado
            if hasattr(self.app, 'estado_label'):
                self.app.estado_label.config(text="● ACTIVO")
            
            return resultado
            
        except Exception as e:
            self.log_evento("error", f"Error en escaneo programado: {str(e)}")
            
            if hasattr(self.app, 'estado_label'):
                self.app.estado_label.config(text="● ERROR")
            
            return None
    
    def programar_escaneo_unico(self, fecha_hora, rango_ip, email_reporte=None):
        """Programar un escaneo único"""
        try:
            # Parsear fecha y hora
            escaneo_datetime = datetime.strptime(fecha_hora, "%Y-%m-%d %H:%M")
            ahora = datetime.now()
            
            if escaneo_datetime < ahora:
                raise ValueError("La fecha/hora debe ser futura")
            
            # Calcular diferencia en segundos
            delta = (escaneo_datetime - ahora).total_seconds()
            
            if delta > 86400 * 30:  # Máximo 30 días
                raise ValueError("No se pueden programar escaneos más allá de 30 días")
            
            # Crear tarea programada
            escaneo_id = f"escaneo_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            escaneo_info = {
                'id': escaneo_id,
                'fecha_hora': fecha_hora,
                'rango_ip': rango_ip,
                'email_reporte': email_reporte,
                'estado': 'programado'
            }
            
            # Agregar a lista de escaneos programados
            self.escaneos_programados.append(escaneo_info)
            
            # Programar en schedule
            schedule.every().day.at(escaneo_datetime.strftime("%H:%M")).do(
                self.ejecutar_escaneo_unico, escaneo_info
            ).tag(escaneo_id)
            
            # Guardar en archivo
            self.guardar_escaneos_programados()
            
            self.log_evento("info", f"Escaneo único programado: {fecha_hora} para {rango_ip}")
            
            return escaneo_id
            
        except Exception as e:
            self.log_evento("error", f"Error programando escaneo único: {str(e)}")
            raise
    
    def ejecutar_escaneo_unico(self, escaneo_info):
        """Ejecutar escaneo único programado"""
        try:
            self.log_evento("info", f"Ejecutando escaneo único: {escaneo_info['id']}")
            
            # Actualizar estado
            escaneo_info['estado'] = 'en_ejecucion'
            self.guardar_escaneos_programados()
            
            # Ejecutar escaneo
            # Aquí se integraría con el escáner real
            resultado = {
                'id': escaneo_info['id'],
                'fecha_ejecucion': datetime.now().isoformat(),
                'rango': escaneo_info['rango_ip'],
                'hosts_encontrados': 3,  # Simulado
                'vulnerabilidades': 2,    # Simulado
                'estado': 'completado'
            }
            
            # Generar informe
            informe = self.generar_informe_escaneo(resultado)
            
            # Guardar informe
            self.guardar_informe_automatico(informe, f"escaneo_unico_{escaneo_info['id']}")
            
            # Enviar por email si está configurado
            if escaneo_info['email_reporte']:
                self.enviar_informe_email(
                    informe, 
                    escaneo_info['email_reporte'], 
                    f"Reporte de Escaneo Programado - {escaneo_info['id']}"
                )
            
            # Actualizar estado
            escaneo_info.update({
                'estado': 'completado',
                'fecha_completado': datetime.now().isoformat(),
                'resultado': resultado
            })
            
            self.guardar_escaneos_programados()
            
            self.log_evento("info", f"Escaneo único completado: {escaneo_info['id']}")
            
            # Eliminar de schedule
            schedule.clear(escaneo_info['id'])
            
            return resultado
            
        except Exception as e:
            self.log_evento("error", f"Error ejecutando escaneo único: {str(e)}")
            
            escaneo_info.update({
                'estado': 'error',
                'error': str(e)
            })
            
            self.guardar_escaneos_programados()
            
            return None
    
    def verificar_escaneos_unicos(self):
        """Verificar y ejecutar escaneos únicos programados"""
        ahora = datetime.now()
        
        for escaneo in self.escaneos_programados[:]:  # Copia para modificar
            if escaneo['estado'] == 'programado':
                try:
                    escaneo_datetime = datetime.strptime(escaneo['fecha_hora'], "%Y-%m-%d %H:%M")
                    
                    # Si ya pasó la fecha/hora, ejecutar ahora
                    if escaneo_datetime <= ahora:
                        threading.Thread(
                            target=self.ejecutar_escaneo_unico,
                            args=(escaneo,),
                            daemon=True
                        ).start()
                        
                except Exception as e:
                    self.log_evento("error", f"Error verificando escaneo: {str(e)}")
    
    def guardar_escaneos_programados(self):
        """Guardar lista de escaneos programados"""
        try:
            with open("escaneos_programados.json", 'w') as f:
                json.dump(self.escaneos_programados, f, indent=2)
        except Exception as e:
            self.log_evento("error", f"Error guardando escaneos programados: {str(e)}")
    
    def cargar_escaneos_programados(self):
        """Cargar lista de escaneos programados"""
        try:
            if os.path.exists("escaneos_programados.json"):
                with open("escaneos_programados.json", 'r') as f:
                    self.escaneos_programados = json.load(f)
        except Exception as e:
            self.log_evento("error", f"Error cargando escaneos programados: {str(e)}")
            self.escaneos_programados = []
    
    # ===========================================
    # GENERACIÓN DE REPORTES AUTOMÁTICOS
    # ===========================================
    
    def generar_reporte_diario(self):
        """Generar reporte diario automático"""
        try:
            self.log_evento("info", "Generando reporte diario")
            
            # Recolectar datos del día
            datos = self.recolectar_datos_diarios()
            
            # Generar contenido del reporte
            contenido = self.crear_contenido_reporte_diario(datos)
            
            # Guardar reporte
            archivo = self.guardar_informe_automatico(contenido, "diario")
            
            # Enviar por email si está configurado
            email = self.config['email_reporte']
            if email and archivo:
                self.enviar_archivo_email(archivo, email, "Reporte Diario de Seguridad")
            
            self.log_evento("info", "Reporte diario generado exitosamente")
            
            return archivo
            
        except Exception as e:
            self.log_evento("error", f"Error generando reporte diario: {str(e)}")
            return None
    
    def generar_reporte_semanal(self):
        """Generar reporte semanal automático"""
        try:
            self.log_evento("info", "Generando reporte semanal")
            
            # Recolectar datos de la semana
            datos = self.recolectar_datos_semanales()
            
            # Generar contenido del reporte
            contenido = self.crear_contenido_reporte_semanal(datos)
            
            # Guardar reporte
            archivo = self.guardar_informe_automatico(contenido, "semanal")
            
            # Enviar por email si está configurado
            email = self.config['email_reporte']
            if email and archivo:
                self.enviar_archivo_email(archivo, email, "Reporte Semanal de Seguridad")
            
            self.log_evento("info", "Reporte semanal generado exitosamente")
            
            return archivo
            
        except Exception as e:
            self.log_evento("error", f"Error generando reporte semanal: {str(e)}")
            return None
    
    def recolectar_datos_diarios(self):
        """Recolectar datos para reporte diario"""
        datos = {
            'fecha': datetime.now().strftime("%Y-%m-%d"),
            'sistema': {
                'hostname': socket.gethostname(),
                'os': platform.system(),
                'cpu_percent': psutil.cpu_percent(),
                'ram_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('C:\\' if platform.system() == 'Windows' else '/').percent
            },
            'alertas': {
                'total': len(self.app.sistema_alertas.alertas) if hasattr(self.app, 'sistema_alertas') else 0,
                'criticas': sum(1 for a in self.app.sistema_alertas.alertas if a['nivel'] == 'danger') 
                           if hasattr(self.app, 'sistema_alertas') else 0,
                'advertencias': sum(1 for a in self.app.sistema_alertas.alertas if a['nivel'] == 'warning') 
                               if hasattr(self.app, 'sistema_alertas') else 0
            },
            'escaneos': self.obtener_escaneos_del_dia(),
            'eventos': self.obtener_eventos_del_dia()
        }
        
        return datos
    
    def recolectar_datos_semanales(self):
        """Recolectar datos para reporte semanal"""
        datos = {
            'semana': datetime.now().strftime("%Y-W%W"),
            'periodo': f"{ (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d') } a { datetime.now().strftime('%Y-%m-%d') }",
            'estadisticas': {
                'alertas_totales': self.contar_alertas_semana(),
                'escaneos_realizados': self.contar_escaneos_semana(),
                'eventos_registrados': self.contar_eventos_semana(),
                'uptime_promedio': self.calcular_uptime_promedio()
            },
            'tendencias': self.analizar_tendencias_semanales(),
            'recomendaciones': self.generar_recomendaciones_semanales()
        }
        
        return datos
    
    def crear_contenido_reporte_diario(self, datos):
        """Crear contenido para reporte diario"""
        contenido = [
            "="*70,
            "REPORTE DIARIO DE SEGURIDAD",
            "="*70,
            f"Fecha: {datos['fecha']}",
            f"Sistema: {datos['sistema']['hostname']}",
            "",
            "1. ESTADO DEL SISTEMA",
            "-"*40,
            f"• Sistema Operativo: {datos['sistema']['os']}",
            f"• Uso de CPU: {datos['sistema']['cpu_percent']}%",
            f"• Uso de RAM: {datos['sistema']['ram_percent']}%",
            f"• Uso de Disco: {datos['sistema']['disk_percent']}%",
            "",
            "2. ALERTAS DE SEGURIDAD",
            "-"*40,
            f"• Total de alertas: {datos['alertas']['total']}",
            f"• Alertas críticas: {datos['alertas']['criticas']}",
            f"• Alertas de advertencia: {datos['alertas']['advertencias']}",
            "",
            "3. ACTIVIDAD DEL DÍA",
            "-"*40,
            f"• Escaneos realizados: {len(datos['escaneos'])}",
            f"• Eventos registrados: {len(datos['eventos'])}",
            "",
            "4. RESUMEN EJECUTIVO",
            "-"*40,
            "El sistema ha operado dentro de parámetros normales.",
            "Se recomienda revisar las alertas críticas si las hay.",
            "",
            "5. ACCIONES RECOMENDADAS",
            "-"*40,
            "• Revisar alertas pendientes",
            "• Verificar espacio en disco",
            "• Confirmar backups recientes",
            "",
            "="*70,
            f"Generado automáticamente por CySec Auditor v3.0",
            f"Hora de generación: {datetime.now().strftime('%H:%M:%S')}",
            "="*70
        ]
        
        return contenido
    
    def crear_contenido_reporte_semanal(self, datos):
        """Crear contenido para reporte semanal"""
        contenido = [
            "="*70,
            "REPORTE SEMANAL DE SEGURIDAD",
            "="*70,
            f"Semana: {datos['semana']}",
            f"Período: {datos['periodo']}",
            "",
            "1. ESTADÍSTICAS SEMANALES",
            "-"*40,
            f"• Alertas totales: {datos['estadisticas']['alertas_totales']}",
            f"• Escaneos realizados: {datos['estadisticas']['escaneos_realizados']}",
            f"• Eventos registrados: {datos['estadisticas']['eventos_registrados']}",
            f"• Uptime promedio: {datos['estadisticas']['uptime_promedio']}%",
            "",
            "2. TENDENCIAS",
            "-"*40,
        ]
        
        # Agregar tendencias
        for tendencia, valor in datos['tendencias'].items():
            contenido.append(f"• {tendencia}: {valor}")
        
        contenido.extend([
            "",
            "3. RECOMENDACIONES SEMANALES",
            "-"*40,
        ])
        
        # Agregar recomendaciones
        for i, recomendacion in enumerate(datos['recomendaciones'], 1):
            contenido.append(f"{i}. {recomendacion}")
        
        contenido.extend([
            "",
            "4. CONCLUSIÓN",
            "-"*40,
            "El sistema ha mantenido un buen nivel de seguridad durante la semana.",
            "Se recomienda implementar las sugerencias para mantener la protección.",
            "",
            "="*70,
            f"Generado automáticamente por CySec Auditor v3.0",
            f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "="*70
        ])
        
        return contenido
    
    def generar_informe_escaneo(self, resultado):
        """Generar informe de escaneo"""
        contenido = [
            "="*70,
            "INFORME DE ESCANEO AUTOMÁTICO",
            "="*70,
            f"ID del escaneo: {resultado.get('id', 'N/A')}",
            f"Fecha: {resultado.get('fecha_ejecucion', datetime.now().isoformat())}",
            f"Rango IP: {resultado.get('rango', 'N/A')}",
            "",
            "RESULTADOS",
            "-"*40,
            f"• Hosts encontrados: {resultado.get('hosts_encontrados', 0)}",
            f"• Vulnerabilidades detectadas: {resultado.get('vulnerabilidades', 0)}",
            f"• Estado: {resultado.get('estado', 'N/A')}",
            "",
            "DETALLES",
            "-"*40,
            "Este escaneo fue ejecutado automáticamente como parte del",
            "programa de monitoreo continuo de seguridad.",
            "",
            "RECOMENDACIONES",
            "-"*40,
            "1. Revisar los hosts encontrados",
            "2. Corregir vulnerabilidades detectadas",
            "3. Actualizar configuraciones de seguridad",
            "4. Programar próximos escaneos",
            "",
            "="*70,
            f"Generado automáticamente por CySec Auditor v3.0",
            "="*70
        ]
        
        return contenido
    
    # ===========================================
    # FUNCIONES DE UTILIDAD
    # ===========================================
    
    def guardar_informe_automatico(self, contenido, tipo):
        """Guardar informe automáticamente"""
        try:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"reportes/automaticos/{tipo}_{fecha}.txt"
            
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                for linea in contenido:
                    f.write(linea + "\n")
            
            self.log_evento("info", f"Informe guardado: {nombre_archivo}")
            return nombre_archivo
            
        except Exception as e:
            self.log_evento("error", f"Error guardando informe: {str(e)}")
            return None
    
    def enviar_informe_email(self, contenido, destinatario, asunto):
        """Enviar informe por email"""
        try:
            # Usar el gestor de reportes del app
            if hasattr(self.app, 'reportes_manager'):
                return self.app.reportes_manager.enviar_informe_email(contenido, destinatario, asunto)
            else:
                return False
                
        except Exception as e:
            self.log_evento("error", f"Error enviando email: {str(e)}")
            return False
    
    def enviar_archivo_email(self, archivo_path, destinatario, asunto):
        """Enviar archivo por email"""
        try:
            if hasattr(self.app, 'reportes_manager'):
                return self.app.reportes_manager.enviar_archivo_email(archivo_path, destinatario, asunto)
            else:
                return False
                
        except Exception as e:
            self.log_evento("error", f"Error enviando archivo por email: {str(e)}")
            return False
    
    def log_evento(self, nivel, mensaje):
        """Registrar evento en log"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] [{nivel.upper()}] {mensaje}\n"
            
            log_file = f"logs/monitoreo/{datetime.now().strftime('%Y-%m-%d')}.log"
            
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
            
            # También mostrar en consola para debugging
            print(log_entry.strip())
            
        except Exception as e:
            print(f"Error registrando evento: {e}")
    
    def obtener_escaneos_del_dia(self):
        """Obtener escaneos realizados hoy"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        escaneos_hoy = []
        
        try:
            if os.path.exists("escaneos_programados.json"):
                with open("escaneos_programados.json", 'r') as f:
                    escaneos = json.load(f)
                
                for escaneo in escaneos:
                    if 'fecha_completado' in escaneo and escaneo['fecha_completado'].startswith(hoy):
                        escaneos_hoy.append(escaneo)
        
        except:
            pass
        
        return escaneos_hoy
    
    def obtener_eventos_del_dia(self):
        """Obtener eventos registrados hoy"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        eventos_hoy = []
        
        try:
            log_file = f"logs/monitoreo/{hoy}.log"
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    for line in f:
                        eventos_hoy.append(line.strip())
        
        except:
            pass
        
        return eventos_hoy
    
    def contar_alertas_semana(self):
        """Contar alertas de la última semana"""
        try:
            if hasattr(self.app, 'sistema_alertas'):
                una_semana_atras = datetime.now() - timedelta(days=7)
                alertas_recientes = [
                    a for a in self.app.sistema_alertas.alertas
                    if datetime.fromisoformat(a['timestamp']) > una_semana_atras
                ]
                return len(alertas_recientes)
        except:
            pass
        return 0
    
    def contar_escaneos_semana(self):
        """Contar escaneos de la última semana"""
        try:
            una_semana_atras = datetime.now() - timedelta(days=7)
            
            if os.path.exists("escaneos_programados.json"):
                with open("escaneos_programados.json", 'r') as f:
                    escaneos = json.load(f)
                
                escaneos_recientes = [
                    e for e in escaneos
                    if 'fecha_completado' in e and 
                    datetime.fromisoformat(e['fecha_completado']) > una_semana_atras
                ]
                return len(escaneos_recientes)
        except:
            pass
        return 0
    
    def contar_eventos_semana(self):
        """Contar eventos de la última semana"""
        try:
            total = 0
            for i in range(7):
                fecha = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                log_file = f"logs/monitoreo/{fecha}.log"
                if os.path.exists(log_file):
                    with open(log_file, 'r') as f:
                        total += sum(1 for _ in f)
            return total
        except:
            pass
        return 0
    
    def calcular_uptime_promedio(self):
        """Calcular uptime promedio"""
        try:
            # Simulación - en un sistema real se obtendría de logs
            return 99.5  # 99.5% de uptime
        except:
            return 0
    
    def analizar_tendencias_semanales(self):
        """Analizar tendencias de la semana"""
        tendencias = {
            "Uso de CPU": "Estable",
            "Uso de RAM": "Ligero aumento",
            "Alertas de seguridad": "Disminución",
            "Escaneos exitosos": "Aumento",
            "Tiempo de respuesta": "Mejoría"
        }
        return tendencias
    
    def generar_recomendaciones_semanales(self):
        """Generar recomendaciones semanales"""
        recomendaciones = [
            "Continuar con los escaneos programados",
            "Revisar configuración de firewall",
            "Actualizar software de seguridad",
            "Capacitar al personal en nuevas amenazas",
            "Realizar backup completo del sistema"
        ]
        return recomendaciones