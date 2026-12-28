import json
import os
import sys
import winreg  # Solo para Windows

class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.config = self.cargar_configuracion()
    
    def cargar_configuracion(self):
        """Cargar configuración desde archivo"""
        config_default = {
            'empresa': '',
            'departamento': '',
            'responsable': 'Carlos Andrés Lorenzo Marro',
            'cargo': 'Responsable de Seguridad Informática',
            'rango_ip': '192.168.1.0/24',
            'hora_escaneo': '22:00',
            'email_reporte': '',
            'inicio_windows': False,
            'auto_escaneo': False,
            'theme': 'hacker',
            'ultimo_escaneo': '',
            'alertas_habilitadas': True,
            'reporte_automatico': True
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_cargada = json.load(f)
                    # Combinar con valores por defecto
                    for key, value in config_default.items():
                        if key not in config_cargada:
                            config_cargada[key] = value
                    return config_cargada
            else:
                return config_default
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            return config_default
    
    def guardar_config(self):
        """Guardar configuración"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando configuración: {e}")
            return False
    
    def set_startup_enabled(self, enabled):
        """Configurar inicio automático con Windows"""
        if sys.platform != "win32":
            return False
        
        try:
            app_path = os.path.abspath(sys.argv[0])
            
            key = winreg.HKEY_CURRENT_USER
            subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            if enabled:
                # Agregar al inicio
                reg_key = winreg.OpenKey(key, subkey, 0, winreg.KEY_WRITE)
                winreg.SetValueEx(reg_key, "CySec Auditor", 0, winreg.REG_SZ, f'"{app_path}" --minimized')
                winreg.CloseKey(reg_key)
                
                # Actualizar configuración
                self.config['inicio_windows'] = True
                self.guardar_config()
                
                return True
            else:
                # Remover del inicio
                try:
                    reg_key = winreg.OpenKey(key, subkey, 0, winreg.KEY_WRITE)
                    winreg.DeleteValue(reg_key, "CySec Auditor")
                    winreg.CloseKey(reg_key)
                    
                    # Actualizar configuración
                    self.config['inicio_windows'] = False
                    self.guardar_config()
                    
                    return True
                except WindowsError:
                    # El valor no existe
                    self.config['inicio_windows'] = False
                    self.guardar_config()
                    return True
                    
        except Exception as e:
            print(f"Error configurando inicio automático: {e}")
            return False
    
    def is_startup_enabled(self):
        """Verificar si está configurado para inicio automático"""
        if sys.platform != "win32":
            return self.config.get('inicio_windows', False)
        
        try:
            key = winreg.HKEY_CURRENT_USER
            subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            reg_key = winreg.OpenKey(key, subkey, 0, winreg.KEY_READ)
            try:
                winreg.QueryValueEx(reg_key, "CySec Auditor")
                winreg.CloseKey(reg_key)
                return True
            except WindowsError:
                winreg.CloseKey(reg_key)
                return False
        except:
            return self.config.get('inicio_windows', False)
    
    def get(self, key, default=None):
        """Obtener valor de configuración"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Establecer valor de configuración"""
        self.config[key] = value
        return self.guardar_config()
    
    def update(self, updates):
        """Actualizar múltiples valores"""
        self.config.update(updates)
        return self.guardar_config()