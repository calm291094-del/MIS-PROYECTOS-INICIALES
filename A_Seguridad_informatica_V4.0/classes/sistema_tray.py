import tkinter as tk
from tkinter import Menu, messagebox
import threading
import time
import os
import sys
import pystray
from PIL import Image, ImageDraw
import subprocess

class SystemTray:
    def __init__(self, app, nombre_app="CySec Auditor", icon_path=None):
        self.app = app
        self.nombre_app = nombre_app
        self.icon_path = icon_path
        self.tray_icon = None
        self.running = False
        
        # Crear icono si no existe
        if not self.icon_path or not os.path.exists(self.icon_path):
            self.crear_icono_temporal()
    
    def crear_icono_temporal(self):
        """Crear un icono temporal para la bandeja del sistema"""
        try:
            # Crear imagen simple con PIL
            image = Image.new('RGB', (64, 64), color='green')
            draw = ImageDraw.Draw(image)
            
            # Dibujar un escudo de seguridad
            draw.ellipse([(10, 10), (54, 54)], outline='white', width=3)
            draw.polygon([(32, 15), (25, 35), (32, 45), (39, 35)], fill='white')
            
            # Guardar temporalmente
            self.icon_path = "tray_icon.png"
            image.save(self.icon_path)
            
        except Exception as e:
            print(f"Error creando icono: {e}")
            self.icon_path = None
    
    def start(self):
        """Iniciar el sistema de bandeja"""
        try:
            # Configurar el icono de la bandeja
            self.setup_tray_icon()
            
            # Ocultar ventana principal
            self.app.root.withdraw()
            
            # Iniciar hilo para el icono de la bandeja
            self.running = True
            tray_thread = threading.Thread(target=self.run_tray, daemon=True)
            tray_thread.start()
            
            print("Sistema de bandeja iniciado")
            
        except Exception as e:
            print(f"Error iniciando sistema de bandeja: {e}")
            # Si falla, mostrar ventana normalmente
            self.app.root.deiconify()
    
    def setup_tray_icon(self):
        """Configurar el icono de la bandeja"""
        try:
            # Cargar imagen
            if self.icon_path and os.path.exists(self.icon_path):
                image = Image.open(self.icon_path)
            else:
                # Crear imagen por defecto
                image = Image.new('RGB', (64, 64), color='black')
                draw = ImageDraw.Draw(image)
                draw.text((10, 25), "C", fill='green')
            
            # Crear menú
            menu = (
                pystray.MenuItem("Mostrar CySec Auditor", self.show_app),
                pystray.MenuItem("Dashboard", self.show_dashboard),
                pystray.MenuItem("Escaneo Rápido", self.quick_scan),
                pystray.MenuItem("Ver Alertas", self.show_alerts),
                pystray.MenuItem("---", None),  # Separador
                pystray.MenuItem("Configuración", self.show_config),
                pystray.MenuItem("Ayuda", self.show_help),
                pystray.MenuItem("---", None),  # Separador
                pystray.MenuItem("Salir", self.exit_app)
            )
            
            # Crear icono de la bandeja
            self.tray_icon = pystray.Icon(
                self.nombre_app,
                image,
                self.nombre_app,
                menu
            )
            
        except Exception as e:
            print(f"Error configurando icono de bandeja: {e}")
    
    def run_tray(self):
        """Ejecutar el icono de la bandeja"""
        try:
            if self.tray_icon:
                self.tray_icon.run()
        except Exception as e:
            print(f"Error ejecutando icono de bandeja: {e}")
    
    def show_app(self, icon=None, item=None):
        """Mostrar la aplicación principal"""
        try:
            # Traer al frente la ventana principal
            self.app.root.deiconify()
            self.app.root.lift()
            self.app.root.focus_force()
            
            # Restaurar si estaba minimizada
            self.app.root.state('normal')
            
        except Exception as e:
            print(f"Error mostrando aplicación: {e}")
    
    def show_dashboard(self, icon=None, item=None):
        """Mostrar dashboard"""
        try:
            self.show_app()
            self.app.mostrar_dashboard()
        except Exception as e:
            print(f"Error mostrando dashboard: {e}")
    
    def quick_scan(self, icon=None, item=None):
        """Ejecutar escaneo rápido desde la bandeja"""
        try:
            # Mostrar notificación
            self.show_notification("Escaneo Rápido", "Iniciando escaneo de seguridad...")
            
            # Ejecutar en segundo plano
            threading.Thread(target=self.execute_quick_scan, daemon=True).start()
            
        except Exception as e:
            print(f"Error en escaneo rápido: {e}")
    
    def execute_quick_scan(self):
        """Ejecutar escaneo rápido"""
        try:
            # Aquí iría la lógica del escaneo rápido
            time.sleep(2)  # Simular escaneo
            
            # Mostrar resultado
            self.show_notification("Escaneo Completo", "Escaneo rápido completado. Ver resultados en la aplicación.")
            
        except Exception as e:
            print(f"Error ejecutando escaneo: {e}")
    
    def show_alerts(self, icon=None, item=None):
        """Mostrar alertas"""
        try:
            self.show_app()
            if hasattr(self.app, 'sistema_alertas'):
                self.app.sistema_alertas.mostrar_ventana_alertas()
        except Exception as e:
            print(f"Error mostrando alertas: {e}")
    
    def show_config(self, icon=None, item=None):
        """Mostrar configuración"""
        try:
            self.show_app()
            self.app.mostrar_configuracion()
        except Exception as e:
            print(f"Error mostrando configuración: {e}")
    
    def show_help(self, icon=None, item=None):
        """Mostrar ayuda"""
        try:
            self.show_app()
            self.app.mostrar_ayuda()
        except Exception as e:
            print(f"Error mostrando ayuda: {e}")
    
    def exit_app(self, icon=None, item=None):
        """Salir de la aplicación"""
        try:
            # Confirmar salida
            if messagebox.askyesno("Salir", "¿Está seguro que desea salir de CySec Auditor?"):
                self.running = False
                
                # Detener icono de la bandeja
                if self.tray_icon:
                    self.tray_icon.stop()
                
                # Cerrar aplicación
                self.app.root.quit()
                sys.exit(0)
                
        except Exception as e:
            print(f"Error saliendo de la aplicación: {e}")
            sys.exit(1)
    
    def show_notification(self, title, message):
        """Mostrar notificación del sistema"""
        try:
            if self.tray_icon:
                self.tray_icon.notify(message, title)
            
            # También mostrar en consola para debugging
            print(f"Notificación: {title} - {message}")
            
        except Exception as e:
            print(f"Error mostrando notificación: {e}")
    
    def update_tray_icon(self, estado="normal"):
        """Actualizar icono de la bandeja según estado"""
        try:
            if not self.tray_icon:
                return
            
            # Crear nuevo icono según estado
            colors = {
                "normal": "green",
                "warning": "orange",
                "danger": "red",
                "scanning": "blue"
            }
            
            color = colors.get(estado, "green")
            
            # Crear nueva imagen
            image = Image.new('RGB', (64, 64), color='black')
            draw = ImageDraw.Draw(image)
            draw.ellipse([(10, 10), (54, 54)], fill=color, outline='white', width=2)
            
            # Actualizar icono
            self.tray_icon.icon = image
            
        except Exception as e:
            print(f"Error actualizando icono: {e}")
    
    def minimize_to_tray(self):
        """Minimizar a la bandeja"""
        try:
            # Ocultar ventana
            self.app.root.withdraw()
            
            # Mostrar notificación
            self.show_notification(
                "CySec Auditor", 
                "La aplicación se ha minimizado a la bandeja del sistema. "
                "Haga clic derecho en el icono para ver opciones."
            )
            
        except Exception as e:
            print(f"Error minimizando a bandeja: {e}")
    
    def restore_from_tray(self):
        """Restaurar desde la bandeja"""
        self.show_app()
    
    def check_alerts_badge(self):
        """Actualizar badge de alertas en el icono"""
        try:
            if hasattr(self.app, 'sistema_alertas'):
                alertas_no_leidas = sum(1 for a in self.app.sistema_alertas.alertas if not a['leida'])
                
                if alertas_no_leidas > 0:
                    # Cambiar a icono de alerta
                    self.update_tray_icon("warning")
                    
                    # Mostrar notificación si hay alertas críticas
                    alertas_criticas = sum(1 for a in self.app.sistema_alertas.alertas 
                                         if not a['leida'] and a['nivel'] == 'danger')
                    
                    if alertas_criticas > 0:
                        self.show_notification(
                            "ALERTA CRÍTICA", 
                            f"Hay {alertas_criticas} alertas críticas pendientes"
                        )
                else:
                    # Volver a icono normal
                    self.update_tray_icon("normal")
                    
        except Exception as e:
            print(f"Error verificando alertas: {e}")
    
    def setup_autostart(self):
        """Configurar inicio automático con Windows"""
        try:
            if sys.platform == "win32":
                import winreg
                
                # Ruta del ejecutable
                app_path = os.path.abspath(sys.argv[0])
                
                # Clave de registro para inicio automático
                key = winreg.HKEY_CURRENT_USER
                subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
                
                try:
                    # Abrir clave
                    reg_key = winreg.OpenKey(key, subkey, 0, winreg.KEY_WRITE)
                    
                    # Establecer valor
                    winreg.SetValueEx(reg_key, "CySec Auditor", 0, winreg.REG_SZ, app_path)
                    
                    # Cerrar clave
                    winreg.CloseKey(reg_key)
                    
                    return True
                    
                except WindowsError as e:
                    print(f"Error configurando inicio automático: {e}")
                    return False
            else:
                # Para Linux/macOS
                autostart_dir = os.path.expanduser("~/.config/autostart")
                if not os.path.exists(autostart_dir):
                    os.makedirs(autostart_dir)
                
                desktop_file = os.path.join(autostart_dir, "cysec-auditor.desktop")
                
                desktop_content = f"""[Desktop Entry]
Type=Application
Name=CySec Auditor
Exec={sys.executable} {os.path.abspath(sys.argv[0])}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
"""
                
                with open(desktop_file, 'w') as f:
                    f.write(desktop_content)
                
                return True
                
        except Exception as e:
            print(f"Error configurando inicio automático: {e}")
            return False
    
    def remove_autostart(self):
        """Remover inicio automático"""
        try:
            if sys.platform == "win32":
                import winreg
                
                key = winreg.HKEY_CURRENT_USER
                subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
                
                try:
                    reg_key = winreg.OpenKey(key, subkey, 0, winreg.KEY_WRITE)
                    winreg.DeleteValue(reg_key, "CySec Auditor")
                    winreg.CloseKey(reg_key)
                    return True
                except WindowsError:
                    return True  # Ya no existe
                    
            else:
                # Para Linux/macOS
                desktop_file = os.path.expanduser("~/.config/autostart/cysec-auditor.desktop")
                if os.path.exists(desktop_file):
                    os.remove(desktop_file)
                return True
                
        except Exception as e:
            print(f"Error removiendo inicio automático: {e}")
            return False
    
    def create_context_menu(self):
        """Crear menú contextual para el icono de la bandeja"""
        try:
            # Esto se maneja automáticamente por pystray
            pass
        except Exception as e:
            print(f"Error creando menú contextual: {e}")
    
    def on_tray_click(self, icon, item):
        """Manejador de clics en el icono de la bandeja"""
        try:
            if item.text == "Mostrar CySec Auditor":
                self.show_app()
            elif item.text == "Salir":
                self.exit_app()
        except Exception as e:
            print(f"Error en clic de bandeja: {e}")
    
    def stop(self):
        """Detener el sistema de bandeja"""
        try:
            self.running = False
            if self.tray_icon:
                self.tray_icon.stop()
        except Exception as e:
            print(f"Error deteniendo sistema de bandeja: {e}")