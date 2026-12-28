#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CySec Auditor v3.0 - Main Entry Point
Sistema de Auditoría de Seguridad Informática
"""

import sys
import os

# Agregar directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Función principal de la aplicación"""
    try:
        # Configurar inicio automático con Windows si se solicita
        if len(sys.argv) > 1 and sys.argv[1] == '--startup':
            from utils.config_manager import ConfigManager
            config = ConfigManager()
            config.set_startup_enabled(True)
        
        # Importar después de configurar el path
        from classes.app import HackerMenuApp
        from classes.sistema_tray import SystemTray
        import tkinter as tk
        
        # Crear ventana principal oculta
        root = tk.Tk()
        root.withdraw()  # Ocultar ventana principal
        
        # Iniciar aplicación principal
        app = HackerMenuApp(root)
        
        # Iniciar sistema de bandeja
        tray = SystemTray(app, "CySec Auditor", "assets/icon.ico")
        tray.start()
        
        # Manejar argumentos de línea de comandos
        if len(sys.argv) > 1:
            if sys.argv[1] == '--scan':
                # Escaneo automático desde línea de comandos
                app.escanear_red_automatico()
            elif sys.argv[1] == '--report':
                # Generar reporte desde línea de comandos
                app.generar_reporte_diario()
        
        # Iniciar loop principal
        root.mainloop()
        
    except Exception as e:
        print(f"Error crítico al iniciar la aplicación: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()