"""
agente_json.py - Agente especializado en respuestas JSON
VERSIÓN CORREGIDA - Siempre devuelve la estructura esperada
"""

import json
import random
import re
from datetime import datetime
from pathlib import Path
import logging


class AgenteJSON:
    """
    Agente especializado en respuestas basadas en JSON
    
    Este agente SIEMPRE devuelve una respuesta, incluso si no hay coincidencia
    """
    
    def __init__(self, ruta_json="json/chat_intenciones.json"):
        """
        Inicializar el agente JSON
        
        Args:
            ruta_json: Ruta al archivo JSON
        """
        self.ruta_json = Path(ruta_json)
        self.nombre = "JSON Agent"
        self.descripcion = "Especialista en respuestas basadas en el archivo de intenciones"
        self.capabilities = ["conversación general", "saludos", "despedidas", "preguntas frecuentes"]
        
        # Logger
        self.logger = logging.getLogger("AgenteJSON")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Cargar datos
        self.data = self._cargar_json()
        self.config = self._cargar_configuracion()
        
        # Estado del agente
        self.estadisticas = {
            "mensajes_procesados": 0,
            "coincidencias_encontradas": 0,
            "ultima_actualizacion": None,
            "errores": 0
        }
        
        # Memoria de conversación
        self.memoria = []
        self.nombre_usuario = None
        
        self.logger.info(f"✅ AgenteJSON inicializado con {len(self.data)} intenciones")
    
    def _cargar_json(self):
        """Cargar el archivo JSON completo"""
        try:
            if not self.ruta_json.exists():
                self.logger.warning(f"⚠️ Archivo no encontrado: {self.ruta_json}")
                return self._crear_intenciones_default()
            
            with open(self.ruta_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            entrenamiento = data.get("entrenamiento", [])
            self.metadata = data.get("metadata", {})
            
            self.logger.info(f"✅ JSON cargado: {len(entrenamiento)} intenciones")
            return entrenamiento
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando JSON: {e}")
            return self._crear_intenciones_default()
    
    def _cargar_configuracion(self):
        """Cargar configuración"""
        return {
            "umbral_confianza": 0.3,
            "usar_memoria": True,
            "personalizar_respuestas": True
        }
    
    def _crear_intenciones_default(self):
        """Crear intenciones por defecto"""
        return [
            {
                "tag": "saludo",
                "patterns": ["hola", "buenas", "hey", "hi"],
                "responses": ["¡Hola! ¿En qué puedo ayudarte?", "¡Hola! ¿Cómo estás?"]
            },
            {
                "tag": "despedida",
                "patterns": ["adios", "chao", "bye", "nos vemos"],
                "responses": ["¡Hasta luego!", "¡Nos vemos pronto!"]
            }
        ]
    
    def procesar_mensaje(self, mensaje, contexto=None):
        """
        Procesar un mensaje - VERSIÓN CORREGIDA
        SIEMPRE devuelve un diccionario con la estructura esperada
        
        Args:
            mensaje: Texto del usuario
            contexto: Diccionario con contexto adicional
            
        Returns:
            dict: Siempre contiene al menos 'response'
        """
        self.estadisticas["mensajes_procesados"] += 1
        
        try:
            # Normalizar mensaje
            mensaje_norm = self._normalizar_texto(mensaje)
            
            # Buscar mejor coincidencia
            mejor_tag, mejor_respuesta, puntaje = self._buscar_coincidencia(mensaje_norm)
            
            # Personalizar respuesta
            if mejor_respuesta:
                respuesta_final = self._personalizar_respuesta(mejor_respuesta, contexto)
                self.estadisticas["coincidencias_encontradas"] += 1
                self.logger.info(f"✅ Coincidencia: {mejor_tag} (puntaje: {puntaje})")
                confianza = min(0.9, 0.5 + (puntaje / 20))  # Normalizar confianza
            else:
                respuesta_final = self._respuesta_por_defecto()
                self.logger.info(f"ℹ️ Sin coincidencia, usando respuesta por defecto")
                confianza = 0.3  # Confianza baja pero no cero
            
            # Guardar en memoria
            self.memoria.append({
                "timestamp": datetime.now().isoformat(),
                "usuario": mensaje,
                "respuesta": respuesta_final,
                "tag": mejor_tag
            })
            
            # Limitar memoria
            if len(self.memoria) > 100:
                self.memoria = self.memoria[-100:]
            
            # ===== ESTRUCTURA CORREGIDA - SIEMPRE DEVUELVE ESTO =====
            return {
                "response": respuesta_final,  # Campo obligatorio
                "tag": mejor_tag,
                "puntaje": puntaje,
                "confianza": confianza,  # Confianza normalizada 0-1
                "tipo": "json"
            }
            
        except Exception as e:
            self.logger.error(f"Error procesando mensaje: {e}")
            self.estadisticas["errores"] += 1
            
            # Respuesta de emergencia
            return {
                "response": "Lo siento, tuve un problema procesando tu mensaje. Intenta de nuevo.",
                "tag": "error",
                "puntaje": 0,
                "confianza": 0.1,
                "tipo": "json_error"
            }
    
    def _buscar_coincidencia(self, mensaje):
        """Buscar la mejor coincidencia en las intenciones"""
        mejor_puntaje = 0
        mejor_tag = None
        mejor_respuesta = None
        
        for intent in self.data:
            tag = intent.get("tag", "")
            patterns = intent.get("patterns", [])
            responses = intent.get("responses", [])
            
            if not patterns or not responses:
                continue
            
            puntaje = self._calcular_puntaje(patterns, mensaje)
            umbral = self.config.get("umbral_confianza", 0.3) * 10
            
            if puntaje > mejor_puntaje and puntaje >= umbral:
                mejor_puntaje = puntaje
                mejor_tag = tag
                mejor_respuesta = random.choice(responses)
        
        return mejor_tag, mejor_respuesta, mejor_puntaje
    
    def _calcular_puntaje(self, patterns, mensaje):
        """Calcular puntaje de coincidencia"""
        puntaje = 0
        for pattern in patterns:
            pattern_lower = pattern.lower()
            if pattern_lower == mensaje:
                puntaje += 10
            elif f" {pattern_lower} " in f" {mensaje} ":
                puntaje += 5
            elif pattern_lower in mensaje:
                puntaje += 2
            elif mensaje.startswith(pattern_lower):
                puntaje += 3
        return min(puntaje, 10)
    
    def _normalizar_texto(self, texto):
        """Normalizar texto"""
        if not texto:
            return ""
        texto = texto.lower().strip()
        texto = re.sub(r'[^\w\sáéíóúüñ]', ' ', texto)
        texto = re.sub(r'\s+', ' ', texto).strip()
        return texto
    
    def _personalizar_respuesta(self, respuesta, contexto):
        """Personalizar respuesta"""
        if contexto and contexto.get("nombre_usuario"):
            respuesta = respuesta.replace("[nombre]", contexto["nombre_usuario"])
        return respuesta
    
    def _respuesta_por_defecto(self):
        """Respuestas genéricas cuando no hay coincidencia"""
        respuestas = [
            "¡Interesante! Cuéntame más sobre eso.",
            "No estoy segura de entender completamente, pero me interesa.",
            "Eso suena fascinante. ¿Qué más puedes decirme?",
            "*asiente* Te escucho...",
            "Dime más, quiero entender mejor.",
            "¡Vaya! Eso es nuevo para mí. Sigue, te escucho.",
            "Entiendo. ¿Hay algo más que quieras compartir?",
            "Gracias por compartir eso conmigo."
        ]
        return random.choice(respuestas)
    
    def get_estadisticas(self):
        """Obtener estadísticas del agente"""
        return {
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "intenciones_cargadas": len(self.data),
            "mensajes_procesados": self.estadisticas["mensajes_procesados"],
            "coincidencias_encontradas": self.estadisticas["coincidencias_encontradas"],
            "errores": self.estadisticas["errores"],
            "tasa_acierto": round(
                self.estadisticas["coincidencias_encontradas"] / 
                max(1, self.estadisticas["mensajes_procesados"]) * 100, 1
            )
        }
    
    def get_confianza(self):
        """Calcular nivel de confianza del agente"""
        if self.estadisticas["mensajes_procesados"] == 0:
            return 0.7  # Confianza base alta porque siempre funciona
        
        tasa_acierto = self.estadisticas["coincidencias_encontradas"] / self.estadisticas["mensajes_procesados"]
        return min(0.95, 0.5 + tasa_acierto * 0.45)