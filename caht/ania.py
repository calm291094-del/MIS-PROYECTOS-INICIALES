#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANIA - Asistente Personal Inteligente Offline
Versión 2.0 - Completa con interfaz gráfica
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
            "guardar_logs": True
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
# SISTEMA DE MEMORIA Y APRENDIZAJE
# ============================================================================

class Memoria:
    """Gestiona la memoria y aprendizaje del asistente"""
    
    def __init__(self, carpeta="memoria"):
        self.carpeta = carpeta
        os.makedirs(carpeta, exist_ok=True)
        
        self.usuario_file = os.path.join(carpeta, "usuario.json")
        self.conversaciones_file = os.path.join(carpeta, "conversaciones.json")
        self.preferencias_file = os.path.join(carpeta, "preferencias.json")
        
        self.usuario = self.cargar_json(self.usuario_file, {"nombre": "Amigo", "registro": ""})
        self.conversaciones = self.cargar_json(self.conversaciones_file, [])
        self.preferencias = self.cargar_json(self.preferencias_file, {"gustos": [], "rutinas": [], "comandos_frecuentes": []})
    
    def cargar_json(self, archivo, default):
        if os.path.exists(archivo):
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default
        return default
    
    def guardar_json(self, archivo, datos):
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
    
    def guardar_usuario(self, nombre):
        self.usuario["nombre"] = nombre
        self.usuario["registro"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.guardar_json(self.usuario_file, self.usuario)
    
    def agregar_conversacion(self, usuario, asistente):
        self.conversaciones.append({
            "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": usuario,
            "asistente": asistente
        })
        # Mantener solo las últimas 100 conversaciones
        if len(self.conversaciones) > 100:
            self.conversaciones = self.conversaciones[-100:]
        self.guardar_json(self.conversaciones_file, self.conversaciones)
    
    def aprender_preferencia(self, tipo, valor):
        if tipo == "gusto" and valor not in self.preferencias["gustos"]:
            self.preferencias["gustos"].append(valor)
        elif tipo == "rutina" and valor not in self.preferencias["rutinas"]:
            self.preferencias["rutinas"].append(valor)
        elif tipo == "comando" and valor not in self.preferencias["comandos_frecuentes"]:
            self.preferencias["comandos_frecuentes"].append(valor)
        self.guardar_json(self.preferencias_file, self.preferencias)
    
    def obtener_contexto(self):
        """Devuelve el contexto para la IA"""
        contexto = f"Usuario: {self.usuario['nombre']}\n"
        contexto += f"Gustos: {', '.join(self.preferencias['gustos'][-5:])}\n"
        contexto += f"Rutinas: {', '.join(self.preferencias['rutinas'][-3:])}\n"
        return contexto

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
        
        # Construir prompt del sistema con personalidad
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
"""
        
        # Agregar historial reciente (últimas 5 interacciones)
        mensajes = [{'role': 'system', 'content': sistema}]
        
        for msg in self.historial_chat[-5:]:
            mensajes.append(msg)
        
        mensajes.append({'role': 'user', 'content': mensaje})
        
        try:
            response = ollama.chat(model=self.modelo, messages=mensajes)
            respuesta = response['message']['content']
            
            # Guardar en historial
            self.historial_chat.append({'role': 'user', 'content': mensaje})
            self.historial_chat.append({'role': 'assistant', 'content': respuesta})
            
            # Mantener historial limitado
            if len(self.historial_chat) > 20:
                self.historial_chat = self.historial_chat[-20:]
            
            return respuesta
            
        except Exception as e:
            print(f"Error en IA: {e}")
            return "Lo siento, tuve un problema procesando eso. ¿Podrías repetirlo?"
    
    def analizar_intencion(self, mensaje):
        """Analiza si el mensaje contiene información para aprender"""
        mensaje_lower = mensaje.lower()
        
        # Detectar nombre
        if "me llamo" in mensaje_lower or "mi nombre es" in mensaje_lower:
            partes = mensaje.split()
            for i, palabra in enumerate(partes):
                if "llamo" in palabra.lower() or "es" in palabra.lower():
                    if i + 1 < len(partes):
                        nombre = partes[i + 1].capitalize()
                        self.memoria.guardar_usuario(nombre)
                        return f"nombre:{nombre}"
        
        # Detectar gustos
        if "me gusta" in mensaje_lower or "prefiero" in mensaje_lower:
            self.memoria.aprender_preferencia("gusto", mensaje)
            return "gusto:aprendido"
        
        # Detectar rutinas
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
        
        # Abrir programas
        for nombre, ejecutable in self.programas.items():
            if nombre in texto and ("abre" in texto or "abrir" in texto):
                try:
                    os.startfile(ejecutable)
                    return True, f"Abriendo {nombre}"
                except:
                    return True, f"No pude abrir {nombre}"
        
        # Cerrar ventana actual
        if "cierra" in texto and ("ventana" in texto or "esto" in texto):
            pyautogui.hotkey('alt', 'f4')
            return True, "Cerrando ventana"
        
        # Minimizar todo
        if "minimizar todo" in texto or "mostrar escritorio" in texto:
            pyautogui.hotkey('win', 'd')
            return True, "Mostrando escritorio"
        
        # Control de volumen
        if "sube el volumen" in texto or "volumen arriba" in texto:
            for _ in range(3):
                pyautogui.press('volumeup')
            return True, "Subiendo volumen"
        
        if "baja el volumen" in texto or "volumen abajo" in texto:
            for _ in range(3):
                pyautogui.press('volumedown')
            return True, "Bajando volumen"
        
        # Silenciar
        if "silencia" in texto or "mute" in texto:
            pyautogui.press('volumemute')
            return True, "Silenciando"
        
        # Captura de pantalla
        if "captura" in texto or "screenshot" in texto:
            screenshot = pyautogui.screenshot()
            nombre_archivo = f"captura_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot.save(nombre_archivo)
            return True, f"Captura guardada como {nombre_archivo}"
        
        # Bloquear pantalla
        if "bloquea" in texto and ("pantalla" in texto or "pc" in texto):
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return True, "Bloqueando pantalla"
        
        # Apagar computadora (con confirmación)
        if "apaga" in texto and ("computadora" in texto or "pc" in texto):
            return True, "Apagando en 60 segundos. ¡Cancela si cambias de idea!"
            # os.system("shutdown /s /t 60")  # Descomentar con precaución
        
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
            
            # Escribir texto
            pyautogui.write(texto)
            pyautogui.press('space')
    
    def buscar_archivo(self, nombre):
        """Busca archivos en el sistema"""
        for root, dirs, files in os.walk(os.path.expanduser("~")):
            for file in files:
                if nombre.lower() in file.lower():
                    return os.path.join(root, file)
        return None

# ============================================================================
# SISTEMA DE LOGS
# ============================================================================

class Logger:
    """Maneja los logs del sistema"""
    
    def __init__(self, carpeta="logs"):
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
        self.title("🤖 Ania - Asistente Personal")
        self.geometry("500x600")
        self.resizable(False, False)
        
        # Configurar tema
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.crear_interfaz()
        
        # Variable para texto de estado
        self.estado_var = ctk.StringVar(value="🟢 En línea - Di 'Oye Ania' para hablar")
    
    def crear_interfaz(self):
        # Frame superior - Avatar/Estado
        frame_superior = ctk.CTkFrame(self, height=150)
        frame_superior.pack(fill="x", padx=20, pady=20)
        
        # Label de estado
        self.label_estado = ctk.CTkLabel(
            frame_superior, 
            textvariable=self.estado_var,
            font=ctk.CTkFont(size=14)
        )
        self.label_estado.pack(pady=10)
        
        # Indicador visual de escucha
        self.indicador = ctk.CTkLabel(
            frame_superior,
            text="🎤",
            font=ctk.CTkFont(size=40)
        )
        self.indicador.pack(pady=5)
        
        # Frame central - Conversación
        frame_central = ctk.CTkFrame(self)
        frame_central.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Área de texto para conversación
        self.texto_conversacion = ctk.CTkTextbox(
            frame_central,
            font=ctk.CTkFont(size=12),
            state="disabled"
        )
        self.texto_conversacion.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame inferior - Controles
        frame_inferior = ctk.CTkFrame(self, height=100)
        frame_inferior.pack(fill="x", padx=20, pady=20)
        
        # Botón de escuchar manualmente
        self.boton_escuchar = ctk.CTkButton(
            frame_inferior,
            text="🎤 Hablar",
            command=self.escuchar_manual,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        self.boton_escuchar.pack(pady=10)
        
        # Botón de dictado
        self.boton_dictado = ctk.CTkButton(
            frame_inferior,
            text="📝 Dictado",
            command=self.iniciar_dictado,
            height=35,
            fg_color="green"
        )
        self.boton_dictado.pack(pady=5)
        
        # Botón de salir
        self.boton_salir = ctk.CTkButton(
            frame_inferior,
            text="❌ Salir",
            command=self.cerrar,
            height=35,
            fg_color="red"
        )
        self.boton_salir.pack(pady=5)
        
        # Input de texto opcional
        self.entry_texto = ctk.CTkEntry(
            frame_inferior,
            placeholder_text="Escribe aquí o usa voz...",
            height=35
        )
        self.entry_texto.pack(pady=10, padx=20, fill="x")
        self.entry_texto.bind("<Return>", lambda e: self.enviar_texto())
    
    def agregar_mensaje(self, remitente, mensaje):
        """Agrega un mensaje al área de conversación"""
        self.texto_conversacion.configure(state="normal")
        
        timestamp = datetime.datetime.now().strftime("%H:%M")
        
        if remitente == "usuario":
            self.texto_conversacion.insert("end", f"\n👤 Tú ({timestamp}):\n{mensaje}\n", "usuario")
        else:
            self.texto_conversacion.insert("end", f"\n🤖 Ania ({timestamp}):\n{mensaje}\n", "ania")
        
        self.texto_conversacion.configure(state="disabled")
        self.texto_conversacion.see("end")
    
    def actualizar_estado(self, estado):
        """Actualiza el estado del asistente"""
        self.estado_var.set(estado)
    
    def escuchar_manual(self):
        """Escucha un comando manualmente"""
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
    
    def iniciar_dictado(self):
        """Inicia el modo dictado"""
        threading.Thread(target=self.ania.control.modo_dictado, 
                        args=(self.ania.oidos, self.ania.voz)).start()
    
    def enviar_texto(self):
        """Envía texto escrito manualmente"""
        texto = self.entry_texto.get()
        if texto:
            self.agregar_mensaje("usuario", texto)
            self.ania.procesar_comando(texto, interfaz=self)
            self.entry_texto.delete(0, "end")
    
    def cerrar(self):
        self.ania.detener()
        self.destroy()

# ============================================================================
# ASISTENTE PRINCIPAL
# ============================================================================

class Ania:
    """Clase principal del asistente"""
    
    def __init__(self):
        print("🚀 Iniciando Ania...")
        
        # Cargar componentes
        self.config = Config()
        self.memoria = Memoria()
        self.voz = Voz(self.config)
        self.oidos = Oidos(self.config)
        self.cerebro = Cerebro(self.config, self.memoria)
        self.control = ControlSistema()
        self.logger = Logger() if self.config.get("guardar_logs", True) else None
        
        # Estado
        self.activo = False
        self.escuchando_continuo = False
        self.interfaz = None
        
        # Inicializar audio
        if self.oidos.iniciar():
            print("✅ Micrófono inicializado")
        else:
            print("⚠️  Micrófono no disponible")
        
        # Saludo inicial
        self.voz.hablar(f"Hola, soy {self.config.get('nombre_asistente', 'Ania')}. Tu asistente personal offline.")
        
        # Verificar si es primera vez
        if self.memoria.usuario["nombre"] == "Amigo":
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
        
        # Verificar palabra de activación
        palabra_activacion = self.config.get("palabra_activacion", "oye ania")
        if palabra_activacion not in texto.lower() and interfaz is None:
            # Si no hay interfaz, requerir activación
            return
        
        # Eliminar palabra de activación del texto
        texto_limpio = texto.lower().replace(palabra_activacion, "").strip()
        
        # Verificar comandos de sistema
        es_comando, respuesta = self.control.ejecutar_comando(texto_limpio)
        
        if es_comando:
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            self.logger.log(f"Comando ejecutado: {respuesta}") if self.logger else None
            return
        
        # Verificar modo dictado
        if "dictado" in texto_limpio and ("empezar" in texto_limpio or "iniciar" in texto_limpio):
            self.control.modo_dictado(self.oidos, self.voz)
            return
        
        # Verificar comandos especiales
        if "quién eres" in texto_limpio or "qué eres" in texto_limpio:
            respuesta = f"Soy {self.config.get('nombre_asistente', 'Ania')}, tu asistente personal offline. Puedo ayudarte a controlar tu computadora, dictar texto, y conversar contigo."
            self.voz.hablar(respuesta)
            if interfaz:
                interfaz.agregar_mensaje("ania", respuesta)
            return
        
        if "qué puedes hacer" in texto_limpio or "ayuda" in texto_limpio:
            respuesta = "Puedo abrir programas, controlar el volumen, hacer capturas de pantalla, dictar texto en Word, y conversar contigo. Todo sin internet."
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
        
        # Procesar con IA
        if interfaz:
            interfaz.actualizar_estado("🤔 Pensando...")
        
        respuesta = self.cerebro.pensar(texto_limpio)
        
        # Analizar intención para aprendizaje
        intencion = self.cerebro.analizar_intencion(texto_limpio)
        if intencion:
            self.logger.log(f"Aprendizaje: {intencion}") if self.logger else None
        
        # Guardar conversación
        self.memoria.agregar_conversacion(texto_limpio, respuesta)
        
        # Responder
        self.voz.hablar(respuesta)
        
        if interfaz:
            interfaz.agregar_mensaje("ania", respuesta)
            interfaz.actualizar_estado("🟢 En línea - Di 'Oye Ania' para hablar")
        
        self.logger.log(f"Respuesta: {respuesta}") if self.logger else None
    
    def escuchar_continuo(self):
        """Escucha continuamente en segundo plano"""
        self.escuchando_continuo = True
        
        while self.activo and self.escuchando_continuo:
            texto = self.oidos.escuchar(timeout=2)
            
            if texto:
                palabra_activacion = self.config.get("palabra_activacion", "oye ania")
                
                if palabra_activacion in texto.lower():
                    # Activado por voz
                    self.voz.hablar("¿Sí?")
                    texto_comando = self.oidos.escuchar(timeout=5)
                    if texto_comando:
                        self.procesar_comando(texto_comando, self.interfaz)
                else:
                    # Verificar si es un comando directo sin activación
                    self.procesar_comando(texto, self.interfaz)
            
            time.sleep(0.5)
    
    def iniciar(self, con_interfaz=True):
        """Inicia el asistente"""
        self.activo = True
        
        if con_interfaz:
            self.interfaz = InterfazGrafica(self)
            self.interfaz.mainloop()
        else:
            # Modo solo terminal
            print("\n🎤 Escuchando continuamente... (Ctrl+C para salir)")
            self.escuchar_continuo()
    
    def detener(self):
        """Detiene el asistente"""
        self.activo = False
        self.escuchando_continuo = False
        self.oidos.cerrar()
        self.voz.detener()
        
        self.logger.log("Ania detenido") if self.logger else None
        print("\n👋 Ania se ha detenido. ¡Hasta pronto!")

# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    try:
        # Crear instancia del asistente
        ania = Ania()
        
        # Iniciar con interfaz gráfica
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