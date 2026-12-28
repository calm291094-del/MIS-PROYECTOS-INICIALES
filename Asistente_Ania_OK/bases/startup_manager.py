import os
import sys
import winreg
import winshell
from win32com.client import Dispatch
from pathlib import Path

class StartupManager:
    def __init__(self, app_name, app_path):
        self.app_name = app_name
        self.app_path = app_path
        
        # Ruta del acceso directo en el inicio
        startup_folder = winshell.startup()
        self.shortcut_path = os.path.join(startup_folder, f"{app_name}.lnk")
    
    def enable(self):
        """Habilitar ejecución al inicio de Windows"""
        try:
            # Verificar si ya existe
            if self.is_enabled():
                return True
            
            # Crear acceso directo
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(self.shortcut_path)
            
            # Configurar acceso directo
            if getattr(sys, 'frozen', False):
                # Modo EXE
                shortcut.Targetpath = sys.executable
                shortcut.Arguments = ''
            else:
                # Modo desarrollo
                shortcut.Targetpath = sys.executable
                shortcut.Arguments = f'"{self.app_path}"'
            
            shortcut.WorkingDirectory = str(Path(self.app_path).parent)
            shortcut.IconLocation = sys.executable
            shortcut.save()
            
            print(f"✅ Inicio automático habilitado: {self.shortcut_path}")
            return True
            
        except Exception as e:
            print(f"⚠️ Error al crear acceso directo: {e}")
            
            # Método alternativo usando registro (requiere admin)
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0, winreg.KEY_SET_VALUE
                )
                
                if getattr(sys, 'frozen', False):
                    # Modo EXE
                    command = f'"{sys.executable}"'
                else:
                    # Modo desarrollo
                    command = f'"{sys.executable}" "{self.app_path}"'
                
                winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, command)
                winreg.CloseKey(key)
                
                print(f"✅ Inicio automático habilitado (registro)")
                return True
                
            except Exception as reg_error:
                print(f"❌ Error al habilitar inicio automático (registro): {reg_error}")
                return False
    
    def disable(self):
        """Deshabilitar ejecución al inicio de Windows"""
        try:
            # Eliminar acceso directo si existe
            if os.path.exists(self.shortcut_path):
                os.remove(self.shortcut_path)
                print(f"🗑️ Acceso directo eliminado: {self.shortcut_path}")
            
            # Eliminar del registro
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Run",
                    0, winreg.KEY_SET_VALUE
                )
                winreg.DeleteValue(key, self.app_name)
                winreg.CloseKey(key)
                print("🗑️ Entrada de registro eliminada")
            except WindowsError:
                pass  # La clave no existía
            except Exception as e:
                print(f"⚠️ Error eliminando del registro: {e}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error al deshabilitar inicio automático: {e}")
            return False
    
    def is_enabled(self):
        """Verificar si está habilitado el inicio automático"""
        # Verificar acceso directo
        if os.path.exists(self.shortcut_path):
            return True
        
        # Verificar registro
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ
            )
            try:
                value, _ = winreg.QueryValueEx(key, self.app_name)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except WindowsError:
            return False
        except Exception as e:
            print(f"⚠️ Error verificando inicio automático: {e}")
            return False
    
    def get_status(self):
        """Obtener estado detallado del inicio automático"""
        status = {
            "enabled": False,
            "method": None,
            "path": None
        }
        
        # Verificar acceso directo
        if os.path.exists(self.shortcut_path):
            status["enabled"] = True
            status["method"] = "shortcut"
            status["path"] = self.shortcut_path
            return status
        
        # Verificar registro
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ
            )
            try:
                value, _ = winreg.QueryValueEx(key, self.app_name)
                winreg.CloseKey(key)
                status["enabled"] = True
                status["method"] = "registry"
                status["path"] = value
                return status
            except FileNotFoundError:
                winreg.CloseKey(key)
        except:
            pass
        
        return status