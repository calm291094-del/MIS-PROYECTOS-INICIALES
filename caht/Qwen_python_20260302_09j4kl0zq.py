#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANIA v3.0 - Asistente Personal Inteligente Offline
Con Calendario, Recordatorios, Búsqueda Avanzada y Perfiles Múltiples
"""

import sys
import os
import json
import time
import datetime
import threading
import pyautogui
import pyttsx3
import ollama
from vosk import Model, KaldiRecognizer
import pyaudio
import customtkinter as ctk
from PIL import Image, ImageTk
from pathlib import Path
from plyer import notification
import re
import shutil

# ============================================================================
# CONFIGURACIÓN GLOBAL
# ============================================================================

class Config:
    """Maneja toda la configuración del sistema"""
    
    def __init__(self):
        self.config_file = "config.json"
        self.config = self.cargar_config()
        
    def cargar_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self.config_default()
    
    def config_default(self):
        return {
            "nombre_asistente": "Ania",
            "palabra_activacion": "oye ania",
            "modelo_vosk": "modelos/vosk-model-small-es-0.42",
            "modelo_llama": "llama3:8b-instruct-q4_0",
            "voz_id": 0,
            "velocidad_voz": 150,
            "volumen": 100,
            "idioma": "es",
            "modo_susurro": False,
            "guardar_logs": True,
            "notificaciones_activas": True,
            "perfil_activo": "default"
        }
    
    def guardar_config(self):
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
    
    def get(self, key, default=None):
        return self.config.get(key, default)
    
    def set(self, key, value):
        self.config[key] = value
        self.guardar_config()

# ============================================================================
# SISTEMA DE PERFILES MÚLTIPLES
# ============================================================================

class GestorPerfiles:
    """Gestiona múltiples perfiles de usuario"""
    
    def __init__(self, carpeta="memoria/perfiles"):
        self.carpeta = carpeta
        os.makedirs(carpeta, exist_ok=True)
        self.perfil_activo_file = os.path.join(carpeta, "perfil_activo.json")
        self.perfil_activo = self.cargar_perfil_activo()
    
    def cargar_perfil_activo(self):
        if os.path.exists(self.perfil_activo_file):
            with open(self.perfil_activo_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"nombre": "default", "id": 0}
    
    def guardar_perfil_activo(self, perfil):
        self.perfil_activo = perfil
        with open(self.perfil_activo_file, 'w', encoding='utf-8') as f:
            json.dump(perfil, f, indent=4, ensure_ascii=False)
    
    def obtener_ruta_perfil(self, perfil_nombre=None):
        if perfil_nombre is None:
            perfil_nombre = self.perfil_activo["nombre"]
        return os.path.join(self.carpeta, f"{perfil_nombre}.json")
    
    def cargar_perfil(self, perfil_nombre):
        ruta = self.obtener_ruta_perfil(perfil_nombre)
        if os.path.exists(ruta):
            with open(ruta, 'r', encoding='utf-8') as f:
                perfil = json.load(f)
            self.guardar_perfil_activo({"nombre": perfil_nombre, "id": perfil.get("id", 0)})
            return perfil
        return None
    
    def guardar_perfil(self, perfil_nombre, datos):
        ruta = self.obtener_ruta_perfil(perfil_nombre)
        datos["nombre"] = perfil_nombre
        datos["ultima_actualizacion"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
        self.guardar_perfil_activo({"nombre": perfil_nombre, "id": datos.get("id", 0)})
    
    def listar_perfiles(self):
        perfiles = []
        for archivo in os.listdir(self.carpeta):
            if archivo.endswith(".json") and archivo != "perfil_activo.json":
                nombre = archivo.replace(".json", "")
                perfiles.append(nombre)
        return perfiles
    
    def crear_perfil(self, perfil_nombre):
        if perfil_nombre in self.listar_perfiles():
            return False
        datos = {
            "id": len(self.listar_perfiles()) + 1,
            "nombre": perfil_nombre,
            "creacion": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "preferencias": {"gustos": [], "rutinas": []},
            "conversaciones": [],
            "configuracion": {"voz_id": 0, "velocidad_voz": 150}
        }
        self.guardar_perfil(perfil_nombre, datos)
        return True
    
    def eliminar_perfil(self, perfil_nombre):
        if perfil_nombre == "default":
            return False
        ruta = self.obtener_ruta_perfil(perfil_nombre)
        if os.path.exists(ruta):
            os.remove(ruta)
            return True
        return False

# ============================================================================
# SISTEMA DE MEMORIA Y APRENDIZAJE
# ============================================================================

class Memoria:
    """Gestiona la memoria y aprendizaje del asistente por perfil"""
    
    def __init__(self, gestor_perfiles):
        self.gestor_perfiles = gestor_perfiles
        self.datos = self.cargar_datos()
    
    def cargar_datos(self):
        perfil = self.gestor_perfiles.perfil_activo["nombre"]
        ruta = self.gestor_perfiles.obtener_ruta_perfil(perfil)
        
        if os.path.exists(ruta):
            with open(ruta, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return self.datos_default()
    
    def datos_default(self):
        return {
            "nombre": "Amigo",
            "registro": "",
            "preferencias": {"gustos": [], "rutinas": [], "comandos_frecuentes": []},
            "conversaciones": [],
            "configuracion": {"voz_id": 0, "velocidad_voz": 150}
        }
    
    def guardar_datos(self):
        perfil = self.gestor_perfiles.perfil_activo["nombre"]
        self.gestor_perfiles.guardar_perfil(perfil, self.datos)
    
    def guardar_usuario(self, nombre):
        self.datos["nombre"] = nombre
        self.datos["registro"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.guardar_datos()
    
    def agregar_conversacion(self, usuario, asistente):
        self.datos["conversaciones"].append({
            "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": usuario,
            "asistente": asistente
        })
        if len(self.datos["conversaciones"]) > 100:
            self.datos["conversaciones"] = self.datos["conversaciones"][-100:]
        self.guardar_datos()
    
    def aprender_preferencia(self, tipo, valor):
        if tipo == "gusto" and valor not in self.datos["preferencias"]["gustos"]:
            self.datos["preferencias"]["gustos"].append(valor)
        elif tipo == "rutina" and valor not in self.datos["preferencias"]["rutinas"]:
            self.datos["preferencias"]["rutinas"].append(valor)
        elif tipo == "comando" and valor not in self.datos["preferencias"]["comandos_frecuentes"]:
            self.datos["preferencias"]["comandos_frecuentes"].append(valor)
        self.guardar_datos()
    
    def obtener_contexto(self):
        contexto = f"Usuario: {self.datos['nombre']}\n"
        contexto += f"Gustos: {', '.join(self.datos['preferencias']['gustos'][-5:])}\n"
        contexto += f"Rutinas: {', '.join(self.datos['preferencias']['rutinas'][-3:])}\n"
        return contexto

# ============================================================================
# CALENDARIO OFFLINE
# ============================================================================

class Calendario:
    """Gestiona eventos y calendario offline"""
    
    def __init__(self, carpeta="memoria/calendario"):
        self.carpeta = carpeta
        os.makedirs(carpeta, exist_ok=True)
        self.archivo_eventos = os.path.join(carpeta, "eventos.json")
        self.eventos = self.cargar_eventos()
    
    def cargar_eventos(self):
        if os.path.exists(self.archivo_eventos):
            with open(self.archivo_eventos, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def guardar_eventos(self):
        with open(self.archivo_eventos, 'w', encoding='utf-8') as f:
            json.dump(self.eventos, f, indent=4, ensure_ascii=False)
    
    def agregar_evento(self, titulo, fecha, hora, descripcion="", recordatorio=True):
        evento = {
            "id": len(self.eventos) + 1,
            "titulo": titulo,
            "fecha": fecha,  # Formato: YYYY-MM-DD
            "hora": hora,    # Formato: HH:MM
            "descripcion": descripcion,
            "recordatorio": recordatorio,
            "notificado": False,
            "creacion": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.eventos.append(evento)
        self.guardar_eventos()
        return evento
    
    def obtener_eventos_dia(self, fecha=None):
        if fecha is None:
            fecha = datetime.datetime.now().strftime("%Y-%m-%d")
        return [e for e in self.eventos if e["fecha"] == fecha]
    
    def obtener_eventos_semana(self):
        hoy = datetime.datetime.now()
        eventos_semana = []
        for i in range(7):
            fecha = (hoy + datetime.timedelta(days=i)).strftime("%Y-%m-%d")
            eventos = self.obtener_eventos_dia(fecha)
            eventos_semana.extend(eventos)
        return eventos_semana
    
    def obtener_proximos_eventos(self, cantidad=5):
        hoy = datetime.datetime.now()
        eventos_futuros = []
        
        for evento in self.eventos:
            fecha_evento = datetime.datetime.strptime(f"{evento['fecha']} {evento['hora']}", "%Y-%m-%d %H:%M")
            if fecha_evento >= hoy:
                eventos_futuros.append(evento)
        
        eventos_futuros.sort(key=lambda x: datetime.datetime.strptime(f"{x['fecha']} {x['hora']}", "%Y-%m-%d %H:%M"))
        return eventos_futuros[:cantidad]
    
    def eliminar_evento(self, id_evento):
        self.eventos = [e for e in self.eventos if e["id"] != id_evento]
        self.guardar_eventos()
    
    def marcar_notificado(self, id_evento):
        for evento in self.eventos:
            if evento["id"] == id_evento:
                evento["notificado"] = True
                break
        self.guardar_eventos()
    
    def formatear_evento(self, evento):
        return f"{evento['titulo']} el {evento['fecha']} a las {evento['hora']}"

# ============================================================================
# SISTEMA DE RECORDATORIOS
# ============================================================================

class Recordatorios:
    """Gestiona recordatorios con alertas del sistema"""
    
    def __init__(self, carpeta="memoria/recordatorios"):
        self.carpeta = carpeta
        os.makedirs(carpeta, exist_ok=True)
        self.archivo = os.path.join(carpeta, "recordatorios.json")
        self.recordatorios = self.cargar_recordatorios()
        self.hilo_monitoreo = None
        self.activo = False
    
    def cargar_recordatorios(self):
        if os.path.exists(self.archivo):
            with open(self.archivo, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def guardar_recordatorios(self):
        with open(self.archivo, 'w', encoding='utf-8') as f:
            json.dump(self.recordatorios, f, indent=4, ensure_ascii=False)
    
    def agregar_recordatorio(self, mensaje, fecha, hora, repetitivo=False, intervalo=None):
        recordatorio = {
            "id": len(self.recordatorios) + 1,
            "mensaje": mensaje,
            "fecha": fecha,
            "hora": hora,
            "repetitivo": repetitivo,
            "intervalo": intervalo,  # "diario", "semanal", "mensual"
            "notificado": False,
            "creacion": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.recordatorios.append(recordatorio)
        self.guardar_recordatorios()
        return recordatorio
    
    def listar_recordatorios(self):
        return self.recordatorios
    
    def eliminar_recordatorio(self, id_recordatorio):
        self.recordatorios = [r for r in self.recordatorios if r["id"] != id_recordatorio]
        self.guardar_recordatorios()
    
    def marcar_notificado(self, id_recordatorio):
        for recordatorio in self.recordatorios:
            if recordatorio["id"] == id_recordatorio:
                recordatorio["notificado"] = True
                if not recordatorio["repetitivo"]:
                    self.eliminar_recordatorio(id_recordatorio)
                else:
                    # Calcular próxima fecha según intervalo
                    self.calcular_proxima_fecha(recordatorio)
                break
        self.guardar_recordatorios()
    
    def calcular_proxima_fecha(self, recordatorio):
        hoy = datetime.datetime.now()
        fecha_actual = datetime.datetime.strptime(f"{recordatorio['fecha']} {recordatorio['hora']}", "%Y-%m-%d %H:%M")
        
        if recordatorio["intervalo"] == "diario":
            nueva_fecha = fecha_actual + datetime.timedelta(days=1)
        elif recordatorio["intervalo"] == "semanal":
            nueva_fecha = fecha_actual + datetime.timedelta(weeks=1)
        elif recordatorio["intervalo"] == "mensual":
            nueva_fecha = fecha_actual + datetime.timedelta(days=30)
        else:
            nueva_fecha = fecha_actual + datetime.timedelta(days=1)
        
        recordatorio["fecha"] = nueva_fecha.strftime("%Y-%m-%d")
        recordatorio["hora"] = nueva_fecha.strftime("%H:%M")
        recordatorio["notificado"] = False
    
    def verificar_recordatorios(self):
        """Verifica si hay recordatorios pendientes"""
        ahora = datetime.datetime.now()
        
        for recordatorio in self.recordatorios:
            if recordatorio["notificado"]:
                continue
            
            fecha_recordatorio = datetime.datetime.strptime(f"{recordatorio['fecha']} {recordatorio['hora']}", "%Y-%m-%d %H:%M")
            
            # Verificar si es tiempo de notificar (dentro de 1 minuto)
            diferencia = (fecha_recordatorio - ahora).total_seconds()
            
            if 0 <= diferencia <= 60:
                self.notificar(recordatorio)
                self.marcar_notificado(recordatorio["id"])
    
    def notificar(self, recordatorio):
        """Muestra notificación del sistema"""
        try:
            notification.notify(
                title="🔔 Ania - Recordatorio",
                message=recordatorio["mensaje"],
                app_name="Ania Assistant",
                timeout=10
            )
        except:
            pass  # Si falla la notificación, continuar
    
    def iniciar_monitoreo(self):
        """Inicia el hilo de monitoreo de recordatorios"""
        self.activo = True
        self.hilo_monitoreo = threading.Thread(target=self._monitorear, daemon=True)
        self.hilo_monitoreo.start()
    
    def _monitorear(self):
        while self.activo:
            self.verificar_recordatorios()
            time.sleep(30)  # Verificar cada 30 segundos
    
    def detener_monitoreo(self):
        self.activo = False

# ============================================================================
# BÚSQUEDA AVANZADA DE ARCHIVOS
# ============================================================================

class BuscadorArchivos:
    """Búsqueda avanzada de archivos locales"""
    
    def __init__(self):
        self.index_cache = {}
        self.ultima_indexacion = None
    
    def buscar(self, nombre, extension=None, ruta_inicio=None, max_resultados=20):
        """Busca archivos por nombre"""
        resultados = []
        
        if ruta_inicio is None:
            ruta_inicio = os.path.expanduser("~")
        
        try:
            for root, dirs, files in os.walk(ruta_inicio):
                # Ignorar carpetas del sistema
                dirs[:] = [d for d in dirs if d not in ['$Recycle.Bin', 'System Volume Information', 'Windows']]
                
                for file in files:
                    if nombre.lower() in file.lower():
                        if extension is None or file.lower().endswith(extension.lower()):
                            ruta_completa = os.path.join(root, file)
                            try:
                                tamano = os.path.getsize(ruta_completa)
                                fecha_mod = datetime.datetime.fromtimestamp(os.path.getmtime(ruta_completa))
                                
                                resultados.append({
                                    "nombre": file,
                                    "ruta": ruta_completa,
                                    "tamano": self.formatear_tamano(tamano),
                                    "fecha": fecha_mod.strftime("%Y-%m-%d %H:%M"),
                                    "tipo": extension or file.split('.')[-1] if '.' in file else "archivo"
                                })
                                
                                if len(resultados) >= max_resultados:
                                    return resultados
                            except:
                                continue
        except Exception as e:
            print(f"Error en búsqueda: {e}")
        
        return resultados
    
    def buscar_por_contenido(self, texto, extension=".txt", ruta_inicio=None, max_resultados=10):
        """Busca archivos por contenido (solo texto)"""
        resultados = []
        
        if ruta_inicio is None:
            ruta_inicio = os.path.expanduser("~")
        
        try:
            for root, dirs, files in os.walk(ruta_inicio):
                dirs[:] = [d for d in dirs if d not in ['$Recycle.Bin', 'System Volume Information', 'Windows']]
                
                for file in files:
                    if file.lower().endswith(extension.lower()):
                        ruta_completa = os.path.join(root, file)
                        try:
                            with open(ruta_completa, 'r', encoding='utf-8', errors='ignore') as f:
                                contenido = f.read()
                                if texto.lower() in contenido.lower():
                                    resultados.append({
                                        "nombre": file,
                                        "ruta": ruta_completa,
                                        "tipo": "contenido"
                                    })
                                    
                                    if len(resultados) >= max_resultados:
                                        return resultados
                        except:
                            continue
        except Exception as e:
            print(f"Error en búsqueda por contenido: {e}")
        
        return resultados
    
    def buscar_recientes(self, dias=7, max_resultados=10):
        """Busca archivos modificados recientemente"""
        resultados = []
        ahora = datetime.datetime.now()
        limite = ahora - datetime.timedelta(days=dias)
        
        ruta_inicio = os.path.expanduser("~")
        
        try:
            for root, dirs, files in os.walk(ruta_inicio):
                dirs[:] = [d for d in dirs if d not in ['$Recycle.Bin', 'System Volume Information', 'Windows']]
                
                for file in files:
                    ruta_completa = os.path.join(root, file)
                    try:
                        fecha_mod = datetime.datetime.fromtimestamp(os.path.getmtime(ruta_completa))
                        if fecha_mod >= limite:
                            resultados.append({
                                "nombre": file,
                                "ruta": ruta_completa,
                                "fecha": fecha_mod.strftime("%Y-%m-%d %H:%M")
                            })
                            
                            if len(resultados) >= max_resultados:
                                return resultados
                    except:
                        continue
        except Exception as e:
            print(f"Error en búsqueda de recientes: {e}")
        
        return resultados
    
    def formatear_tamano(self, bytes):
        """Formatea el tamaño en bytes a formato legible"""
        for unidad in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024:
                return f"{bytes:.2f} {unidad}"
            bytes /= 1024
        return f"{bytes:.2f} TB"
    
    def abrir_archivo(self, ruta):
        """Abre un archivo con su aplicación predeterminada"""
        try:
            os.startfile(ruta)
            return True
        except:
            return False

# ============================================================================
# SISTEMA DE VOZ (TTS)
# ============================================================================

class Voz:
    """Maneja la síntesis de voz offline"""
    
    def __init__(self, config):
        self.engine = pyttsx3.init()
        self.config = config
        self.configurar_voz()
        self.colas = []
        self.hablando = False
    
    def configurar_voz(self):
        voices = self.engine.getProperty('voices')
        voz_id = self.config.get("voz_id", 0)
        if voz_id < len(voices):
            self.engine.setProperty('voice', voices[voz_id].id)
        self.engine.setProperty('rate', self.config.get("velocidad_voz", 150))
        self.engine.setProperty('volume', self.config.get("volumen", 100) / 100)
    
    def hablar(self, texto, bloqueante=True):
        """Habla el texto dado"""
        if bloqueante:
            self.engine.say(texto)
            self.engine.runAndWait()
        else:
            self.engine.say(texto)
            threading.Thread(target=self.engine.runAndWait).start()
    
    def detener(self):
        self.engine.stop()

# ============================================================================
# RECONOCIMIENTO DE VOZ (STT)
# ============================================================================

class Oidos:
    """Maneja el reconocimiento de voz offline con Vosk"""
    
    def __init__(self, config):
        self.config = config
        modelo_path = config.get("modelo_vosk", "modelos/vosk-model-small-es-0.42")
        
        if not os.path.exists(modelo_path):
            print(f"⚠️  Modelo de voz no encontrado en: {modelo_path}")
            print("Descárgalo de: https://alphacephei.com/vosk/models")
            self.modelo = None
        else:
            self.modelo = Model(modelo_path)
        
        self.audio = None
        self.stream = None
        self.reconocedor = None
    
    def iniciar(self):
        if self.modelo is None:
            return False
        
        self.audio = pyaudio.PyAudio()
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=8000
        )
        self.reconocedor = KaldiRecognizer(self.modelo, 16000)
        self.stream.start_stream()
        return True
    
    def escuchar(self, timeout=5):
        """Escucha y devuelve el texto reconocido"""
        if self.modelo is None:
            return ""
        
        inicio = time.time()
        while True:
            if time.time() - inicio > timeout:
                return ""
            
            try:
                datos = self.stream.read(4000, exception_on_overflow=False)
                if len(datos) == 0:
                    continue
                
                if self.reconocedor.AcceptWaveform(datos):
                    resultado = json.loads(self.reconocedor.Result())
                    return resultado.get('text', '')
            except Exception as e:
                print(f"Error en audio: {e}")
                return ""
    
    def escuchar_continuo(self, callback):
        """Escucha continuamente y llama al callback con el texto"""
        if self.modelo is None:
            return
        
        while True:
            try:
                datos = self.stream.read(4000, exception_on_overflow=False)
                if len(datos) == 0:
                    continue
                
                if self.reconocedor.AcceptWaveform(datos):
                    resultado = json.loads(self.reconocedor.Result())
                    texto = resultado.get('text', '')
                    if texto:
                        callback(texto)
            except Exception as e:
                print(f"Error en escucha continua: {e}")
                break
    
    def cerrar(self):
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if self.audio:
            self.audio.terminate()

# ============================================================================
# CEREBRO IA (LLM LOCAL)
# ============================================================================

class Cerebro:
    """Maneja la inteligencia artificial local con Ollama"""
    
    def __init__(self, config, memoria):
        self.config = config
        self.memoria = memoria
        self.modelo = config.get("modelo_llama", "llama3:8b-instruct-q4_0")
        self.historial_chat = []
    
    def pensar(self, mensaje, contexto_extra=""):
        """Procesa el mensaje y devuelve una respuesta"""
        
        contexto_memoria = self.memoria.obtener_contexto()
        
        sistema = f"""Eres Ania, una asistente personal inteligente, amable y eficiente.
        
