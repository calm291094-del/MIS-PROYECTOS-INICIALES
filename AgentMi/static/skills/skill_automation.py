# skills/skill_automation.py
"""
Automatización de workflows: integración con APIs, emails, Slack, DB.
Pipelines automáticos y triggers.
"""

import subprocess
import requests
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any, List
from .skill_utils import guardar_json, cargar_json, fecha_actual

class WorkflowAutomation:
    """Motor de automatización de workflows"""
    
    def __init__(self):
        self.triggers = []
        self.webhooks = {}
        self.scheduled_tasks = []
    
    def register_webhook(self, name: str, url: str, method: str = "POST"):
        """Registra un webhook para integraciones"""
        self.webhooks[name] = {"url": url, "method": method}
        return f"Webhook '{name}' registrado"
    
    def execute_pipeline(self, steps: List[Dict]) -> List[Any]:
        """Ejecuta un pipeline de acciones secuenciales"""
        results = []
        context = {}
        
        for step in steps:
            action = step.get("action")
            params = step.get("params", {})
            
            # Ejecutar según tipo de acción
            if action == "http_request":
                result = self._http_request(params)
            elif action == "send_email":
                result = self._send_email(params)
            elif action == "run_script":
                result = self._run_script(params)
            elif action == "update_json":
                result = self._update_json(params)
            else:
                result = {"error": f"Acción desconocida: {action}"}
            
            results.append(result)
            context[f"step_{len(results)}"] = result
        
        return results
    
    def _http_request(self, params: Dict) -> Dict:
        """Realiza petición HTTP"""
        try:
            url = params.get("url")
            method = params.get("method", "GET").upper()
            headers = params.get("headers", {})
            data = params.get("data", {})
            
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=10)
            else:
                return {"error": f"Método HTTP no soportado: {method}"}
            
            return {
                "status": response.status_code,
                "data": response.json() if response.text else {},
                "success": response.status_code < 400
            }
        except Exception as e:
            return {"error": str(e), "success": False}
    
    def _send_email(self, params: Dict) -> Dict:
        """Envía correo electrónico"""
        try:
            # Configuración SMTP (ajustar según tu proveedor)
            smtp_server = params.get("smtp_server", "smtp.gmail.com")
            smtp_port = params.get("smtp_port", 587)
            smtp_user = params.get("smtp_user", "tu_email@gmail.com")
            smtp_password = params.get("smtp_password", "tu_contraseña")
            
            msg = MIMEMultipart()
            msg["From"] = smtp_user
            msg["To"] = params.get("to")
            msg["Subject"] = params.get("subject", "Notificación Automática")
            
            body = params.get("body", "")
            msg.attach(MIMEText(body, "html" if "<html>" in body else "plain"))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
            server.quit()
            
            return {"success": True, "message": "Email enviado correctamente"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _run_script(self, params: Dict) -> Dict:
        """Ejecuta script externo"""
        try:
            script_path = params.get("script_path")
            args = params.get("args", [])
            
            result = subprocess.run(
                ["python", script_path] + args,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _update_json(self, params: Dict) -> Dict:
        """Actualiza archivo JSON"""
        try:
            file_path = params.get("file_path")
            data = params.get("data", {})
            operation = params.get("operation", "merge")
            
            current_data = cargar_json(file_path, default={})
            
            if operation == "merge":
                if isinstance(current_data, dict) and isinstance(data, dict):
                    current_data.update(data)
                else:
                    current_data = data
            elif operation == "replace":
                current_data = data
            elif operation == "append":
                if isinstance(current_data, list):
                    current_data.append(data)
                else:
                    current_data = [current_data, data]
            
            guardar_json(file_path, current_data)
            return {"success": True, "message": f"Archivo {file_path} actualizado"}
        except Exception as e:
            return {"success": False, "error": str(e)}

automation = WorkflowAutomation()

def automation_command(mensaje: str) -> str:
    """Comandos de automatización"""
    
    # Registrar webhook
    if "webhook registrar" in mensaje:
        partes = mensaje.split()
        if len(partes) >= 3:
            nombre = partes[2]
            # Extraer URL del mensaje
            import re
            url_match = re.search(r'https?://[^\s]+', mensaje)
            if url_match:
                url = url_match.group(0)
                result = automation.register_webhook(nombre, url)
                return f"✅ {result}"
        return "❌ Uso: webhook registrar [nombre] [URL]"
    
    # Ejecutar pipeline
    if "pipeline ejecutar" in mensaje:
        # Pipeline predefinido de ejemplo
        pipeline = [
            {
                "action": "http_request",
                "params": {
                    "url": "https://api.ejemplo.com/data",
                    "method": "GET"
                }
            },
            {
                "action": "update_json",
                "params": {
                    "file_path": "datos_api",
                    "data": {"fecha_consulta": fecha_actual()},
                    "operation": "merge"
                }
            }
        ]
        
        results = automation.execute_pipeline(pipeline)
        
        resp = "⚙️ **Pipeline Ejecutado**\n\n"
        for i, result in enumerate(results):
            status = "✅" if result.get("success", False) else "❌"
            resp += f"{status} Paso {i+1}: {result.get('message', result.get('error', 'Completado'))}\n"
        
        return resp
    
    # Enviar notificación automática
    if "notificar" in mensaje:
        # Extraer mensaje y destinatario
        import re
        dest_match = re.search(r'para\s+(\S+@\S+|\S+)', mensaje)
        msg_match = re.search(r'mensaje\s+(.+?)(?:\s+para|\s*$)', mensaje)
        
        if dest_match and msg_match:
            destinatario = dest_match.group(1)
            mensaje_texto = msg_match.group(1)
            
            result = automation._send_email({
                "to": destinatario,
                "subject": "Notificación Automática",
                "body": f"""
                <html>
                <body>
                <h2>📢 Notificación Automática</h2>
                <p>{mensaje_texto}</p>
                <hr>
                <small>Generado por sistema multi-agente | {fecha_actual()}</small>
                </body>
                </html>
                """,
                "smtp_user": "tu_email@gmail.com",  # Configurar
                "smtp_password": "tu_password"       # Configurar
            })
            
            if result.get("success"):
                return f"✅ Notificación enviada a {destinatario}"
            else:
                return f"❌ Error al enviar: {result.get('error')}"
        
        return "❌ Uso: notificar mensaje [texto] para [email]"
    
    # Programar tarea recurrente
    if "programar" in mensaje:
        # Guardar tarea programada
        tareas = cargar_json("tareas_programadas", default={"tareas": []})
        
        import re
        frecuencia = re.search(r'cada\s+(\d+)\s*(horas|días|minutos)', mensaje)
        accion = re.search(r'ejecutar\s+(.+)', mensaje)
        
        if frecuencia and accion:
            nueva_tarea = {
                "id": len(tareas["tareas"]) + 1,
                "frecuencia": int(frecuencia.group(1)),
                "unidad": frecuencia.group(2),
                "accion": accion.group(1),
                "creada": fecha_actual(),
                "ultima_ejecucion": None
            }
            tareas["tareas"].append(nueva_tarea)
            guardar_json("tareas_programadas", tareas)
            return f"✅ Tarea programada: cada {nueva_tarea['frecuencia']} {nueva_tarea['unidad']} → {nueva_tarea['accion']}"
        
        return "❌ Uso: programar cada [número] [horas/días/minutos] ejecutar [acción]"
    
    # Listar automatizaciones
    if "lista automatizaciones" in mensaje or "lista tareas" in mensaje:
        tareas = cargar_json("tareas_programadas", default={"tareas": []})
        webhooks = automation.webhooks
        
        resp = "🤖 **AUTOMATIZACIONES ACTIVAS**\n\n"
        resp += "📋 **Tareas Programadas:**\n"
        for t in tareas.get("tareas", []):
            resp += f"  • [{t['id']}] Cada {t['frecuencia']} {t['unidad']}: {t['accion']}\n"
        
        resp += "\n🔗 **Webhooks Registrados:**\n"
        for name, info in webhooks.items():
            resp += f"  • {name}: {info['url']}\n"
        
        if not tareas.get("tareas") and not webhooks:
            resp += "  No hay automatizaciones configuradas\n"
        
        return resp
    
    return """
⚡ **AUTOMATIZACIÓN DE WORKFLOWS**

Comandos:
• `webhook registrar [nombre] [URL]` - Registra endpoint de integración
• `pipeline ejecutar` - Ejecuta pipeline de ejemplo
• `notificar mensaje [texto] para [email]` - Envía notificación
• `programar cada [n] [horas/días/minutos] ejecutar [acción]` - Tarea recurrente
• `lista automatizaciones` - Ver todas las automatizaciones

Integraciones: HTTP APIs, Email, Scripts Python, JSON updates
"""

skill_automation = automation_command