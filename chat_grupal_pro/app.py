import os
import sys
import random
from typing import List, Dict
from flask import Flask, render_template, request, jsonify
import requests
from g4f.client import Client as G4FClient

# === IMPORTACIONES CORREGIDAS (desde carpeta core) ===
from config import *
from core.personajes import PERSONAJES
from core.memoria import MemoriaChat

# === CONFIGURACIÓN FLASK ===
app = Flask(__name__)

# Función para detectar conexión a internet
def hay_internet():
    try:
        # Intenta conectar con Google con un timeout de 3 segundos
        requests.get("http://www.google.com", timeout=3)
        return True
    except:
        return False
    
# === INICIALIZACIÓN DE CLIENTES DE API ===
client = None
motor_local = None

if PROVEEDOR == "openai":
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        print("✅ Cliente OpenAI inicializado.")
    except ImportError:
        print("❌ Error: Falta instalar la librería openai. Ejecuta: pip install openai")

elif PROVEEDOR == "ollama":
    import requests
    OLLAMA_URL = f"{OLLAMA_BASE_URL}/api/generate"
    print("✅ Modo Ollama seleccionado.")

elif PROVEEDOR == "local":
    try:
        from core.motor_ia import MotorIA
        # Usamos la ruta definida en config.py
        motor_local = MotorIA(modelo_path=MODELO_LOCAL_PATH)
        if not motor_local.modelo_cargado:
            print("⚠️ El modelo local no se cargó correctamente. Verifica la ruta en config.py.")
    except Exception as e:
        print(f"❌ Error crítico al iniciar MotorIA local: {e}")

else:
    print("⚠️ No se ha definido un PROVEEDOR válido en config.py (openai, ollama, local)")

class PersonajeVirtual:
    def __init__(self, id_personaje: str, memoria: MemoriaChat):
        self.id = id_personaje
        self.info = PERSONAJES[id_personaje]
        self.memoria = memoria
        self.historial_mensajes = []
        
        contexto_guardado = self.memoria.obtener_contexto_personaje(self.id)
        if contexto_guardado:
            self.historial_mensajes.append({
                "role": "system",
                "content": f"Contexto previo: {contexto_guardado}"
            })
    
    def _obtener_respuesta_api(self, mensajes: List[Dict], mensaje_usuario: str, contexto_grupo: List[Dict] = None) -> str:
        """Obtener respuesta según el proveedor configurado"""
        
        if PROVEEDOR == "openai":
            try:
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=mensajes,
                    max_tokens=500,
                    temperature=0.7
                )
                return response.choices[0].message.content
            except Exception as e:
                return f"⚠️ Error OpenAI: {str(e)}"
        
        elif PROVEEDOR == "ollama":
            try:
                import requests
                prompt = "\n".join([f"{m['role']}: {m['content']}" for m in mensajes])
                payload = {
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.7, "num_predict": 500}
                }
                response = requests.post(OLLAMA_URL, json=payload)
                response.raise_for_status()
                return response.json().get("response", "Sin respuesta")
            except Exception as e:
                return f"⚠️ Error Ollama: {str(e)}"
        
        elif PROVEEDOR == "local":
            if motor_local and motor_local.modelo_cargado:
                # Usamos el método del motor local que maneja su propio formato de prompt
                return motor_local.generar_respuesta(
                    prompt_sistema=self.info["prompt_sistema"],
                    historial=self.historial_mensajes,
                    mensaje_usuario=mensaje_usuario,
                    contexto_grupo=contexto_grupo
                )
            else:
                return "⚠️ Motor local no disponible o modelo no cargado."
        
        return "⚠️ Proveedor no configurado."
    
    def responder(self, mensaje_usuario: str, contexto_grupo: List[Dict] = None) -> str:
        # Construcción de mensajes para APIs estilo chat (OpenAI/Ollama)
        mensajes = [{"role": "system", "content": self.info["prompt_sistema"]}]
        mensajes.extend(self.historial_mensajes[-10:])
        
        if contexto_grupo:
            contexto_texto = "\n".join([f"{ctx['personaje']}: {ctx['contenido']}" for ctx in contexto_grupo[-5:]])
            mensajes.append({"role": "user", "content": f"CONTEXTO GRUPAL:\n{contexto_texto}\n\nTU RESPUESTA:"})
        
        mensajes.append({"role": "user", "content": mensaje_usuario})
        mensajes = mensajes[-15:]
        
        # Llamada unificada
        respuesta = self._obtener_respuesta_api(mensajes, mensaje_usuario, contexto_grupo)
        
        # Guardar en historial
        self.historial_mensajes.append({"role": "user", "content": mensaje_usuario})
        self.historial_mensajes.append({"role": "assistant", "content": respuesta})
        
        self.memoria.guardar_mensaje(self.id, mensaje_usuario, "usuario")
        self.memoria.guardar_mensaje(self.id, respuesta, "personaje")
        
        return respuesta

    def responder_a_grupo(self, mensajes_grupo: List[Dict]) -> str:
        # Simplificado para usar la lógica central
        mensajes = [{"role": "system", "content": self.info["prompt_sistema"]}]
        contexto_grupo_str = "\n".join([f"{m['personaje']}: {m['contenido']}" for m in mensajes_grupo[-10:]])
        prompt_usuario = f"CHAT GRUPAL:\n{contexto_grupo_str}\n\nSi es relevante responde. Si no, di 'Paso'."
        
        mensajes.append({"role": "user", "content": prompt_usuario})
        
        # Forzamos paso si el modelo local falla mucho o para ahorrar tokens
        # Aquí llamamos con el contexto específico
        respuesta = self._obtener_respuesta_api(mensajes, prompt_usuario, mensajes_grupo)
        
        # Si respuesta es None, la convertimos en cadena vacía para evitar el error
        respuesta_str = respuesta if respuesta else ""

        if respuesta_str.lower().strip() not in ["paso", "pass", "...", ""]:
            return None
            
        self.historial_mensajes.append({"role": "assistant", "content": respuesta})
        self.memoria.guardar_mensaje(self.id, respuesta, "personaje")
        return respuesta