Información del usuario:
{contexto_memoria}

Instrucciones:
- Responde de forma natural y conversacional
- Máximo 3-4 frases a menos que se pida algo extenso
- Si el usuario menciona preferencias, recuérdalas para el futuro
- Sé útil pero mantén tu personalidad
- Responde siempre en español
- Si no sabes algo, sé honesta
- Para fechas usa formato YYYY-MM-DD
- Para horas usa formato HH:MM
"""
        
        mensajes = [{'role': 'system', 'content': sistema}]
        
        for msg in self.historial_chat[-5:]:
            mensajes.append(msg)
        
        mensajes.append({'role': 'user', 'content': mensaje})
        
        try:
            response = ollama.chat(model=self.modelo, messages=mensajes)
            respuesta = response['message']['content']
            
            self.historial_chat.append({'role': 'user', 'content': mensaje})
            self.historial_chat.append({'role': 'assistant', 'content': respuesta})
            
            if len(self.historial_chat) > 20:
                self.historial_chat = self.historial_chat[-20:]
            
            return respuesta
            
        except Exception as e:
            print(f"Error en IA: {e}")
            return "Lo siento, tuve un problema procesando eso. ¿Podrías repetirlo?"
    
    def analizar_intencion(self, mensaje):
        """Analiza si el mensaje contiene información para aprender"""
        mensaje_lower = mensaje.lower()
        
        if "me llamo" in mensaje_lower or "mi nombre es" in mensaje_lower:
            partes = mensaje.split()
            for i, palabra in enumerate(partes):
                if "llamo" in palabra.lower() or "es" in palabra.lower():
                    if i + 1 < len(partes):
                        nombre = partes[i + 1].capitalize()
                        self.memoria.guardar_usuario(nombre)
                        return f"nombre:{nombre}"
        
        if "me gusta" in mensaje_lower or "prefiero" in mensaje_lower:
            self.memoria.aprender_preferencia("gusto", mensaje)
            return "gusto:aprendido"
        
        if "siempre" in mensaje_lower or "todos los días" in mensaje_lower:
            self.memoria.aprender_preferencia("rutina", mensaje)
            return "rutina:aprendida"
        
        return None

# ============================================================================
# CONTROL DEL SISTEMA
# ============================================================================

class ControlSistema:
    """Maneja el control de la computadora"""
    
    def __init__(self):
        self.programas = {
            "chrome": "chrome.exe",
            "google": "chrome.exe",
            "word": "winword.exe",
            "excel": "excel.exe",
            "powerpoint": "powerpnt.exe",
            "bloc de notas": "notepad.exe",
            "calculadora": "calc.exe",
            "spotify": "spotify.exe",
            "discord": "discord.exe",
            "telegram": "telegram.exe",
            "whatsapp": "whatsapp.exe",
        }
    
    def ejecutar_comando(self, texto):
        """Ejecuta comandos de sistema"""
        texto = texto.lower()
        
        for nombre, ejecutable in self.programas.items():
            if nombre in texto and ("abre" in texto or "abrir" in texto):
                try:
                    os.startfile(ejecutable)
                    return True, f"Abriendo {nombre}"
                except:
                    return True, f"No pude abrir {nombre}"
        
        if "cierra" in texto and ("ventana" in texto or "esto" in texto):
            pyautogui.hotkey('alt', 'f4')
            return True, "Cerrando ventana"
        
        if "minimizar todo" in texto or "mostrar escritorio" in texto:
            pyautogui.hotkey('win', 'd')
            return True, "Mostrando escritorio"
        
        if "sube el volumen" in texto or "volumen arriba" in texto:
            for _ in range(3):
                pyautogui.press('volumeup')
            return True, "Subiendo volumen"
        
        if "baja el volumen" in texto or "volumen abajo" in texto:
            for _ in range(3):
                pyautogui.press('volumedown')
            return True, "Bajando volumen"
        
        if "silencia" in texto or "mute" in texto:
            pyautogui.press('volumemute')
            return True, "Silenciando"
        
        if "captura" in texto or "screenshot" in texto:
            screenshot = pyautogui.screenshot()
            nombre_archivo = f"captura_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot.save(nombre_archivo)
            return True, f"Captura guardada como {nombre_archivo}"
        
        if "bloquea" in texto and ("pantalla" in texto or "pc" in texto):
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return True, "Bloqueando pantalla"
        
        return False, ""
    
    def modo_dictado(self, oidos, voz):
        """Modo dictado continuo"""
        voz.hablar("Modo dictado activado. Habla lo que quieras escribir. Di 'terminar dictado' para salir.")
        time.sleep(1)
        
        while True:
            texto = oidos.escuchar(timeout=3)
            
            if not texto:
                continue
            
            texto_lower = texto.lower()
            
            if "terminar dictado" in texto_lower or "parar dictado" in texto_lower:
                voz.hablar("Dictado terminado")
                break
            
            pyautogui.write(texto)
            pyautogui.press('space')

# ============================================================================
# SISTEMA DE LOGS
# ============================================================================

class Logger:
    """Maneja los logs del sistema"""
    
    def __init__(self, carpeta="memoria/logs"):
        os.makedirs(carpeta, exist_ok=True)
        self.archivo = os.path.join(carpeta, f"ania_{datetime.datetime.now().strftime('%Y%m%d')}.log")
    
    def log(self, mensaje, tipo="INFO"):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{tipo}] {mensaje}\n"
        
        with open(self.archivo, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        print(log_entry.strip())

# ============================================================================
# INTERFAZ GRÁFICA
# ============================================================================

class InterfazGrafica(ctk.CTk):
    """Interfaz gráfica moderna para Ania"""
    
    def __init__(self, ania):
        super().__init__()
        
        self.ania = ania
        self.title("🤖 Ania v3.0 - Asistente Personal")
        self.geometry("600x700")
        self.resizable(True, True)
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.crear_interfaz()
        
        self.estado_var = ctk.StringVar(value="🟢 En línea - Di 'Oye Ania' para hablar")
    
    def crear_interfaz(self):
        # Frame superior - Estado
        frame_superior = ctk.CTkFrame(self, height=120)
        frame_superior.pack(fill="x", padx=20, pady=15)
        
        self.label_estado = ctk.CTkLabel(
            frame_superior, 
            textvariable=self.estado_var,
            font=ctk.CTkFont(size=14)
        )
        self.label_estado.pack(pady=10)
        
        self.indicador = ctk.CTkLabel(
            frame_superior,
            text="🎤",
            font=ctk.CTkFont(size=40)
        )
        self.indicador.pack(pady=5)
        
        # Frame central - Pestañas
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Pestaña Chat
        self.tab_chat = self.tabview.add("💬 Chat")
        self.crear_tab_chat()
        
        # Pestaña Calendario
        self.tab_calendario = self.tabview.add("📅 Calendario")
        self.crear_tab_calendario()
        
        # Pestaña Recordatorios
        self.tab_recordatorios = self.tabview.add("🔔 Recordatorios")
        self.crear_tab_recordatorios()
        
        # Pestaña Archivos
        self.tab_archivos = self.tabview.add("📁 Archivos")
        self.crear_tab_archivos()
        
        # Pestaña Perfiles
        self.tab_perfiles = self.tabview.add("👤 Perfiles")
        self.crear_tab_perfiles()
        
        # Frame inferior - Controles
        frame_inferior = ctk.CTkFrame(self, height=120)
        frame_inferior.pack(fill="x", padx=20, pady=15)
        
        self.boton_escuchar = ctk.CTkButton(
            frame_inferior,
            text="🎤 Hablar",
            command=self.escuchar_manual,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        self.boton_escuchar.pack(pady=8)
        
        self.entry_texto = ctk.CTkEntry(
            frame_inferior,
            placeholder_text="Escribe aquí o usa voz...",
            height=35
        )
        self.entry_texto.pack(pady=8, padx=20, fill="x")
        self.entry_texto.bind("<Return>", lambda e: self.enviar_texto())
        
        self.boton_salir = ctk.CTkButton(
            frame_inferior,
            text="❌ Salir",
            command=self.cerrar,
            height=35,
            fg_color="red"
        )
        self.boton_salir.pack(pady=5)
    
    def crear_tab_chat(self):
        self.texto_conversacion = ctk.CTkTextbox(
            self.tab_chat,
            font=ctk.CTkFont(size=12),
            state="disabled"
        )
        self.texto_conversacion.pack(fill="both", expand=True, padx=10, pady=10)
    
    def crear_tab_calendario(self):
        frame = ctk.CTkFrame(self.tab_calendario)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="📅 Próximos Eventos", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        self.texto_eventos = ctk.CTkTextbox(frame, height=200, state="disabled")
        self.texto_eventos.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            frame,
            text="🔄 Actualizar Eventos",
            command=self.actualizar_eventos
        ).pack(pady=5)
        
        ctk.CTkButton(
            frame,
            text="➕ Agregar Evento (por voz)",
            command=self.agregar_evento_voz
        ).pack(pady=5)
    
    def crear_tab_recordatorios(self):
        frame = ctk.CTkFrame(self.tab_recordatorios)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="🔔 Recordatorios Activos", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        self.texto_recordatorios = ctk.CTkTextbox(frame, height=200, state="disabled")
        self.texto_recordatorios.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            frame,
            text="🔄 Actualizar Recordatorios",
            command=self.actualizar_recordatorios
        ).pack(pady=5)
    
    def crear_tab_archivos(self):
        frame = ctk.CTkFrame(self.tab_archivos)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="📁 Búsqueda de Archivos", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        self.entry_busqueda = ctk.CTkEntry(frame, placeholder_text="Nombre del archivo...", height=35)
        self.entry_busqueda.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(
            frame,
            text="🔍 Buscar",
            command=self.buscar_archivos
        ).pack(pady=5)
        
        self.texto_resultados = ctk.CTkTextbox(frame, height=200, state="disabled")
        self.texto_resultados.pack(fill="both", expand=True, padx=10, pady=10)
    
    def crear_tab_perfiles(self):
        frame = ctk.CTkFrame(self.tab_perfiles)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(frame, text="👤 Gestión de Perfiles", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        self.texto_perfiles = ctk.CTkTextbox(frame, height=150, state="disabled")
        self.texto_perfiles.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            frame,
            text="🔄 Actualizar Perfiles",
            command=self.actualizar_perfiles
        ).pack(pady=5)
        
        self.entry_nuevo_perfil = ctk.CTkEntry(frame, placeholder_text="Nombre del nuevo perfil...", height=35)
        self.entry_nuevo_perfil.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(
            frame,
            text="➕ Crear Perfil",
            command=self.crear_perfil
        ).pack(pady=5)
    
    def agregar_mensaje(self, remitente, mensaje):
        self.texto_conversacion.configure(state="normal")
        timestamp = datetime.datetime.now().strftime("%H:%M")
        
        if remitente == "usuario":
            self.texto_conversacion.insert("end", f"\n👤 Tú ({timestamp}):\n{mensaje}\n")
        else:
            self.texto_conversacion.insert("end", f"\n🤖 Ania ({timestamp}):\n{mensaje}\n")
        
        self.texto_conversacion.configure(state="disabled")
        self.texto_conversacion.see("end")
    
    def actualizar_estado(self, estado):
        self.estado_var.set(estado)
    
    def escuchar_manual(self):
        self.actualizar_estado("🔴 Escuchando...")
        self.indicador.configure(text="🔴")
        threading.Thread(target=self._escuchar_hilo).start()
    
    def _escuchar_hilo(self):
        texto = self.ania.oidos.escuchar(timeout=5)
        
        if texto:
            self.agregar_mensaje("usuario", texto)
            self.ania.procesar_comando(texto, interfaz=self)
        else:
            self.actualizar_estado("⚠️ No escuché nada")
        
        self.indicador.configure(text="🎤")
        self.actualizar_estado("🟢 En línea - Di 'Oye Ania' para hablar")
    
    def enviar_texto(self):
        texto = self.entry_texto.get()
        if texto:
            self.agregar_mensaje("usuario", texto)
            self.ania.procesar_comando(texto, interfaz=self)
            self.entry_texto.delete(0, "end")
    
    def actualizar_eventos(self):
        eventos = self.ania.calendario.obtener_proximos_eventos(5)
        self.texto_eventos.configure(state="normal")
        self.texto_eventos.delete("1.0", "end")
        
        if eventos:
            for evento in eventos:
                self.texto_eventos.insert("end", f"📌 {evento['titulo']}\n")
                self.texto_eventos.insert("end", f"   Fecha: {evento['fecha']} {evento['hora']}\n")
                if evento['descripcion']:
                    self.texto_eventos.insert("end", f"   {evento['descripcion']}\n")
                self.texto_eventos.insert("end", "\n")
        else:
            self.texto_eventos.insert("end", "No hay eventos próximos\n")
        
        self.texto_eventos.configure(state="disabled")
    
    def agregar_evento_voz(self):
        self.actualizar_estado("🔴 Dime el evento...")
        texto = self.ania.oidos.escuchar(timeout=10)
        if texto:
            self.ania.procesar_comando(f"agendar evento {texto}", interfaz=self)
            time.sleep(2)
            self.actualizar_eventos()
        self.actualizar_estado("🟢 En línea")
    
    def actualizar_recordatorios(self):
        recordatorios = self.ania.recordatorios.listar_recordatorios()
        self.texto_recordatorios.configure(state="normal")
        self.texto_recordatorios.delete("1.0", "end")
        
        if recordatorios:
            for rec in recordatorios:
                estado = "✅" if rec["notificado"] else "⏳"
                self.texto_recordatorios.insert("end", f"{estado} {rec['mensaje']}\n")
                self.texto_recordatorios.insert("end", f"   Fecha: {rec['fecha']} {rec['hora']}\n")
                self.texto_recordatorios.insert("end", f"   Repetitivo: {'Sí' if rec['repetitivo'] else 'No'}\n\n")
        else:
            self.texto_recordatorios.insert("end", "No hay recordatorios activos\n")
        
        self.texto_recordatorios.configure(state="disabled")
    
    def buscar_archivos(self):
        nombre = self.entry_busqueda.get()
        if not nombre:
            return
        
        self.texto_resultados.configure(state="normal")
        self.texto_resultados.delete("1.0", "end")
        self.texto_resultados.insert("end", f"🔍 Buscando: {nombre}...\n\n")
        
        resultados = self.ania.buscador.buscar(nombre, max_resultados=15)
        
        if resultados:
            for res in resultados:
                self.texto_resultados.insert("end", f"📄 {res['nombre']}\n")
                self.texto_resultados.insert("end", f"   Ruta: {res['ruta']}\n")
                self.texto_resultados.insert("end", f"   Tamaño: {res['tamano']} | Fecha: {res['fecha']}\n\n")
        else:
            self.texto_resultados.insert("end", "No se encontraron archivos\n")
        
        self.texto_resultados.configure(state="disabled")
    
    def actualizar_perfiles(self):
        perfiles = self.ania.gestor_perfiles.listar_perfiles()
        activo = self.ania.gestor_perfiles.perfil_activo["nombre"]
        
        self.texto_perfiles.configure(state="normal")
        self.texto_perfiles.delete("1.0", "end")
        
        self.texto_perfiles.insert("end", f"👤 Perfil Activo: {activo}\n\n")
        self.texto_perfiles.insert("end", "📋 Perfiles Disponibles:\n")
        
        for perfil in perfiles:
            marca = "✅" if perfil == activo else "  "
            self.texto_perfiles.insert("end", f"{marca} {perfil}\n")
        
        self.texto_perfiles.configure(state="disabled")
    
    def crear_perfil(self):
        nombre = self.entry_nuevo_perfil.get()
        if nombre:
            if self.ania.gestor_perfiles.crear_perfil(nombre):
                self.ania.voz.hablar(f"Perfil {nombre} creado exitosamente")
                self.actualizar_perfiles()
                self.entry_nuevo_perfil.delete(0, "end")
            else:
                self.ania.voz.hablar("El perfil ya existe")
    
    def cerrar(self):
        self.ania.detener()
        self.destroy()

# ============================================================================
# ASISTENTE PRINCIPAL
# ============================================================================

class Ania:
    """Clase principal del asistente"""
    
    def __init__(self):
        print("🚀 Iniciando Ania v3.0...")
        
        self.config = Config()
        self.gestor_perfiles = GestorPerfiles()
        self.memoria = Memoria(self.gestor_perfiles)
        self.voz = Voz(self.config)
        self.oidos = Oidos(self.config)
        self.cerebro = Cerebro(self.config, self.memoria)
        self.control = ControlSistema()
        self.calendario = Calendario()
        self.recordatorios = Recordatorios()
        self.buscador = BuscadorArchivos()
        self.logger = Logger() if self.config.get("guardar_logs", True) else None
        
        self.activo = False
        self.escuchando_continuo = False
        self.interfaz = None
        
        if self.oidos.iniciar():
            print("✅ Micrófono inicializado")
        else:
            print("⚠️  Micrófono no disponible")
        
        # Iniciar monitoreo de recordatorios
        self.recordatorios.iniciar_monitoreo()
        
        self.voz.hablar(f"Hola, soy {self.config.get('nombre_asistente', 'Ania')} v3.0. Tu asistente personal offline.")
        
        if self.memoria.datos["nombre"] == "Amigo":
            self.voz.hablar("¿Cómo te llamas para poder recordarte?")
            nombre = self.oidos.escuchar(timeout=10)
            if nombre:
                self.memoria.guardar_usuario(nombre)
                self.voz.hablar(f"Un gusto conocerte, {nombre}.")
                self.logger.log(f"Nuevo usuario registrado: {nombre}") if self.logger else None
    
    def procesar_comando(self, texto, interfaz=None):
        """Procesa un comando o mensaje"""
        texto = texto.strip()
        if not texto:
            return
        
        self.logger.log(f"Entrada: {texto}") if self.logger else None
        
        palabra_activacion = self.config.get("palabra_activacion", "oye ania")
        if palabra_activacion not in texto.lower() and interfaz is None:
            return
        
        texto_limpio = texto.lower().replace(palabra_activacion, "").strip()
        
        # ==================== COMANDOS DE CALENDARIO ====================
        if "agendar" in texto_limpio or "crear evento" in texto_limpio or "programar" in texto_limpio:
            respuesta = self.procesar_agendar_evento(texto_limpio)
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "próximo evento" in texto_limpio or "próximos eventos" in texto_limpio or "qué tengo hoy" in texto_limpio:
            respuesta = self.procesar_ver_eventos()
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        # ==================== COMANDOS DE RECORDATORIOS ====================
        if "recordar" in texto_limpio or "créame un recordatorio" in texto_limpio:
            respuesta = self.procesar_agendar_recordatorio(texto_limpio)
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "mis recordatorios" in texto_limpio or "ver recordatorios" in texto_limpio:
            respuesta = self.procesar_ver_recordatorios()
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        # ==================== COMANDOS DE BÚSQUEDA ====================
        if "busca" in texto_limpio or "buscar archivo" in texto_limpio or "encuentra" in texto_limpio:
            respuesta = self.procesar_buscar_archivo(texto_limpio)
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        # ==================== COMANDOS DE PERFILES ====================
        if "cambiar perfil" in texto_limpio or "cambiar de perfil" in texto_limpio:
            respuesta = self.procesar_cambiar_perfil(texto_limpio)
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "crear perfil" in texto_limpio or "nuevo perfil" in texto_limpio:
            respuesta = self.procesar_crear_perfil(texto_limpio)
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "mis perfiles" in texto_limpio or "ver perfiles" in texto_limpio:
            respuesta = self.procesar_ver_perfiles()
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        # ==================== COMANDOS DE SISTEMA ====================
        es_comando, respuesta = self.control.ejecutar_comando(texto_limpio)
        
        if es_comando:
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            self.logger.log(f"Comando ejecutado: {respuesta}") if self.logger else None
            return
        
        if "dictado" in texto_limpio and ("empezar" in texto_limpio or "iniciar" in texto_limpio):
            self.control.modo_dictado(self.oidos, self.voz)
            return
        
        if "quién eres" in texto_limpio or "qué eres" in texto_limpio:
            respuesta = f"Soy {self.config.get('nombre_asistente', 'Ania')} v3.0, tu asistente personal offline. Puedo ayudarte con calendario, recordatorios, búsqueda de archivos y más."
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "qué puedes hacer" in texto_limpio or "ayuda" in texto_limpio:
            respuesta = "Puedo agendar eventos, crear recordatorios, buscar archivos, cambiar entre perfiles de usuario, abrir programas, controlar volumen, dictar texto y conversar contigo. Todo sin internet."
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "adiós" in texto_limpio or "hasta luego" in texto_limpio:
            respuesta = "¡Hasta pronto! Estaré aquí cuando me necesites."
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            self.detener()
            return
        
        # ==================== PROCESAR CON IA ====================
        if interfaz:
            interfaz.actualizar_estado("🤔 Pensando...")
        
        respuesta = self.cerebro.pensar(texto_limpio)
        
        intencion = self.cerebro.analizar_intencion(texto_limpio)
        if intencion:
            self.logger.log(f"Aprendizaje: {intencion}") if self.logger else None
        
        self.memoria.agregar_conversacion(texto_limpio, respuesta)
        
        self.voz.hablar(respuesta)
        
        if interfaz:
            interfaz.agregar_mensaje("ania", respuesta)
            interfaz.actualizar_estado("🟢 En línea - Di 'Oye Ania' para hablar")
        
        self.logger.log(f"Respuesta: {respuesta}") if self.logger else None
    
    def procesar_agendar_evento(self, texto):
        """Procesa comando para agendar evento"""
        hoy = datetime.datetime.now()
        
        # Intentar extraer fecha y hora (simplificado)
        fecha = hoy.strftime("%Y-%m-%d")
        hora = "12:00"
        
        # Buscar título del evento
        titulo = texto.replace("agendar", "").replace("crear evento", "").replace("programar", "").strip()
        
        if not titulo:
            return "¿Qué evento quieres agendar?"
        
        self.calendario.agregar_evento(titulo, fecha, hora, descripcion="Evento creado por voz")
        return f"Evento '{titulo}' agendado para {fecha} a las {hora}"
    
    def procesar_ver_eventos(self):
        """Procesa comando para ver eventos"""
        eventos = self.calendario.obtener_proximos_eventos(3)
        
        if not eventos:
            return "No tienes eventos próximos"
        
        respuesta = "Tus próximos eventos:\n"
        for evento in eventos:
            respuesta += f"- {evento['titulo']} el {evento['fecha']} a las {evento['hora']}\n"
        
        return respuesta
    
    def procesar_agendar_recordatorio(self, texto):
        """Procesa comando para crear recordatorio"""
        hoy = datetime.datetime.now()
        fecha = hoy.strftime("%Y-%m-%d")
        hora = "12:00"
        
        mensaje = texto.replace("recordar", "").replace("créame un recordatorio", "").strip()
        
        if not mensaje:
            return "¿Qué quieres que te recuerde?"
        
        self.recordatorios.agregar_recordatorio(mensaje, fecha, hora)
        return f"Recordatorio creado: '{mensaje}'"
    
    def procesar_ver_recordatorios(self):
        """Procesa comando para ver recordatorios"""
        recordatorios = self.recordatorios.listar_recordatorios()
        
        if not recordatorios:
            return "No tienes recordatorios activos"
        
        respuesta = "Tus recordatorios:\n"
        for rec in recordatorios:
            estado = "✅" if rec["notificado"] else "⏳"
            respuesta += f"{estado} {rec['mensaje']} - {rec['fecha']} {rec['hora']}\n"
        
        return respuesta
    
    def procesar_buscar_archivo(self, texto):
        """Procesa comando para buscar archivo"""
        # Extraer nombre del archivo
        nombre = texto.replace("busca", "").replace("buscar archivo", "").replace("encuentra", "").strip()
        
        if not nombre:
            return "¿Qué archivo quieres buscar?"
        
        resultados = self.buscador.buscar(nombre, max_resultados=5)
        
        if not resultados:
            return f"No encontré archivos con '{nombre}'"
        
        respuesta = f"Encontré {len(resultados)} archivos:\n"
        for res in resultados[:3]:
            respuesta += f"- {res['nombre']} ({res['tamano']})\n"
        
        return respuesta
    
    def procesar_cambiar_perfil(self, texto):
        """Procesa comando para cambiar perfil"""
        # Extraer nombre del perfil
        partes = texto.split()
        if len(partes) < 3:
            return "¿A qué perfil quieres cambiar?"
        
        nombre_perfil = partes[-1].lower()
        
        perfiles = self.gestor_perfiles.listar_perfiles()
        if nombre_perfil not in perfiles:
            return f"El perfil '{nombre_perfil}' no existe. Perfiles disponibles: {', '.join(perfiles)}"
        
        self.gestor_perfiles.cargar_perfil(nombre_perfil)
        self.memoria.datos = self.memoria.cargar_datos()
        
        return f"Perfil cambiado a {nombre_perfil}. ¡Hola {self.memoria.datos['nombre']}!"
    
    def procesar_crear_perfil(self, texto):
        """Procesa comando para crear perfil"""
        partes = texto.split()
        if len(partes) < 3:
            return "¿Qué nombre tendrá el nuevo perfil?"
        
        nombre_perfil = partes[-1].lower()
        
        if self.gestor_perfiles.crear_perfil(nombre_perfil):
            return f"Perfil '{nombre_perfil}' creado exitosamente"
        else:
            return f"El perfil '{nombre_perfil}' ya existe"
    
    def procesar_ver_perfiles(self):
        """Procesa comando para ver perfiles"""
        perfiles = self.gestor_perfiles.listar_perfiles()
        activo = self.gestor_perfiles.perfil_activo["nombre"]
        
        respuesta = f"Perfil activo: {activo}\n"
        respuesta += f"Perfiles disponibles: {', '.join(perfiles)}"
        
        return respuesta
    
    def escuchar_continuo(self):
        """Escucha continuamente en segundo plano"""
        self.escuchando_continuo = True
        
        while self.activo and self.escuchando_continuo:
            texto = self.oidos.escuchar(timeout=2)
            
            if texto:
                palabra_activacion = self.config.get("palabra_activacion", "oye ania")
                
                if palabra_activacion in texto.lower():
                    self.voz.hablar("¿Sí?")
                    texto_comando = self.oidos.escuchar(timeout=5)
                    if texto_comando:
                        self.procesar_comando(texto_comando, self.interfaz)
                else:
                    self.procesar_comando(texto, self.interfaz)
            
            time.sleep(0.5)
    
    def iniciar(self, con_interfaz=True):
        """Inicia el asistente"""
        self.activo = True
        
        if con_interfaz:
            self.interfaz = InterfazGrafica(self)
            self.interfaz.mainloop()
        else:
            print("\n🎤 Escuchando continuamente... (Ctrl+C para salir)")
            self.escuchar_continuo()
    
    def detener(self):
        """Detiene el asistente"""
        self.activo = False
        self.escuchando_continuo = False
        self.recordatorios.detener_monitoreo()
        self.oidos.cerrar()
        self.voz.detener()
        
        self.logger.log("Ania detenido") if self.logger else None
        print("\n👋 Ania se ha detenido. ¡Hasta pronto!")

# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    try:
        ania = Ania()
        ania.iniciar(con_interfaz=True)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'ania' in locals():
            ania.detener()