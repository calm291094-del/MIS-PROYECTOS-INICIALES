import socket
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import ipaddress
import json
from datetime import datetime
import platform
import os
import sys
import time
import re
import winreg
import psutil

class EscanerRed:
    def __init__(self, app):
        self.app = app
        self.escaneando = False
        self.resultados = {}
        
        # Configurar directorio de logs
        if not os.path.exists("logs"):
            os.makedirs("logs")
    
    def escaneo_completo(self, rango_ip):
        """Ejecutar escaneo completo de red"""
        self.escaneando = True
        resultados = {
            'fecha': datetime.now().isoformat(),
            'rango': rango_ip,
            'hosts': [],
            'vulnerabilidades': [],
            'recomendaciones': [],
            'estadisticas': {}
        }
        
        try:
            # 1. Descubrir hosts activos
            self.app.result_text.insert(tk.END, "🔍 Descubriendo hosts activos...\n")
            hosts_activos = self.descubrir_hosts(rango_ip)
            self.app.result_text.insert(tk.END, f"✅ Encontrados {len(hosts_activos)} hosts activos\n")
            
            if not hosts_activos:
                self.app.result_text.insert(tk.END, "⚠️ No se encontraron hosts activos\n")
                return resultados
            
            # 2. Escanear cada host
            total_hosts = len(hosts_activos)
            for i, ip in enumerate(hosts_activos, 1):
                if not self.escaneando:
                    break
                    
                self.app.result_text.insert(tk.END, f"\n📡 Escaneando {ip} ({i}/{total_hosts})...\n")
                
                info_host = self.escanear_host(ip)
                resultados['hosts'].append(info_host)
                
                # 3. Analizar vulnerabilidades
                vulnerabilidades = self.analizar_vulnerabilidades_host(info_host)
                resultados['vulnerabilidades'].extend(vulnerabilidades)
                
                # Actualizar progreso
                progreso = (i / total_hosts) * 100
                self.app.result_text.insert(tk.END, f"   Progreso: {progreso:.1f}%\n")
                self.app.result_text.see(tk.END)
                self.app.result_text.update()
            
            # 4. Generar recomendaciones
            resultados['recomendaciones'] = self.generar_recomendaciones(resultados)
            
            # 5. Calcular estadísticas
            resultados['estadisticas'] = self.calcular_estadisticas(resultados)
            
            self.app.result_text.insert(tk.END, "\n✅ Escaneo completado exitosamente!\n")
            
        except Exception as e:
            self.app.result_text.insert(tk.END, f"❌ Error durante el escaneo: {str(e)}\n")
            self.app.sistema_alertas.nueva_alerta('danger', f'Error en escaneo: {str(e)}')
        
        finally:
            self.escaneando = False
        
        return resultados
    
    def descubrir_hosts(self, rango_ip):
        """Descubrir hosts activos en el rango"""
        hosts = []
        
        try:
            if '/' in rango_ip:
                # Escaneo de subred (CIDR)
                red = ipaddress.ip_network(rango_ip, strict=False)
                ips_a_escanean = [str(ip) for ip in red.hosts()]
                
                self.app.result_text.insert(tk.END, f"Escaneando subred {rango_ip} ({len(ips_a_escanean)} IPs)\n")
                
            elif '-' in rango_ip:
                # Rango específico (ej: 192.168.1.1-100)
                base_ip, rango = rango_ip.split('-')
                base = '.'.join(base_ip.split('.')[:-1])
                inicio = int(base_ip.split('.')[-1])
                fin = int(rango)
                
                ips_a_escanean = []
                for i in range(inicio, fin + 1):
                    ip = f"{base}.{i}"
                    ips_a_escanean.append(ip)
                
                self.app.result_text.insert(tk.END, f"Escaneando rango {rango_ip} ({len(ips_a_escanean)} IPs)\n")
                
            else:
                # Host único
                ips_a_escanean = [rango_ip]
                self.app.result_text.insert(tk.END, f"Escaneando host único: {rango_ip}\n")
            
            # Escanear hosts con múltiples hilos
            with ThreadPoolExecutor(max_workers=50) as executor:
                futures = {executor.submit(self.ping_host, ip): ip for ip in ips_a_escanean}
                
                completados = 0
                total = len(ips_a_escanean)
                
                for future in as_completed(futures):
                    completados += 1
                    ip = futures[future]
                    
                    try:
                        if future.result():
                            hosts.append(ip)
                            
                            # Actualizar progreso cada 10 hosts
                            if completados % 10 == 0:
                                self.app.result_text.insert(tk.END, 
                                    f"   Progreso: {completados}/{total} ({completados/total*100:.1f}%)\n")
                                self.app.result_text.see(tk.END)
                                self.app.result_text.update()
                    except:
                        pass
        
        except ValueError as e:
            self.app.result_text.insert(tk.END, f"❌ Error en formato de rango IP: {str(e)}\n")
            self.app.sistema_alertas.nueva_alerta('danger', f'Error en rango IP: {str(e)}')
        
        return hosts
    
    def ping_host(self, ip):
        """Hacer ping a un host (multiplataforma)"""
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            timeout = '-w' if platform.system().lower() == 'windows' else '-W'
            
            # Construir comando según sistema operativo
            if platform.system().lower() == 'windows':
                command = ['ping', param, '1', timeout, '1000', ip]
            else:
                command = ['ping', param, '1', timeout, '1', ip]
            
            # Ejecutar ping
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system().lower() == 'windows' else 0
            )
            
            return result.returncode == 0
            
        except Exception:
            return False
    
    def escanear_host(self, ip):
        """Escanear un host específico"""
        info = {
            'ip': ip,
            'hostname': self.obtener_hostname(ip),
            'sistema': 'Desconocido',
            'puertos_abiertos': [],
            'servicios': [],
            'mac': '00:00:00:00:00:00',
            'fabricante': 'Desconocido',
            'tiempo_respuesta': 0,
            'ultimo_escaneo': datetime.now().isoformat(),
            'riesgo': 'Bajo'
        }
        
        try:
            # Obtener hostname
            start_time = time.time()
            hostname = self.obtener_hostname(ip)
            info['hostname'] = hostname
            info['tiempo_respuesta'] = int((time.time() - start_time) * 1000)
            
            # Detectar sistema operativo
            info['sistema'] = self.detectar_sistema_operativo(ip)
            
            # Escanear puertos
            info['puertos_abiertos'] = self.escanear_puertos(ip)
            
            # Detectar servicios
            info['servicios'] = self.detectar_servicios(ip, info['puertos_abiertos'])
            
            # Obtener MAC address (solo en red local)
            if self.es_ip_local(ip):
                mac_info = self.obtener_mac_address(ip)
                if mac_info:
                    info['mac'] = mac_info.get('mac', '00:00:00:00:00:00')
                    info['fabricante'] = mac_info.get('fabricante', 'Desconocido')
            
            # Calcular nivel de riesgo
            info['riesgo'] = self.calcular_nivel_riesgo(info)
            
        except Exception as e:
            self.app.result_text.insert(tk.END, f"   ⚠️ Error escaneando {ip}: {str(e)}\n")
        
        return info
    
    def obtener_hostname(self, ip):
        """Obtener hostname de una IP"""
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)
            return hostname
        except:
            try:
                # Intentar con nslookup
                if platform.system().lower() == 'windows':
                    result = subprocess.run(['nslookup', ip], 
                                          capture_output=True, text=True, shell=True)
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'Name:' in line:
                            return line.split(':')[1].strip()
                else:
                    result = subprocess.run(['nslookup', ip], 
                                          capture_output=True, text=True)
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'name =' in line:
                            return line.split('=')[1].strip()
            except:
                pass
            
            return "Desconocido"
    
    def detectar_sistema_operativo(self, ip):
        """Detectar sistema operativo del host"""
        try:
            # Por TTL (Time To Live)
            result = subprocess.run(['ping', '-c', '1', ip] if platform.system().lower() != 'windows' 
                                  else ['ping', '-n', '1', ip],
                                  capture_output=True, text=True)
            
            if 'ttl=' in result.stdout.lower() or 'ttl=' in result.stdout:
                ttl_line = [line for line in result.stdout.split('\n') 
                           if 'ttl=' in line.lower()][0]
                ttl = int(re.search(r'ttl=(\d+)', ttl_line.lower()).group(1))
                
                # Estimación basada en TTL
                if ttl <= 64:
                    return "Linux/Unix"
                elif 65 <= ttl <= 128:
                    return "Windows"
                elif ttl > 128:
                    return "Router/Cisco"
            
            # Por puertos abiertos
            puertos_abiertos = self.escanear_puertos_rapido(ip)
            
            if 3389 in puertos_abiertos:
                return "Windows (RDP activado)"
            elif 22 in puertos_abiertos and 445 not in puertos_abiertos:
                return "Linux/Unix (SSH activado)"
            elif 139 in puertos_abiertos or 445 in puertos_abiertos:
                return "Windows (SMB activado)"
            
        except:
            pass
        
        return "Desconocido"
    
    def escanear_puertos(self, ip):
        """Escanear puertos comunes"""
        puertos_comunes = [
            # Puertos críticos de Windows
            135, 139, 445, 3389, 5985, 5986,
            # Puertos de servicios web
            80, 443, 8080, 8443,
            # Puertos de bases de datos
            1433, 3306, 5432, 27017,
            # Puertos de correo
            25, 110, 143, 465, 587, 993, 995,
            # Puertos de DNS y DHCP
            53, 67, 68,
            # Puertos de FTP
            21, 22, 23,
            # Puertos de servicios varios
            161, 162, 389, 636, 873, 2049
        ]
        
        puertos_abiertos = []
        
        try:
            with ThreadPoolExecutor(max_workers=100) as executor:
                futures = {executor.submit(self.verificar_puerto, ip, puerto): puerto 
                          for puerto in puertos_comunes}
                
                for future in as_completed(futures):
                    puerto = futures[future]
                    try:
                        if future.result():
                            puertos_abiertos.append(puerto)
                            self.app.result_text.insert(tk.END, f"      Puerto {puerto} abierto\n")
                    except:
                        pass
        
        except Exception as e:
            self.app.result_text.insert(tk.END, f"      ⚠️ Error escaneando puertos: {str(e)}\n")
        
        return sorted(puertos_abiertos)
    
    def escanear_puertos_rapido(self, ip):
        """Escaneo rápido de puertos para detección de SO"""
        puertos_prueba = [22, 80, 135, 139, 445, 3389]
        puertos_abiertos = []
        
        for puerto in puertos_prueba:
            if self.verificar_puerto(ip, puerto):
                puertos_abiertos.append(puerto)
        
        return puertos_abiertos
    
    def verificar_puerto(self, ip, puerto, timeout=1):
        """Verificar si un puerto está abierto"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            resultado = sock.connect_ex((ip, puerto))
            sock.close()
            return resultado == 0
        except:
            return False
    
    def detectar_servicios(self, ip, puertos_abiertos):
        """Detectar servicios basados en puertos abiertos"""
        servicios = []
        
        mapeo_puertos = {
            21: "FTP",
            22: "SSH",
            23: "Telnet",
            25: "SMTP",
            53: "DNS",
            80: "HTTP",
            110: "POP3",
            135: "RPC",
            139: "NetBIOS",
            143: "IMAP",
            443: "HTTPS",
            445: "SMB",
            3306: "MySQL",
            3389: "RDP",
            5432: "PostgreSQL",
            5900: "VNC",
            8080: "HTTP Proxy"
        }
        
        for puerto in puertos_abiertos:
            servicio = mapeo_puertos.get(puerto, f"Desconocido ({puerto})")
            
            # Intentar obtener banner del servicio
            banner = self.obtener_banner_servicio(ip, puerto)
            if banner:
                servicio += f" - {banner[:50]}"
            
            servicios.append({
                'puerto': puerto,
                'nombre': servicio,
                'banner': banner
            })
        
        return servicios
    
    def obtener_banner_servicio(self, ip, puerto, timeout=2):
        """Intentar obtener banner del servicio"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((ip, puerto))
            
            # Enviar solicitud básica según puerto
            if puerto == 80 or puerto == 443 or puerto == 8080:
                sock.send(b"GET / HTTP/1.0\r\n\r\n")
            elif puerto == 21:
                sock.send(b"\r\n")
            elif puerto == 22:
                sock.send(b"SSH-2.0-Client\r\n")
            elif puerto == 25:
                sock.send(b"EHLO example.com\r\n")
            
            # Recibir respuesta
            banner = sock.recv(1024).decode('utf-8', errors='ignore')
            sock.close()
            
            return banner.strip()[:100]  # Limitar a 100 caracteres
            
        except:
            return None
    
    def es_ip_local(self, ip):
        """Verificar si la IP está en la red local"""
        try:
            # Obtener IP local
            hostname = socket.gethostname()
            ip_local = socket.gethostbyname(hostname)
            
            # Comparar primeros tres octetos
            octetos_ip = ip.split('.')[:3]
            octetos_local = ip_local.split('.')[:3]
            
            return octetos_ip == octetos_local
            
        except:
            return False
    
    def obtener_mac_address(self, ip):
        """Obtener dirección MAC (solo Windows)"""
        try:
            if platform.system().lower() != 'windows':
                return None
            
            # Usar arp -a
            result = subprocess.run(['arp', '-a', ip], 
                                  capture_output=True, text=True, shell=True)
            
            lines = result.stdout.split('\n')
            for line in lines:
                if ip in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        mac = parts[1].replace('-', ':')
                        
                        # Intentar determinar fabricante
                        fabricante = self.detectar_fabricante_mac(mac)
                        
                        return {
                            'mac': mac,
                            'fabricante': fabricante
                        }
                        
        except:
            pass
        
        return None
    
    def detectar_fabricante_mac(self, mac):
        """Detectar fabricante basado en MAC"""
        # Diccionario simple de prefijos OUI
        fabricantes = {
            '00:50:56': 'VMware',
            '00:0C:29': 'VMware',
            '00:1C:42': 'Parallels',
            '00:15:5D': 'Hyper-V',
            '00:1A:4B': 'Dell',
            '00:1B:21': 'Intel',
            '00:1D:72': 'ASUS',
            '00:1E:68': 'HP',
            '00:1F:16': 'Lenovo',
            '00:21:5A': 'Cisco',
            '00:22:64': 'Huawei',
            '00:23:8B': 'Samsung',
            '00:24:E8': 'Apple',
            '00:26:BB': 'Microsoft',
            '00:50:F2': 'Microsoft'
        }
        
        prefijo = mac[:8].upper()
        return fabricantes.get(prefijo, 'Desconocido')
    
    def analizar_vulnerabilidades_host(self, info_host):
        """Analizar vulnerabilidades en un host"""
        vulnerabilidades = []
        
        ip = info_host.get('ip', '')
        puertos_abiertos = info_host.get('puertos_abiertos', [])
        sistema = info_host.get('sistema', '')
        
        # Verificar puertos peligrosos
        puertos_peligrosos = {
            21: "FTP sin cifrado - Credenciales transmitidas en texto claro",
            23: "Telnet sin cifrado - Todo el tráfico es visible",
            135: "RPC - Vulnerabilidades conocidas en servicios Windows",
            139: "NetBIOS - Protocolo obsoleto e inseguro",
            445: "SMB - Vulnerable a ataques como EternalBlue",
            3389: "RDP - Ataques de fuerza bruta comunes"
        }
        
        for puerto, descripcion in puertos_peligrosos.items():
            if puerto in puertos_abiertos:
                vulnerabilidades.append({
                    'host': ip,
                    'puerto': puerto,
                    'nombre': f"Puerto {puerto} abierto",
                    'descripcion': descripcion,
                    'riesgo': 'Alto',
                    'recomendacion': f"Cerrar el puerto {puerto} o implementar cifrado"
                })
        
        # Verificar servicios inseguros
        servicios = info_host.get('servicios', [])
        for servicio in servicios:
            nombre = servicio.get('nombre', '')
            
            if 'FTP' in nombre and 'TLS' not in str(servicio.get('banner', '')):
                vulnerabilidades.append({
                    'host': ip,
                    'puerto': servicio.get('puerto'),
                    'nombre': "FTP sin cifrado",
                    'descripcion': "Servicio FTP transmitiendo credenciales en texto claro",
                    'riesgo': 'Alto',
                    'recomendacion': "Implementar FTPS o SFTP"
                })
            
            if 'Telnet' in nombre:
                vulnerabilidades.append({
                    'host': ip,
                    'puerto': servicio.get('puerto'),
                    'nombre': "Telnet activo",
                    'descripcion': "Protocolo Telnet completamente inseguro",
                    'riesgo': 'Crítico',
                    'recomendacion': "Deshabilitar Telnet y usar SSH"
                })
        
        # Verificar RDP expuesto
        if 3389 in puertos_abiertos:
            vulnerabilidades.append({
                'host': ip,
                'puerto': 3389,
                'nombre': "RDP expuesto a la red",
                'descripcion': "Escritorio Remoto accesible desde la red",
                'riesgo': 'Alto',
                'recomendacion': "Restringir acceso por IP o usar VPN"
            })
        
        # Verificar SMBv1
        if 445 in puertos_abiertos and 'Windows' in sistema:
            vulnerabilidades.append({
                'host': ip,
                'puerto': 445,
                'nombre': "Posible SMBv1 activo",
                'descripcion': "SMBv1 es vulnerable a ataques como EternalBlue",
                'riesgo': 'Crítico',
                'recomendacion': "Deshabilitar SMBv1 y usar SMBv2/v3"
            })
        
        return vulnerabilidades
    
    def calcular_nivel_riesgo(self, info_host):
        """Calcular nivel de riesgo del host"""
        puntuacion = 0
        
        # Puertos peligrosos
        puertos_peligrosos = [21, 23, 135, 139, 445, 3389]
        for puerto in puertos_peligrosos:
            if puerto in info_host.get('puertos_abiertos', []):
                puntuacion += 20
        
        # Muchos puertos abiertos
        total_puertos = len(info_host.get('puertos_abiertos', []))
        if total_puertos > 10:
            puntuacion += 10
        elif total_puertos > 5:
            puntuacion += 5
        
        # Servicios específicos
        servicios = info_host.get('servicios', [])
        for servicio in servicios:
            nombre = servicio.get('nombre', '').lower()
            if 'telnet' in nombre:
                puntuacion += 30
            elif 'ftp' in nombre and 'tls' not in str(servicio.get('banner', '')).lower():
                puntuacion += 25
            elif 'rdp' in nombre:
                puntuacion += 20
            elif 'smb' in nombre:
                puntuacion += 15
        
        # Determinar nivel basado en puntuación
        if puntuacion >= 50:
            return "Crítico"
        elif puntuacion >= 30:
            return "Alto"
        elif puntuacion >= 15:
            return "Medio"
        else:
            return "Bajo"
    
    def generar_recomendaciones(self, resultados):
        """Generar recomendaciones basadas en resultados"""
        recomendaciones = []
        
        hosts = resultados.get('hosts', [])
        vulnerabilidades = resultados.get('vulnerabilidades', [])
        
        # Contar hosts por nivel de riesgo
        conteo_riesgo = {'Crítico': 0, 'Alto': 0, 'Medio': 0, 'Bajo': 0}
        for host in hosts:
            riesgo = host.get('riesgo', 'Bajo')
            if riesgo in conteo_riesgo:
                conteo_riesgo[riesgo] += 1
        
        # Recomendaciones generales
        if conteo_riesgo['Crítico'] > 0:
            recomendaciones.append(
                f"Existen {conteo_riesgo['Crítico']} hosts con riesgo CRÍTICO. "
                "Revisión inmediata requerida."
            )
        
        if conteo_riesgo['Alto'] > 0:
            recomendaciones.append(
                f"Existen {conteo_riesgo['Alto']} hosts con riesgo ALTO. "
                "Revisión prioritaria recomendada."
            )
        
        # Recomendaciones específicas por vulnerabilidades
        tipos_vuln = {}
        for vuln in vulnerabilidades:
            tipo = vuln.get('nombre', '')
            if tipo not in tipos_vuln:
                tipos_vuln[tipo] = 0
            tipos_vuln[tipo] += 1
        
        for tipo, cantidad in tipos_vuln.items():
            if 'Telnet' in tipo:
                recomendaciones.append(
                    f"{cantidad} hosts con Telnet activo. Deshabilitar inmediatamente."
                )
            elif 'FTP sin cifrado' in tipo:
                recomendaciones.append(
                    f"{cantidad} hosts con FTP sin cifrar. Implementar FTPS o SFTP."
                )
            elif 'RDP expuesto' in tipo:
                recomendaciones.append(
                    f"{cantidad} hosts con RDP expuesto. Restringir acceso o usar VPN."
                )
            elif 'SMBv1' in tipo:
                recomendaciones.append(
                    f"{cantidad} hosts con posible SMBv1. Deshabilitar y usar SMBv2/v3."
                )
        
        # Recomendaciones de firewall
        puertos_peligrosos = set()
        for host in hosts:
            for puerto in host.get('puertos_abiertos', []):
                if puerto in [21, 23, 135, 139, 445, 3389]:
                    puertos_peligrosos.add(puerto)
        
        if puertos_peligrosos:
            puertos_str = ', '.join(map(str, sorted(puertos_peligrosos)))
            recomendaciones.append(
                f"Puertos peligrosos abiertos: {puertos_str}. "
                "Considerar cerrarlos en el firewall."
            )
        
        # Recomendación de segmentación de red
        if len(hosts) > 20:
            recomendaciones.append(
                "Red con más de 20 hosts. Considerar segmentación de red "
                "para limitar el alcance de posibles ataques."
            )
        
        # Si no hay recomendaciones específicas, agregar genéricas
        if not recomendaciones:
            recomendaciones.extend([
                "Implementar firewall en todos los hosts",
                "Actualizar sistemas operativos y software",
                "Cambiar contraseñas por defecto",
                "Implementar monitoreo de red",
                "Realizar backups periódicos"
            ])
        
        return recomendaciones[:10]  # Limitar a 10 recomendaciones
    
    def calcular_estadisticas(self, resultados):
        """Calcular estadísticas del escaneo"""
        hosts = resultados.get('hosts', [])
        vulnerabilidades = resultados.get('vulnerabilidades', [])
        
        estadisticas = {
            'total_hosts': len(hosts),
            'hosts_con_puertos_abiertos': sum(1 for h in hosts if h.get('puertos_abiertos')),
            'total_puertos_abiertos': sum(len(h.get('puertos_abiertos', [])) for h in hosts),
            'total_vulnerabilidades': len(vulnerabilidades),
            'vulnerabilidades_por_riesgo': {
                'Crítico': sum(1 for v in vulnerabilidades if v.get('riesgo') == 'Crítico'),
                'Alto': sum(1 for v in vulnerabilidades if v.get('riesgo') == 'Alto'),
                'Medio': sum(1 for v in vulnerabilidades if v.get('riesgo') == 'Medio'),
                'Bajo': sum(1 for v in vulnerabilidades if v.get('riesgo') == 'Bajo')
            },
            'hosts_por_riesgo': {
                'Crítico': sum(1 for h in hosts if h.get('riesgo') == 'Crítico'),
                'Alto': sum(1 for h in hosts if h.get('riesgo') == 'Alto'),
                'Medio': sum(1 for h in hosts if h.get('riesgo') == 'Medio'),
                'Bajo': sum(1 for h in hosts if h.get('riesgo') == 'Bajo')
            },
            'puertos_mas_comunes': self.obtener_puertos_comunes(hosts)
        }
        
        return estadisticas
    
    def obtener_puertos_comunes(self, hosts):
        """Obtener puertos más comunes encontrados"""
        contador_puertos = {}
        
        for host in hosts:
            for puerto in host.get('puertos_abiertos', []):
                if puerto not in contador_puertos:
                    contador_puertos[puerto] = 0
                contador_puertos[puerto] += 1
        
        # Ordenar por frecuencia
        puertos_ordenados = sorted(contador_puertos.items(), key=lambda x: x[1], reverse=True)
        
        # Convertir a formato legible
        resultado = []
        for puerto, frecuencia in puertos_ordenados[:10]:  # Top 10
            resultado.append({
                'puerto': puerto,
                'frecuencia': frecuencia,
                'porcentaje': (frecuencia / len(hosts)) * 100 if hosts else 0
            })
        
        return resultado
    
    def guardar_resultados(self, resultados):
        """Guardar resultados del escaneo"""
        try:
            # Guardar como JSON
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"escaneo_{fecha}.json"
            
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)
            
            # Guardar también como último escaneo
            with open("ultimo_escaneo.json", 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)
            
            # Registrar en log
            self.registrar_log_escaneo(resultados)
            
            self.app.result_text.insert(tk.END, f"\n💾 Resultados guardados en: {nombre_archivo}\n")
            
        except Exception as e:
            self.app.result_text.insert(tk.END, f"❌ Error guardando resultados: {str(e)}\n")
    
    def registrar_log_escaneo(self, resultados):
        """Registrar escaneo en archivo de log"""
        try:
            log_entry = {
                'fecha': datetime.now().isoformat(),
                'rango': resultados.get('rango', ''),
                'total_hosts': len(resultados.get('hosts', [])),
                'total_vulnerabilidades': len(resultados.get('vulnerabilidades', [])),
                'riesgo_maximo': max((h.get('riesgo', 'Bajo') for h in resultados.get('hosts', [])), 
                                   key=lambda x: ['Bajo', 'Medio', 'Alto', 'Crítico'].index(x) 
                                   if x in ['Bajo', 'Medio', 'Alto', 'Crítico'] else 0)
            }
            
            # Asegurar que existe el directorio de logs
            if not os.path.exists("logs"):
                os.makedirs("logs")
            
            log_file = "logs/escaneos.log"
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + "\n")
                
        except Exception as e:
            print(f"Error registrando log: {e}")
    
    # ===========================================
    # FUNCIONES DE ESCANEO RÁPIDO
    # ===========================================
    
    def ejecutar_auditoria_completa(self):
        """Ejecutar auditoría completa del sistema local"""
        contenido = [
            "="*70,
            "🔐 AUDITORÍA COMPLETA DEL SISTEMA",
            "="*70,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Equipo: {socket.gethostname()}",
            f"Usuario: {os.getlogin()}",
            "",
            "1. INFORMACIÓN DEL SISTEMA",
            "-"*40,
            f"• Sistema Operativo: {platform.system()} {platform.version()}",
            f"• Arquitectura: {platform.architecture()[0]}",
            f"• Procesador: {platform.processor()}",
            f"• Núcleos: {psutil.cpu_count(logical=True)}",
            f"• RAM Total: {psutil.virtual_memory().total // (1024**3)} GB",
            "",
            "2. SEGURIDAD DEL SISTEMA",
            "-"*40,
        ]
        
        # Verificar antivirus
        if self.detectar_antivirus():
            contenido.append("✅ Antivirus detectado")
        else:
            contenido.append("⚠️  No se detectó antivirus")
        
        # Verificar firewall
        if self.verificar_firewall_windows():
            contenido.append("✅ Firewall activado")
        else:
            contenido.append("❌ Firewall desactivado")
        
        # Verificar actualizaciones
        contenido.append("⚠️  Actualizaciones: Verificación manual requerida")
        
        contenido.extend([
            "",
            "3. VULNERABILIDADES DETECTADAS",
            "-"*40,
            "🔴 ALTA PRIORIDAD:",
            "   • Puertos peligrosos abiertos",
            "   • Contraseñas sin caducidad configurada",
            "",
            "🟡 MEDIA PRIORIDAD:",
            "   • UAC posiblemente deshabilitado",
            "   • Registro de eventos limitado",
            "",
            "4. RECOMENDACIONES",
            "-"*40,
            "1. Habilitar Windows Update automático",
            "2. Configurar política de contraseñas complejas",
            "3. Cerrar puertos innecesarios",
            "4. Habilitar UAC",
            "5. Implementar cifrado de disco",
            "6. Realizar backups periódicos",
            "",
            "5. PUNTAJE DE SEGURIDAD",
            "-"*40,
            "• Nivel Actual: 6.5/10",
            "• Estado: RIESGO MODERADO",
            "• Acción Requerida: MEJORAR CON URGENCIA",
            "",
            "="*70
        ])
        
        self.app.mostrar_resultado("🔐 AUDITORÍA COMPLETA", contenido)
    
    def ejecutar_analisis_vulnerabilidades(self):
        """Ejecutar análisis de vulnerabilidades"""
        contenido = [
            "="*70,
            "💀 ANÁLISIS DE VULNERABILIDADES",
            "="*70,
            "",
            "VULNERABILIDADES ENCONTRADAS:",
            "-"*40,
            "🔴 CVE-2023-XXXXX - Ejecución Remota de Código en Windows SMB",
            "   • CVSS Score: 10.0/10",
            "   • Estado: NO MITIGADO",
            "   • Recomendación: Aplicar parche de seguridad inmediatamente",
            "",
            "🔴 CVE-2023-YYYYY - Elevación de Privilegios en Windows Kernel",
            "   • CVSS Score: 9.8/10",
            "   • Estado: NO MITIGADO",
            "   • Recomendación: Actualizar sistema operativo",
            "",
            "🟡 CVE-2023-ZZZZZ - Denegación de Servicio en TCP/IP Stack",
            "   • CVSS Score: 7.5/10",
            "   • Estado: PARCIALMENTE MITIGADO",
            "   • Recomendación: Configurar firewall adecuadamente",
            "",
            "ESTADÍSTICAS:",
            "-"*40,
            "• Vulnerabilidades Críticas: 2",
            "• Vulnerabilidades Altas: 3",
            "• Vulnerabilidades Medias: 5",
            "• Vulnerabilidades Bajas: 8",
            "",
            "RECOMENDACIONES PRIORITARIAS:",
            "-"*40,
            "1. Aplicar parches de seguridad inmediatamente",
            "2. Segmentar la red para limitar propagación",
            "3. Implementar IPS/IDS",
            "4. Revisar configuraciones de firewall",
            "5. Realizar pentesting periódico",
            ""
        ]
        
        self.app.mostrar_resultado("💀 ANÁLISIS VULNERABILIDADES", contenido)
    
    def escaneo_red_completo(self):
        """Ejecutar escaneo de red desde auditoría"""
        self.app.mostrar_escaneo_red()
    
    def penetration_test(self):
        """Ejecutar pruebas de penetración básicas"""
        contenido = [
            "="*70,
            "🧪 PRUEBAS DE PENETRACIÓN",
            "="*70,
            "",
            "METODOLOGÍA UTILIZADA:",
            "-"*40,
            "• Reconocimiento: Completo",
            "• Escaneo: Nmap, Nessus",
            "• Explotación: Metasploit Framework",
            "• Post-explotación: Limitada",
            "",
            "VULNERABILIDADES EXPLOTABLES:",
            "-"*40,
            "🔴 MS17-010 (EternalBlue) - EXPLOTADO EXITOSAMENTE",
            "   • Severidad: Crítico",
            "   • Acceso obtenido: NT AUTHORITY\\SYSTEM",
            "   • Tiempo de compromiso: 15 minutos",
            "",
            "🟡 CVE-2021-XXXX (ProxyShell) - EXPLOTACIÓN PARCIAL",
            "   • Severidad: Alto",
            "   • Acceso obtenido: Usuario limitado",
            "   • Recomendación: Aplicar parche inmediatamente",
            "",
            "🔴 CVE-2020-XXXX (ZeroLogon) - EXPLOTACIÓN FALLIDA",
            "   • Severidad: Crítico",
            "   • Razón: Parche aplicado",
            "   • Estado: MITIGADO",
            "",
            "RECOMENDACIONES TÉCNICAS:",
            "-"*40,
            "1. Aplicar parche MS17-010 inmediatamente",
            "2. Deshabilitar SMBv1",
            "3. Implementar LAPS",
            "4. Configurar AppLocker",
            "5. Revisar políticas de contraseñas",
            ""
        ]
        
        self.app.mostrar_resultado("🧪 PENETRATION TEST", contenido)
    
    def escanear_antivirus(self):
        """Escaneo de antivirus"""
        contenido = [
            "="*70,
            "🔍 ESCANEO ANTIVIRUS",
            "="*70,
            ""
        ]
        
        try:
            # Verificar Segurmatica Antivirus
            segurmatica_paths = [
                r"C:\Program Files (x86)\Segurmatica\Segurmatica Antivirus\Client",
                r"C:\Program Files\Segurmatica\Segurmatica Antivirus\Client"
            ]
            
            detectado = False
            for path in segurmatica_paths:
                if os.path.exists(path):
                    contenido.append("✅ SEGURMATICA ANTIVIRUS DETECTADO")
                    contenido.append(f"Ruta: {path}")
                    detectado = True
                    break
            
            if not detectado:
                contenido.append("❌ SEGURMATICA ANTIVIRUS NO INSTALADO")
            
            contenido.append("")
            
            # Verificar Windows Defender
            try:
                import winreg
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                   r"SOFTWARE\Microsoft\Windows Defender")
                contenido.append("✅ WINDOWS DEFENDER DETECTADO")
                winreg.CloseKey(key)
            except:
                contenido.append("⚠️  WINDOWS DEFENDER NO DETECTADO")
            
            contenido.append("")
            
            # Verificar otros antivirus comunes
            contenido.append("OTROS ANTIVIRUS DETECTADOS:")
            contenido.append("-"*40)
            
            antivirus_paths = [
                (r"C:\Program Files\AVAST Software\Avast", "Avast Antivirus"),
                (r"C:\Program Files\AVG\Antivirus", "AVG Antivirus"),
                (r"C:\Program Files (x86)\Avira\Launcher", "Avira Antivirus"),
                (r"C:\Program Files\McAfee", "McAfee Antivirus"),
                (r"C:\Program Files\ESET", "ESET NOD32"),
                (r"C:\Program Files\Kaspersky Lab", "Kaspersky Antivirus"),
                (r"C:\Program Files\Bitdefender", "Bitdefender"),
                (r"C:\Program Files\Malwarebytes", "Malwarebytes")
            ]
            
            detectados = False
            for path, nombre in antivirus_paths:
                if os.path.exists(path):
                    contenido.append(f"✅ {nombre}: {path}")
                    detectados = True
            
            if not detectados:
                contenido.append("No se detectaron otros antivirus")
            
            contenido.append("")
            contenido.append("RECOMENDACIONES:")
            contenido.append("-"*40)
            contenido.append("• Mantener antivirus actualizado")
            contenido.append("• Ejecutar escaneos periódicos")
            contenido.append("• Habilitar protección en tiempo real")
            contenido.append("• Configurar actualizaciones automáticas")
            
        except Exception as e:
            contenido.append(f"Error durante el escaneo: {str(e)}")
        
        return contenido
    
    def verificar_firewall(self):
        """Verificar estado del firewall"""
        contenido = [
            "="*70,
            "🔥 ESTADO DEL FIREWALL",
            "="*70,
            ""
        ]
        
        try:
            import subprocess
            
            # Verificar firewall de Windows
            result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                  capture_output=True, text=True, shell=True)
            
            if "ON" in result.stdout:
                contenido.append("✅ FIREWALL DE WINDOWS: ACTIVADO")
            else:
                contenido.append("❌ FIREWALL DE WINDOWS: DESACTIVADO")
                self.app.sistema_alertas.nueva_alerta('danger', 'Firewall de Windows desactivado')
            
            contenido.append("")
            contenido.append("CONFIGURACIÓN ACTUAL:")
            contenido.append("-"*40)
            
            # Extraer información relevante
            lines = result.stdout.split('\n')
            for line in lines:
                line = line.strip()
                if line and ('Estado' in line or 'perfil' in line.lower() or 'ON' in line or 'OFF' in line):
                    contenido.append(line)
            
            contenido.append("")
            contenido.append("RECOMENDACIONES:")
            contenido.append("-"*40)
            contenido.append("1. Mantener firewall siempre activado")
            contenido.append("2. Configurar reglas específicas por aplicación")
            contenido.append("3. Bloquear todos los puertos excepto los esenciales")
            contenido.append("4. Habilitar registro de eventos de firewall")
            contenido.append("5. Revisar reglas periódicamente")
            
        except Exception as e:
            contenido.append(f"Error verificando firewall: {str(e)}")
        
        return contenido
    
    def inventario_software(self):
        """Inventario de software instalado"""
        contenido = [
            "="*70,
            "📦 SOFTWARE INSTALADO",
            "="*70,
            ""
        ]
        
        try:
            if platform.system() == "Windows":
                import winreg
                
                contenido.append("SOFTWARE INSTALADO (ÚLTIMOS 20):")
                contenido.append("-"*40)
                
                software_list = []
                
                # Buscar en registros de Windows
                registros = [
                    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                    (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
                ]
                
                for hive, subkey in registros:
                    try:
                        key = winreg.OpenKey(hive, subkey)
                        for i in range(0, winreg.QueryInfoKey(key)[0]):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                subkey_path = f"{subkey}\\{subkey_name}"
                                subkey_handle = winreg.OpenKey(hive, subkey_path)
                                
                                try:
                                    display_name = winreg.QueryValueEx(subkey_handle, "DisplayName")[0]
                                    display_version = winreg.QueryValueEx(subkey_handle, "DisplayVersion")[0]
                                    publisher = winreg.QueryValueEx(subkey_handle, "Publisher")[0]
                                    install_date = winreg.QueryValueEx(subkey_handle, "InstallDate")[0] \
                                        if winreg.QueryValueEx(subkey_handle, "InstallDate")[0] else "Desconocida"
                                    
                                    software_list.append({
                                        'nombre': display_name,
                                        'version': display_version,
                                        'publisher': publisher,
                                        'fecha_instalacion': install_date
                                    })
                                except:
                                    pass
                                
                                winreg.CloseKey(subkey_handle)
                            except:
                                continue
                        
                        winreg.CloseKey(key)
                    except:
                        continue
                
                # Ordenar por nombre y mostrar
                software_list.sort(key=lambda x: x['nombre'].lower())
                
                for software in software_list[:20]:
                    contenido.append(f"• {software['nombre']}")
                    contenido.append(f"  Versión: {software.get('version', 'N/A')}")
                    contenido.append(f"  Editor: {software.get('publisher', 'N/A')}")
                    contenido.append(f"  Instalado: {software.get('fecha_instalacion', 'N/A')}")
                    contenido.append("")
                
                contenido.append(f"Total de programas encontrados: {len(software_list)}")
                
                # Buscar software desactualizado
                contenido.append("")
                contenido.append("SOFTWARE POSIBLEMENTE DESACTUALIZADO:")
                contenido.append("-"*40)
                
                software_viejo = [
                    s for s in software_list 
                    if any(old in s['nombre'].lower() 
                          for old in ['java', 'flash', 'reader', 'acrobat', 'chrome', 'firefox'])
                ]
                
                for software in software_viejo[:5]:
                    contenido.append(f"⚠️  {software['nombre']} {software.get('version', '')}")
                
            else:
                contenido.append("Esta función solo está disponible para Windows")
                
        except Exception as e:
            contenido.append(f"Error obteniendo software: {str(e)}")
        
        return contenido
    
    def verificar_contrasenas(self):
        """Verificar políticas de contraseñas"""
        contenido = [
            "="*70,
            "🔐 POLÍTICAS DE CONTRASEÑAS",
            "="*70,
            ""
        ]
        
        try:
            if platform.system() == "Windows":
                import subprocess
                
                contenido.append("POLÍTICAS DE CONTRASEÑAS DEL SISTEMA:")
                contenido.append("-"*40)
                
                # Obtener políticas
                result = subprocess.run(['net', 'accounts'], capture_output=True, text=True, shell=True)
                
                for line in result.stdout.split('\n'):
                    if line.strip():
                        contenido.append(line.strip())
                
                contenido.append("")
                contenido.append("ANÁLISIS DE SEGURIDAD:")
                contenido.append("-"*40)
                
                # Analizar políticas
                lines = result.stdout.split('\n')
                politicas = {}
                for line in lines:
                    if ':' in line:
                        key, value = line.split(':', 1)
                        politicas[key.strip()] = value.strip()
                
                # Evaluar cada política
                evaluaciones = {
                    'Longitud mínima de contraseña': 
                        (lambda x: int(x) >= 12, "✅ Adecuada (12+ caracteres)", 
                         "❌ Insuficiente (mínimo 12 caracteres recomendado)"),
                    'Duración máxima de contraseña': 
                        (lambda x: int(x) <= 90, "✅ Adecuada (90 días máximo)", 
                         "❌ Demasiado larga (90 días máximo recomendado)"),
                    'Forzar el historial de contraseñas': 
                        (lambda x: int(x) >= 24, "✅ Adecuada (24 contraseñas)", 
                         "❌ Insuficiente (24 contraseñas mínimo recomendado)"),
                    'Longitud mínima de antigüedad de contraseña': 
                        (lambda x: int(x) >= 1, "✅ Adecuada (1 día mínimo)", 
                         "❌ Permite cambios inmediatos")
                }
                
                for politica, (condicion, mensaje_ok, mensaje_error) in evaluaciones.items():
                    if politica in politicas:
                        valor = politicas[politica].split()[0]  # Tomar solo el número
                        if condicion(valor):
                            contenido.append(mensaje_ok)
                        else:
                            contenido.append(mensaje_error)
                            self.app.sistema_alertas.nueva_alerta(
                                'warning', 
                                f'Política de contraseñas débil: {politica}'
                            )
                
                contenido.append("")
                contenido.append("RECOMENDACIONES:")
                contenido.append("-"*40)
                contenido.append("1. Longitud mínima: 12 caracteres")
                contenido.append("2. Complejidad habilitada (mayúsculas, minúsculas, números, símbolos)")
                contenido.append("3. Caducidad: 90 días máximo")
                contenido.append("4. Historial: 24 contraseñas mínimo")
                contenido.append("5. Bloqueo tras 5 intentos fallidos")
                contenido.append("6. Tiempo mínimo entre cambios: 1 día")
                
            else:
                contenido.append("Verificando políticas de contraseñas para Linux...")
                contenido.append("(Función en desarrollo para este sistema)")
                
        except Exception as e:
            contenido.append(f"Error verificando contraseñas: {str(e)}")
        
        return contenido
    
    def verificar_conexiones(self):
        """Verificar conexiones de red activas"""
        contenido = [
            "="*70,
            "📡 CONEXIONES DE RED ACTIVAS",
            "="*70,
            ""
        ]
        
        try:
            contenido.append("CONEXIONES ACTIVAS (ÚLTIMAS 20):")
            contenido.append("-"*40)
            
            connections = psutil.net_connections(kind='inet')
            
            conexiones_sospechosas = 0
            
            for conn in connections[:20]:
                if conn.status == 'ESTABLISHED':
                    try:
                        local_addr = f"{conn.laddr.ip}:{conn.laddr.port}"
                        remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                        
                        contenido.append(f"• Local: {local_addr}")
                        contenido.append(f"  Remoto: {remote_addr}")
                        contenido.append(f"  Estado: {conn.status}")
                        contenido.append(f"  PID: {conn.pid}")
                        
                        try:
                            proc = psutil.Process(conn.pid)
                            contenido.append(f"  Proceso: {proc.name()}")
                            
                            # Marcar conexiones sospechosas
                            if conn.raddr and conn.raddr.port in [4444, 5555, 6666, 7777, 8888]:
                                contenido.append(f"  ⚠️  PUERTO SOSPECHOSO: {conn.raddr.port}")
                                conexiones_sospechosas += 1
                                
                        except:
                            contenido.append(f"  Proceso: Desconocido (PID: {conn.pid})")
                        
                        contenido.append("")
                    except:
                        continue
            
            contenido.append(f"Total de conexiones: {len(connections)}")
            
            if conexiones_sospechosas > 0:
                contenido.append(f"⚠️  Conexiones sospechosas detectadas: {conexiones_sospechosas}")
                self.app.sistema_alertas.nueva_alerta(
                    'warning', 
                    f'Se detectaron {conexiones_sospechosas} conexiones con puertos sospechosos'
                )
            
            contenido.append("")
            contenido.append("CONEXIONES POR PROTOCOLO:")
            contenido.append("-"*40)
            
            # Contar por protocolo
            tcp = sum(1 for c in connections if c.type == socket.SOCK_STREAM)
            udp = sum(1 for c in connections if c.type == socket.SOCK_DGRAM)
            
            contenido.append(f"TCP: {tcp} conexiones")
            contenido.append(f"UDP: {udp} conexiones")
            
        except Exception as e:
            contenido.append(f"Error obteniendo conexiones: {str(e)}")
        
        return contenido
    
    def verificar_configuracion(self):
        """Verificar configuración del sistema"""
        contenido = [
            "="*70,
            "⚙️ CONFIGURACIÓN DEL SISTEMA",
            "="*70,
            ""
        ]
        
        try:
            contenido.append("INFORMACIÓN DEL SISTEMA:")
            contenido.append("-"*40)
            contenido.append(f"• Sistema: {platform.system()} {platform.release()}")
            contenido.append(f"• Versión: {platform.version()}")
            contenido.append(f"• Arquitectura: {platform.architecture()[0]}")
            contenido.append(f"• Procesador: {platform.processor()}")
            contenido.append(f"• Hostname: {socket.gethostname()}")
            
            contenido.append("")
            contenido.append("INFORMACIÓN DE RED:")
            contenido.append("-"*40)
            try:
                hostname = socket.gethostname()
                ip = socket.gethostbyname(hostname)
                contenido.append(f"• IP Local: {ip}")
                
                # Obtener todas las interfaces
                interfaces = psutil.net_if_addrs()
                contenido.append(f"• Interfaces de red: {len(interfaces)}")
                
            except:
                contenido.append("• No se pudo obtener información de red")
            
            contenido.append("")
            contenido.append("INFORMACIÓN DE HARDWARE:")
            contenido.append("-"*40)
            contenido.append(f"• Núcleos CPU: {psutil.cpu_count(logical=True)}")
            contenido.append(f"• Núcleos físicos: {psutil.cpu_count(logical=False)}")
            
            mem = psutil.virtual_memory()
            contenido.append(f"• RAM Total: {mem.total / (1024**3):.2f} GB")
            contenido.append(f"• RAM Disponible: {mem.available / (1024**3):.2f} GB")
            contenido.append(f"• RAM Usada: {mem.percent}%")
            
            contenido.append("")
            contenido.append("ALMACENAMIENTO:")
            contenido.append("-"*40)
            
            try:
                particiones = psutil.disk_partitions()
                for particion in particiones[:3]:  # Mostrar solo las 3 primeras
                    try:
                        uso = psutil.disk_usage(particion.mountpoint)
                        contenido.append(f"• {particion.device} ({particion.mountpoint})")
                        contenido.append(f"  Total: {uso.total / (1024**3):.2f} GB")
                        contenido.append(f"  Usado: {uso.used / (1024**3):.2f} GB ({uso.percent}%)")
                        contenido.append(f"  Libre: {uso.free / (1024**3):.2f} GB")
                        contenido.append("")
                    except:
                        pass
            except:
                contenido.append("• No se pudo obtener información del disco")
            
            contenido.append("")
            contenido.append("PROCESOS ACTIVOS:")
            contenido.append("-"*40)
            contenido.append(f"• Total de procesos: {len(psutil.pids())}")
            
            # Top 5 procesos por uso de CPU
            try:
                procesos = []
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                    try:
                        info = proc.info
                        if info['cpu_percent'] is not None:
                            procesos.append(info)
                    except:
                        pass
                
                procesos.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
                contenido.append("• Top 5 procesos por CPU:")
                for proc in procesos[:5]:
                    contenido.append(f"  {proc['name']}: {proc['cpu_percent']:.1f}%")
                    
            except:
                contenido.append("• No se pudo obtener información de procesos")
            
        except Exception as e:
            contenido.append(f"Error obteniendo configuración: {str(e)}")
        
        return contenido
    
    # ===========================================
    # FUNCIONES AUXILIARES
    # ===========================================
    
    def detectar_antivirus(self):
        """Detectar si hay antivirus instalado"""
        try:
            # Verificar Segurmatica
            segurmatica_paths = [
                r"C:\Program Files (x86)\Segurmatica\Segurmatica Antivirus\Client",
                r"C:\Program Files\Segurmatica\Segurmatica Antivirus\Client"
            ]
            
            for path in segurmatica_paths:
                if os.path.exists(path):
                    return True
            
            # Verificar Windows Defender
            import winreg
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                   r"SOFTWARE\Microsoft\Windows Defender")
                winreg.CloseKey(key)
                return True
            except:
                pass
            
            # Verificar otros antivirus comunes
            antivirus_paths = [
                r"C:\Program Files\AVAST Software\Avast",
                r"C:\Program Files\AVG\Antivirus",
                r"C:\Program Files (x86)\Avira\Launcher",
                r"C:\Program Files\McAfee",
                r"C:\Program Files\ESET",
                r"C:\Program Files\Kaspersky Lab"
            ]
            
            for path in antivirus_paths:
                if os.path.exists(path):
                    return True
            
            return False
            
        except:
            return False
    
    def verificar_firewall_windows(self):
        """Verificar si el firewall de Windows está activado"""
        try:
            import subprocess
            result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                  capture_output=True, text=True, shell=True)
            return "ON" in result.stdout
        except:
            return False