def generar_respuesta_ia(self, mensaje_usuario):
    # Verificamos internet
    if hay_internet():
        try:
            client = G4FClient()
            # Usamos un modelo gratuito común como gpt-3.5-turbo o similar
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"Eres {self.nombre}. {self.personalidad}"},
                    {"role": "user", "content": mensaje_usuario}
                ]
            )
            # Devolvemos el contenido o un string vacío si falla
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error con la IA gratuita: {e}")
            return "Lo siento, tuve un problema al conectar con mi cerebro digital."
    else:
        return "No tengo internet para pensar una respuesta compleja ahora mismo."

class ChatGrupal:
    def __init__(self):
        self.memoria = MemoriaChat()
        self.personajes_activos: Dict[str, PersonajeVirtual] = {}
        self.historial_grupo: List[Dict] = []
        
        # Activar personaje por defecto
        self.activar_personaje("carlos_virtual")
    
    def activar_personaje(self, id_personaje: str) -> Dict:
        if id_personaje not in PERSONAJES:
            return {"status": "error", "message": f"Personaje '{id_personaje}' no existe"}
        if id_personaje in self.personajes_activos:
            return {"status": "warning", "message": f"{id_personaje} ya está activo"}
        
        self.personajes_activos[id_personaje] = PersonajeVirtual(id_personaje, self.memoria)
        return {"status": "success", "message": f"{PERSONAJES[id_personaje]['nombre']} activado"}
    
    def desactivar_personaje(self, id_personaje: str) -> Dict:
        if id_personaje not in self.personajes_activos:
            return {"status": "error", "message": f"{id_personaje} no está activo"}
        
        del self.personajes_activos[id_personaje]
        return {"status": "success", "message": f"{PERSONAJES[id_personaje]['nombre']} desactivado"}
    
    def get_estado(self) -> List[Dict]:
        estado = []
        for id_p, info in PERSONAJES.items():
            estado.append({
                "id": id_p,
                "nombre": info['nombre'],
                "emoji": info['emoji'],
                "activo": id_p in self.personajes_activos
            })
        return estado

    def procesar_mensaje(self, mensaje: str, personaje_especifico: str = None) -> List[Dict]:
        respuestas = []
        self.historial_grupo.append({"personaje": "usuario", "contenido": mensaje})
        self.memoria.guardar_mensaje("usuario", mensaje, "usuario")
        
        if personaje_especifico:
            if personaje_especifico in self.personajes_activos:
                resp = self.personajes_activos[personaje_especifico].responder(mensaje, self.historial_grupo)
                self.historial_grupo.append({"personaje": personaje_especifico, "contenido": resp})
                respuestas.append({"personaje": personaje_especifico, "contenido": resp})
        else:
            for id_p, p in self.personajes_activos.items():
                resp = p.responder(mensaje, self.historial_grupo)
                self.historial_grupo.append({"personaje": id_p, "contenido": resp})
                respuestas.append({"personaje": id_p, "contenido": resp})
        
        # Respuestas espontáneas (solo si hay varios activos)
        if len(self.personajes_activos) > 1:
            for id_p, p in self.personajes_activos.items():
                if random.random() < 0.2:
                    resp = p.responder_a_grupo(self.historial_grupo)
                    if resp:
                        self.historial_grupo.append({"personaje": id_p, "contenido": resp})
                        respuestas.append({"personaje": id_p, "contenido": resp})
        
        return respuestas

# Instanciar chat global
chat = ChatGrupal()

# === RUTAS FLASK ===

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/estado', methods=['GET'])
def api_estado():
    return jsonify(chat.get_estado())

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    mensaje = data.get('mensaje', '').strip()
    
    if not mensaje:
        return jsonify({"error": "Mensaje vacío"}), 400
    
    if mensaje.startswith("/"):
        partes = mensaje.split()
        cmd = partes[0].lower()
        
        if cmd == "/activar" and len(partes) > 1:
            res = chat.activar_personaje(partes[1])
            return jsonify({"tipo": "sistema", "mensaje": res['message']})
        elif cmd == "/desactivar" and len(partes) > 1:
            res = chat.desactivar_personaje(partes[1])
            return jsonify({"tipo": "sistema", "mensaje": res['message']})
        elif cmd == "/lista":
            return jsonify({"tipo": "sistema", "mensaje": "Usa el panel lateral para ver personajes."})
        else:
            return jsonify({"tipo": "sistema", "mensaje": "Comando no reconocido."})
    
    personaje_objetivo = None
    if mensaje.startswith("@"):
        partes = mensaje[1:].split(" ", 1)
        if len(partes) == 2:
            personaje_objetivo = partes[0]
            mensaje = partes[1]
    
    respuestas = chat.procesar_mensaje(mensaje, personaje_objetivo)
    return jsonify({"tipo": "respuestas", "data": respuestas})

if __name__ == "__main__":
    if not os.path.exists("templates"):
        os.makedirs("templates")
    print("🚀 Servidor iniciado en http://127.0.0.1:5100")
    app.run(debug=True, port=5100)