import tkinter as tk
from tkinter import messagebox, scrolledtext, filedialog
from datetime import datetime
import json
import os

COLORES = {
    'fondo': '#0a0a0a',
    'panel': '#111111',
    'texto': '#ffffff',
    'texto_secundario': '#cccccc',
    'peligro': '#ff003c',
    'alerta': '#ff9900',
    'exito': '#00ff41',
}

class SistemaAlertas:
    def __init__(self, app):
        self.app = app
        self.alertas = []
        self.badge_label = None
        
        # Cargar alertas guardadas
        self.cargar_alertas()
    
    def nueva_alerta(self, nivel, mensaje):
        """Registrar una nueva alerta"""
        alerta = {
            'timestamp': datetime.now(),
            'nivel': nivel,
            'mensaje': mensaje,
            'leida': False
        }
        self.alertas.append(alerta)
        self.actualizar_badge()
        
        # Guardar alerta
        self.guardar_alerta(alerta)
        
        # Mostrar notificación si es crítica
        if nivel == 'danger':
            self.mostrar_notificacion("ALERTA CRÍTICA", mensaje)
        elif nivel == 'warning':
            self.mostrar_notificacion("ADVERTENCIA", mensaje)
    
    def mostrar_notificacion(self, titulo, mensaje):
        """Mostrar notificación del sistema"""
        try:
            # En Windows, usar sistema de notificaciones
            if os.name == 'nt':
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(
                    titulo,
                    mensaje,
                    duration=5,
                    icon_path="assets/icon.ico" if os.path.exists("assets/icon.ico") else None,
                    threaded=True
                )
            else:
                # En otros sistemas, usar messagebox
                messagebox.showwarning(titulo, mensaje)
        except:
            # Fallback a messagebox
            messagebox.showwarning(titulo, mensaje)
    
    def actualizar_badge(self):
        """Actualizar indicador de alertas"""
        if self.badge_label:
            no_leidas = sum(1 for a in self.alertas if not a['leida'])
            if no_leidas > 0:
                self.badge_label.config(text=f"⚠️{no_leidas}", fg=COLORES['peligro'])
            else:
                self.badge_label.config(text="", fg=COLORES['texto'])
    
    def mostrar_ventana_alertas(self):
        """Mostrar ventana de alertas"""
        ventana = tk.Toplevel(self.app.root)
        ventana.title("⚠️ ALERTAS DEL SISTEMA")
        ventana.geometry("600x500")
        ventana.configure(bg=COLORES['fondo'])
        
        main_frame = tk.Frame(ventana, bg=COLORES['fondo'], padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        tk.Label(
            main_frame,
            text="⚠️ ALERTAS DEL SISTEMA",
            bg=COLORES['fondo'],
            fg=COLORES['peligro'],
            font=('Consolas', 14, 'bold')
        ).pack(pady=(0, 10))
        
        # Filtros
        filter_frame = tk.Frame(main_frame, bg=COLORES['fondo'])
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.filtro_nivel = tk.StringVar(value="Todas")
        
        tk.Label(
            filter_frame,
            text="Filtrar por:",
            bg=COLORES['fondo'],
            fg=COLORES['texto'],
            font=('Consolas', 9)
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        niveles = ["Todas", "danger", "warning", "info"]
        for nivel in niveles:
            tk.Radiobutton(
                filter_frame,
                text=nivel.title(),
                variable=self.filtro_nivel,
                value=nivel,
                bg=COLORES['fondo'],
                fg=COLORES['texto'],
                selectcolor=COLORES['panel'],
                activebackground=COLORES['fondo'],
                activeforeground=COLORES['texto'],
                command=self.filtrar_alertas
            ).pack(side=tk.LEFT, padx=5)
        
        # Lista de alertas
        alertas_frame = tk.Frame(main_frame, bg=COLORES['panel'])
        alertas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.text_alertas = scrolledtext.ScrolledText(
            alertas_frame,
            wrap=tk.WORD,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=10
        )
        self.text_alertas.pack(fill=tk.BOTH, expand=True)
        
        # Mostrar alertas
        self.actualizar_lista_alertas()
        
        # Botones
        btn_frame = tk.Frame(main_frame, bg=COLORES['fondo'], pady=10)
        btn_frame.pack(fill=tk.X)
        
        tk.Button(
            btn_frame,
            text="✅ Marcar todas como leídas",
            command=self.marcar_todas_leidas,
            bg=COLORES['exito'],
            fg=COLORES['fondo'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="🗑️ Limpiar alertas",
            command=lambda: self.limpiar_alertas(ventana),
            bg=COLORES['peligro'],
            fg=COLORES['fondo'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="💾 Exportar",
            command=self.exportar_alertas,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="❌ Cerrar",
            command=ventana.destroy,
            bg=COLORES['panel'],
            fg=COLORES['texto'],
            font=('Consolas', 9),
            relief='flat',
            padx=10,
            pady=5
        ).pack(side=tk.RIGHT, padx=5)
    
    def actualizar_lista_alertas(self):
        """Actualizar lista de alertas en el widget de texto"""
        self.text_alertas.delete('1.0', tk.END)
        
        filtro = self.filtro_nivel.get()
        alertas_filtradas = self.alertas
        
        if filtro != "Todas":
            alertas_filtradas = [a for a in self.alertas if a['nivel'] == filtro]
        
        if not alertas_filtradas:
            self.text_alertas.insert(tk.END, "No hay alertas para mostrar.\n")
            self.text_alertas.tag_configure('centrado', justify='center')
            self.text_alertas.tag_add('centrado', '1.0', 'end')
        else:
            for alerta in reversed(alertas_filtradas):  # Más recientes primero
                self.mostrar_alerta_en_texto(alerta)
        
        self.text_alertas.config(state='disabled')
    
    def mostrar_alerta_en_texto(self, alerta):
        """Mostrar una alerta en el widget de texto"""
        timestamp = alerta['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        nivel = alerta['nivel']
        mensaje = alerta['mensaje']
        leida = alerta['leida']
        
        # Configurar colores según nivel
        color_nivel = {
            'danger': COLORES['peligro'],
            'warning': COLORES['alerta'],
            'info': COLORES['exito']
        }.get(nivel, COLORES['texto'])
        
        # Insertar timestamp
        self.text_alertas.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        self.text_alertas.tag_config('timestamp', 
                                   foreground=COLORES['texto_secundario'],
                                   font=('Consolas', 8))
        
        # Insertar nivel
        nivel_text = nivel.upper()
        if not leida:
            nivel_text = "🆕 " + nivel_text
        
        self.text_alertas.insert(tk.END, f"{nivel_text}: ", 'nivel')
        self.text_alertas.tag_config('nivel', 
                                   foreground=color_nivel,
                                   font=('Consolas', 9, 'bold'))
        
        # Insertar mensaje
        self.text_alertas.insert(tk.END, f"{mensaje}\n", 'mensaje')
        self.text_alertas.tag_config('mensaje', 
                                   foreground=COLORES['texto'],
                                   font=('Consolas', 9))
        
        # Separador
        self.text_alertas.insert(tk.END, "-"*60 + "\n")
    
    def filtrar_alertas(self):
        """Filtrar alertas por nivel"""
        self.actualizar_lista_alertas()
    
    def marcar_todas_leidas(self):
        """Marcar todas las alertas como leídas"""
        for alerta in self.alertas:
            alerta['leida'] = True
        self.actualizar_badge()
        self.actualizar_lista_alertas()
        self.guardar_todas_alertas()
    
    def limpiar_alertas(self, ventana=None):
        """Limpiar todas las alertas"""
        if messagebox.askyesno("Confirmar", "¿Eliminar todas las alertas?"):
            self.alertas = []
            self.actualizar_badge()
            self.eliminar_archivo_alertas()
            if ventana:
                ventana.destroy()
            messagebox.showinfo("Éxito", "Alertas eliminadas")
    
    def exportar_alertas(self):
        """Exportar alertas a archivo"""
        try:
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"alertas_{fecha}.txt"
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[
                    ("Text files", "*.txt"),
                    ("JSON files", "*.json"),
                    ("CSV files", "*.csv"),
                    ("All files", "*.*")
                ],
                initialfile=nombre_archivo
            )
            
            if file_path:
                if file_path.endswith('.json'):
                    self.exportar_json(file_path)
                elif file_path.endswith('.csv'):
                    self.exportar_csv(file_path)
                else:
                    self.exportar_txt(file_path)
                
                messagebox.showinfo("Éxito", f"Alertas exportadas a:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando alertas: {str(e)}")
    
    def exportar_txt(self, file_path):
        """Exportar alertas como texto"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("ALERTAS DEL SISTEMA - CySec Auditor\n")
            f.write("="*60 + "\n\n")
            
            for alerta in self.alertas:
                timestamp = alerta['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
                nivel = alerta['nivel'].upper()
                mensaje = alerta['mensaje']
                leida = "LEÍDA" if alerta['leida'] else "NO LEÍDA"
                
                f.write(f"[{timestamp}] {nivel} ({leida}): {mensaje}\n")
    
    def exportar_json(self, file_path):
        """Exportar alertas como JSON"""
        alertas_serializables = []
        for alerta in self.alertas:
            alerta_serializable = {
                'timestamp': alerta['timestamp'].isoformat(),
                'nivel': alerta['nivel'],
                'mensaje': alerta['mensaje'],
                'leida': alerta['leida']
            }
            alertas_serializables.append(alerta_serializable)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(alertas_serializables, f, indent=2, ensure_ascii=False)
    
    def exportar_csv(self, file_path):
        """Exportar alertas como CSV"""
        import csv
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Fecha', 'Hora', 'Nivel', 'Mensaje', 'Leída'])
            
            for alerta in self.alertas:
                timestamp = alerta['timestamp']
                fecha = timestamp.strftime("%Y-%m-%d")
                hora = timestamp.strftime("%H:%M:%S")
                nivel = alerta['nivel']
                mensaje = alerta['mensaje']
                leida = "Sí" if alerta['leida'] else "No"
                
                writer.writerow([fecha, hora, nivel, mensaje, leida])
    
    def cargar_alertas(self):
        """Cargar alertas guardadas"""
        try:
            if os.path.exists("alertas.json"):
                with open("alertas.json", 'r', encoding='utf-8') as f:
                    alertas_data = json.load(f)
                
                for alerta_data in alertas_data:
                    alerta = {
                        'timestamp': datetime.fromisoformat(alerta_data['timestamp']),
                        'nivel': alerta_data['nivel'],
                        'mensaje': alerta_data['mensaje'],
                        'leida': alerta_data['leida']
                    }
                    self.alertas.append(alerta)
                
                print(f"Cargadas {len(self.alertas)} alertas desde archivo")
        except Exception as e:
            print(f"Error cargando alertas: {e}")
    
    def guardar_alerta(self, alerta):
        """Guardar una alerta en archivo"""
        try:
            alertas_guardadas = []
            
            # Cargar alertas existentes
            if os.path.exists("alertas.json"):
                with open("alertas.json", 'r', encoding='utf-8') as f:
                    alertas_guardadas = json.load(f)
            
            # Agregar nueva alerta
            alerta_serializable = {
                'timestamp': alerta['timestamp'].isoformat(),
                'nivel': alerta['nivel'],
                'mensaje': alerta['mensaje'],
                'leida': alerta['leida']
            }
            alertas_guardadas.append(alerta_serializable)
            
            # Mantener solo las últimas 100 alertas
            if len(alertas_guardadas) > 100:
                alertas_guardadas = alertas_guardadas[-100:]
            
            # Guardar
            with open("alertas.json", 'w', encoding='utf-8') as f:
                json.dump(alertas_guardadas, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"Error guardando alerta: {e}")
    
    def guardar_todas_alertas(self):
        """Guardar todas las alertas"""
        try:
            alertas_serializables = []
            for alerta in self.alertas:
                alerta_serializable = {
                    'timestamp': alerta['timestamp'].isoformat(),
                    'nivel': alerta['nivel'],
                    'mensaje': alerta['mensaje'],
                    'leida': alerta['leida']
                }
                alertas_serializables.append(alerta_serializable)
            
            with open("alertas.json", 'w', encoding='utf-8') as f:
                json.dump(alertas_serializables, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"Error guardando todas las alertas: {e}")
    
    def eliminar_archivo_alertas(self):
        """Eliminar archivo de alertas"""
        try:
            if os.path.exists("alertas.json"):
                os.remove("alertas.json")
        except:
            pass
    
    def estadisticas_alertas(self):
        """Obtener estadísticas de alertas"""
        total = len(self.alertas)
        no_leidas = sum(1 for a in self.alertas if not a['leida'])
        peligro = sum(1 for a in self.alertas if a['nivel'] == 'danger')
        advertencia = sum(1 for a in self.alertas if a['nivel'] == 'warning')
        info = sum(1 for a in self.alertas if a['nivel'] == 'info')
        
        return {
            'total': total,
            'no_leidas': no_leidas,
            'peligro': peligro,
            'advertencia': advertencia,
            'info': info
        }